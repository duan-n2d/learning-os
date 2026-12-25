import { chooseScopedQuestions } from './assessment'
import type { AssessmentSnapshot } from '../shared/assessment'
  import type { CheckResult, EssayAttempt, Exam, ExamAnswer, ExamBlueprint, ExamQuestion, ExamResult, ExamSummary, QuestionType } from '../shared/types'
import { gradeEssay, judgeText } from './ai'
import { type Env, HttpError, clampInt, parseJson, shuffle, uid } from './util'

export interface QRow {
  active?: number
  id: string
  track_id: string
  domain: string
  type: QuestionType
  stem: string
  options: string | null
  answer: string
  explanation: string
  difficulty: number
}

interface TrackRow {
  id: string
  name: string
  kind: string
  lang: string | null
  exam: string | null
}

const GRACE_MS = 30_000
const LETTERS = 'ABCDEFGH'

async function loadTrack(env: Env, id: string): Promise<TrackRow> {
  const t = await env.DB.prepare('SELECT id, name, kind, lang, exam FROM tracks WHERE id = ?1').bind(id).first<TrackRow>()
  if (!t) throw new HttpError(404, 'Không tìm thấy track')
  return t
}

async function loadQuestions(env: Env, ids: string[]): Promise<Map<string, QRow>> {
  const r = await env.DB.prepare('SELECT * FROM questions WHERE id IN (SELECT value FROM json_each(?1))')
    .bind(JSON.stringify(ids))
    .all<QRow>()
  return new Map(r.results.map((q) => [q.id, q]))
}

const UNSCOPED_SNAPSHOT_KIND = 'unscoped-question-snapshot'
type UnscopedQuestionSnapshot = { version: 1; kind: typeof UNSCOPED_SNAPSHOT_KIND; question_snapshots: QRow[] }
type StoredExamSnapshot = UnscopedQuestionSnapshot | (AssessmentSnapshot & { question_snapshots: QRow[] })

function boundedSnapshot(snapshot: StoredExamSnapshot): string {
  const payload = JSON.stringify(snapshot)
  if (new TextEncoder().encode(payload).length > 1_500_000) throw new HttpError(413, 'Đề quá lớn để lưu phiên bản an toàn. Cần chia nhỏ phạm vi.')
  return payload
}

function unscopedSnapshot(questions: QRow[]): string {
  // Store only the immutable grading/display payload, not unrelated source metadata.
  return boundedSnapshot({
    version: 1, kind: UNSCOPED_SNAPSHOT_KIND,
    question_snapshots: questions.map(({ id, track_id, domain, type, stem, options, answer, explanation, difficulty }) =>
      ({ id, track_id, domain, type, stem, options, answer, explanation, difficulty })),
  })
}

/** Split `total` across weights with the largest-remainder method. */
function apportion(total: number, weights: number[]): number[] {
  const sum = weights.reduce((a, b) => a + b, 0) || 1
  const raw = weights.map((w) => (total * w) / sum)
  const out = raw.map(Math.floor)
  let left = total - out.reduce((a, b) => a + b, 0)
  const order = raw.map((r, i) => [r - Math.floor(r), i] as const).sort((a, b) => b[0] - a[0])
  for (const [, i] of order) {
    if (left-- <= 0) break
    out[i]++
  }
  return out
}

export async function createExam(
  env: Env,
  body: { track_id?: unknown; mode?: unknown; count?: unknown; domain?: unknown; difficulty?: unknown; scope_id?: unknown; concept_id?: unknown; retry_question_id?: unknown; pass_pct?: unknown; time_limit_s?: unknown },
): Promise<{ id: string }> {
  const track = await loadTrack(env, String(body.track_id ?? ''))
  if (body.scope_id != null && body.retry_question_id != null) throw new HttpError(400, 'Chọn mốc học hoặc câu viết cần làm lại.')
  const conceptFilter = typeof body.concept_id === 'string' ? body.concept_id : null
  if (body.concept_id != null && (conceptFilter == null || !/^[a-z0-9-]+\/[a-z0-9-]+$/.test(conceptFilter) || body.scope_id != null || body.retry_question_id != null || body.mode === 'long' || body.domain != null || body.difficulty != null)) {
    throw new HttpError(400, 'Bài luyện khái niệm chỉ hỗ trợ test ngắn theo một khái niệm hợp lệ.')
  }
  if (body.scope_id != null) {
    if (typeof body.scope_id !== 'string' || !body.scope_id) throw new HttpError(400, 'Mốc học không hợp lệ.')
    const scope = await chooseScopedQuestions(env, track.id, body.scope_id)
    const versions = [...(await loadQuestions(env, scope.question_ids)).values()]
    if (versions.length !== scope.question_ids.length || versions.some(q => { const expected = scope.selected_questions.find(x => x.id === q.id); return q.active === 0 || !expected || expected.domain !== q.domain || expected.type !== q.type || expected.difficulty !== q.difficulty })) throw new HttpError(409, 'Ngân hàng vừa thay đổi. Tải lại phạm vi trước khi tạo đề.')
    const snapshot = boundedSnapshot({ ...scope, question_snapshots: versions })
    const id = uid('ex')
    await env.DB.prepare(`INSERT INTO exams (id,track_id,mode,title,question_ids,time_limit_s,pass_pct,started_at,scope_json) VALUES (?1,?2,?3,?4,?5,?6,?7,?8,?9)`)
      .bind(id,track.id,scope.kind === 'stage' ? 'long' : 'short',scope.title,JSON.stringify(scope.question_ids),scope.minutes*60,scope.pass_pct,scope.created_at,snapshot).run()
    return { id }
  }
  if (body.retry_question_id != null) {
    if (typeof body.retry_question_id !== 'string' || body.mode === 'long' || body.domain != null || body.difficulty != null) throw new HttpError(400, 'Chỉ có thể viết lại một câu hỏi trong test ngắn.')
    const question = await env.DB.prepare("SELECT * FROM questions WHERE id = ?1 AND track_id = ?2 AND type = 'essay' AND active = 1")
      .bind(body.retry_question_id, track.id).first<QRow>()
    if (!question) throw new HttpError(404, 'Không tìm thấy câu viết còn hiệu lực trong lộ trình này.')
    const id = uid('ex')
    await env.DB.prepare(`INSERT INTO exams (id, track_id, mode, title, question_ids, time_limit_s, pass_pct, started_at, question_snapshot_json)
      VALUES (?1, ?2, 'short', ?3, ?4, NULL, 70, ?5, ?6)`)
      .bind(id, track.id, `Viết lại: ${question.stem.slice(0, 90)}`, JSON.stringify([question.id]), Date.now(), unscopedSnapshot([question])).run()
    return { id }
  }
  const mode = body.mode === 'long' ? 'long' : 'short'
  const domainFilter = typeof body.domain === 'string' && body.domain ? body.domain : null
  const difficultyFilter = body.difficulty == null ? null : Number(body.difficulty)
  if (difficultyFilter != null && (mode !== 'short' || ![1, 2, 3].includes(difficultyFilter))) throw new HttpError(400, 'Độ khó chỉ dùng cho test ngắn: 1, 2 hoặc 3.')
  const blueprint = parseJson<ExamBlueprint | null>(track.exam, null)

  const pool = (
    await env.DB.prepare(`SELECT q.id, q.domain, q.type, q.difficulty FROM questions q WHERE q.track_id = ?1 AND q.active = 1
      AND (?2 IS NULL OR (q.type != 'essay' AND EXISTS (
        SELECT 1 FROM content_concepts cc WHERE cc.content_type = 'question' AND cc.content_id = q.id AND cc.concept_id = ?2
      )))`)
      .bind(track.id, conceptFilter)
      .all<{ id: string; domain: string; type: QuestionType; difficulty: number }>()
  ).results.filter((q) => (!domainFilter || q.domain === domainFilter) && (difficultyFilter == null || q.difficulty === difficultyFilter))
  if (!pool.length) throw new HttpError(400, conceptFilter ? 'Khái niệm này chưa có câu hỏi khách quan được gắn trực tiếp trong lộ trình.' : difficultyFilter == null ? 'Track này chưa có câu hỏi. Thêm câu hỏi hoặc nhờ AI soạn trước khi làm bài.' : 'Chưa có câu hỏi ở độ khó này. Chọn mức khác hoặc thêm câu hỏi.')

  // Attempt history: last result per question.
  const hist = await env.DB.prepare(
    `SELECT ea.question_id, ea.correct FROM exam_answers ea JOIN questions q ON q.id = ea.question_id
     WHERE q.track_id = ?1 AND ea.correct IS NOT NULL ORDER BY ea.answered_at`,
  )
    .bind(track.id)
    .all<{ question_id: string; correct: number }>()
  const last = new Map<string, number>()
  for (const h of hist.results) last.set(h.question_id, h.correct)
  // Short tests revisit mistakes first, then unseen, then the rest.
  const priority = (id: string) => (!last.has(id) ? 2 : last.get(id) === 0 ? 3 : 1)

  let picked: string[]
  let title: string
  let timeLimit: number | null = null
  let passPct = 70

  if (mode === 'short') {
    const n = clampInt(body.count, 3, 50, 10)
    // Essays are slow to write; keep them out of short tests unless the domain is essay-only.
    const candidates = pool.filter((q) => q.type !== 'essay')
    const src = candidates.length ? candidates : pool
    picked = shuffle(src)
      .sort((a, b) => priority(b.id) - priority(a.id))
      .slice(0, n)
      .map((q) => q.id)
    picked = shuffle(picked)
    const dname = domainFilter && blueprint?.domains.find((d) => d.id === domainFilter)?.name
    const concept = conceptFilter ? await env.DB.prepare('SELECT title FROM concepts WHERE id = ?1').bind(conceptFilter).first<{ title: string }>() : null
    title = conceptFilter ? `Luyện khái niệm: ${concept?.title ?? conceptFilter}` : `Test ngắn: ${dname || track.name}${difficultyFilter == null ? '' : ` · mức ${difficultyFilter}`}`
  } else {
    const total = clampInt(body.count, 5, 200, blueprint?.questions ?? 20)
    const domains = blueprint?.domains.length
      ? blueprint.domains
      : [...new Set(pool.map((q) => q.domain))].map((id) => ({ id, name: id, weight: 1 }))
    const targets = apportion(total, domains.map((d) => d.weight))
    const byDomain = new Map<string, string[]>()
    for (const q of shuffle(pool)) {
      if (!byDomain.has(q.domain)) byDomain.set(q.domain, [])
      byDomain.get(q.domain)!.push(q.id)
    }
    picked = []
    let shortfall = 0
    domains.forEach((d, i) => {
      const avail = byDomain.get(d.id) ?? []
      const take = avail.splice(0, targets[i])
      picked.push(...take)
      shortfall += targets[i] - take.length
    })
    // Fill any shortfall from leftover questions in other domains.
    if (shortfall > 0) {
      const rest = shuffle([...byDomain.values()].flat()).slice(0, shortfall)
      picked.push(...rest)
    }
    // Keep domain blocks together like most real exams? No — mix them, but essays last.
    const types = new Map(pool.map((q) => [q.id, q.type]))
    picked = shuffle(picked).sort((a, b) => Number(types.get(a) === 'essay') - Number(types.get(b) === 'essay'))
    title = blueprint?.title || `Thi thử: ${track.name}`
    const minutes = blueprint?.minutes ?? Math.ceil(picked.length * 1.5)
    const defaultTimeLimit = Math.round((minutes * 60 * picked.length) / Math.max(1, blueprint?.questions ?? picked.length))
    timeLimit = body.time_limit_s == null ? defaultTimeLimit : clampInt(body.time_limit_s, 60, 7200, defaultTimeLimit)
    passPct = body.pass_pct == null ? blueprint?.pass_pct ?? 70 : clampInt(body.pass_pct, 50, 100, blueprint?.pass_pct ?? 70)
    if (domainFilter) {
      const domainName = blueprint?.domains.find(d => d.id === domainFilter)?.name ?? domainFilter
      title = `Checkpoint: ${domainName}`
    }
  }

  const selected = await loadQuestions(env, picked)
  const expectedById = new Map(pool.map(q => [q.id, q]))
  const versions = picked.map(id => selected.get(id))
  if (!versions.length || new Set(picked).size !== picked.length ||
      versions.some((q, i) => {
        const expected = expectedById.get(picked[i])
        return !q || !expected || q.active === 0 || q.track_id !== track.id ||
          q.domain !== expected.domain || q.type !== expected.type || q.difficulty !== expected.difficulty
      })) throw new HttpError(409, 'Ngân hàng vừa thay đổi. Tải lại trước khi tạo đề.')
  const snapshot = unscopedSnapshot(versions as QRow[])
  const id = uid('ex')
  await env.DB.prepare(
    `INSERT INTO exams (id, track_id, mode, title, question_ids, time_limit_s, pass_pct, started_at, question_snapshot_json)
     VALUES (?1, ?2, ?3, ?4, ?5, ?6, ?7, ?8, ?9)`,
  )
    .bind(id, track.id, mode, title, JSON.stringify(picked), timeLimit, passPct, Date.now(), snapshot)
    .run()
  return { id }
}

interface ExamRow {
  question_snapshot_json: string | null
  scope_json: string | null
  id: string
  track_id: string
  mode: 'short' | 'long'
  title: string
  question_ids: string
  time_limit_s: number | null
  pass_pct: number
  started_at: number
  submitted_at: number | null
  score: number | null
  max_score: number | null
  result: string | null
}

// Keep unscoped snapshots separate from assessment scope metadata. Older
// readers still see scope_json=NULL, so their UI cannot mistake a snapshot
// for a scoped assessment. They do not use the new immutable payload.
function storedSnapshot(e: ExamRow): StoredExamSnapshot | null {
  const unscoped = e.question_snapshot_json != null
  const scoped = e.scope_json != null
  if (!scoped && !unscoped) return null // legacy lookup for pre-snapshot unscoped exams
  const invalid = () => new HttpError(500, 'Phiên bản đề không hợp lệ; không chấm bằng dữ liệu thay thế.')
  if (scoped && unscoped) throw invalid()
  const parsed = parseJson<StoredExamSnapshot | null>(unscoped ? e.question_snapshot_json! : e.scope_json!, null)
  const ids = parseJson<string[]>(e.question_ids, [])
  if (!parsed || parsed.version !== 1 ||
      (unscoped ? parsed.kind !== UNSCOPED_SNAPSHOT_KIND : !['chapter', 'stage'].includes(parsed.kind)) ||
      !Array.isArray(parsed.question_snapshots) || !Array.isArray(ids) || !ids.length) throw invalid()
  const wanted = new Set(ids)
  const questions = parsed.question_snapshots
  if (wanted.size !== ids.length || questions.length !== ids.length ||
      new Set(questions.map(q => q?.id)).size !== wanted.size ||
      questions.some(q => !q || typeof q.id !== 'string' || !wanted.has(q.id) || q.track_id !== e.track_id ||
        typeof q.domain !== 'string' || !['single', 'multi', 'text', 'essay'].includes(q.type) ||
        typeof q.stem !== 'string' || (q.options !== null && typeof q.options !== 'string') ||
        typeof q.answer !== 'string' || typeof q.explanation !== 'string' ||
        !Number.isFinite(q.difficulty))) throw invalid()
  return parsed
}
async function examQuestions(env: Env, e: ExamRow, ids: string[]) {
  const snapshot = storedSnapshot(e)
  if (!snapshot) return loadQuestions(env, ids)
  const wanted = new Set(ids)
  return new Map(snapshot.question_snapshots.filter(q => wanted.has(q.id)).map(q => [q.id,q]))
}
function publicScope(e: ExamRow): AssessmentSnapshot | null {
  const snapshot = storedSnapshot(e)
  if (!snapshot || snapshot.kind === UNSCOPED_SNAPSHOT_KIND) return null
  const { question_snapshots: _answers, ...metadata } = snapshot
  return metadata
}

async function loadExam(env: Env, id: string): Promise<ExamRow> {
  const e = await env.DB.prepare('SELECT * FROM exams WHERE id = ?1').bind(id).first<ExamRow>()
  if (!e) throw new HttpError(404, 'Không tìm thấy bài thi')
  return e
}

function deadlineOf(e: ExamRow): number | null {
  return e.time_limit_s ? e.started_at + e.time_limit_s * 1000 : null
}

interface AnswerRow {
  question_id: string
  response: string | null
  flagged: number
  correct: number | null
  score: number | null
  feedback: string | null
}

function toAnswer(a: AnswerRow): ExamAnswer {
  return {
    question_id: a.question_id,
    response: parseJson<unknown>(a.response, null),
    flagged: !!a.flagged,
    correct: a.correct == null ? null : !!a.correct,
    score: a.score,
    feedback: a.feedback,
  }
}

export async function getExam(env: Env, id: string): Promise<Exam> {
  const e = await loadExam(env, id)
  const track = await loadTrack(env, e.track_id)
  const ids = parseJson<string[]>(e.question_ids, [])
  const qs = await examQuestions(env, e, ids)
  const answers = (await env.DB.prepare('SELECT * FROM exam_answers WHERE exam_id = ?1').bind(id).all<AnswerRow>()).results
  const graded = new Set(answers.filter((a) => a.correct != null || a.score != null).map((a) => a.question_id))
  const done = e.submitted_at != null
  const blueprint = parseJson<ExamBlueprint | null>(track.exam, null)
  const domainNames: Record<string, string> = {}
  for (const d of blueprint?.domains ?? []) domainNames[d.id] = d.name
  const linked = ids.length && (done || graded.size > 0) ? (await env.DB.prepare(`SELECT cc.content_id AS question_id, c.id, c.title FROM content_concepts cc
    JOIN concepts c ON c.id = cc.concept_id WHERE cc.content_type = 'question'
    AND cc.content_id IN (SELECT value FROM json_each(?1)) ORDER BY c.title`)
    .bind(JSON.stringify(ids)).all<{ question_id: string; id: string; title: string }>()).results : []
  const byQuestion = new Map<string, { id: string; title: string }[]>()
  for (const item of linked) byQuestion.set(item.question_id, [...(byQuestion.get(item.question_id) ?? []), { id: item.id, title: item.title }])

  const questions: ExamQuestion[] = ids
    .map((qid) => qs.get(qid))
    .filter((q): q is QRow => !!q)
    .map((q) => {
      // Reveal the answer only once the exam is submitted, or (short mode) once this question was checked.
      const reveal = done || (e.mode === 'short' && graded.has(q.id))
      return {
        id: q.id,
        domain: q.domain,
        type: q.type,
        stem: q.stem,
        options: parseJson<string[] | null>(q.options, null),
        difficulty: q.difficulty,
        ...(reveal ? { answer: parseJson<unknown>(q.answer, q.answer), explanation: q.explanation, concepts: byQuestion.get(q.id) ?? [] } : {}),
      }
    })

  return {
    id: e.id,
    scope: publicScope(e),
    track_id: e.track_id,
    track_name: track.name,
    lang: track.lang,
    mode: e.mode,
    title: e.title,
    time_limit_s: e.time_limit_s,
    pass_pct: e.pass_pct,
    started_at: e.started_at,
    submitted_at: e.submitted_at,
    deadline: deadlineOf(e),
    server_now: Date.now(),
    questions,
    answers: answers.map(toAnswer),
    score: e.score,
    max_score: e.max_score,
    result: parseJson<ExamResult | null>(e.result, null),
    domain_names: domainNames,
  }
}

function normalize(s: string): string {
  return s
    .normalize('NFKC')
    .toLowerCase()
    .replace(/[\s　]+/g, ' ')
    .replace(/^[\s"'“”‘’«»「」]+|[\s"'“”‘’«»「」.!?。！？,，;；:：]+$/g, '')
    .trim()
}

async function grade(env: Env, q: QRow, response: unknown, trackName: string): Promise<{ correct: number | null; score: number | null; feedback: string | null }> {
  const answer = parseJson<unknown>(q.answer, q.answer)
  switch (q.type) {
    case 'single': {
      const ok = typeof response === 'number' && response === answer
      return { correct: ok ? 1 : 0, score: ok ? 1 : 0, feedback: null }
    }
    case 'multi': {
      const want = (Array.isArray(answer) ? answer : []).map(Number).sort((a, b) => a - b)
      const got = (Array.isArray(response) ? response : []).map(Number).sort((a, b) => a - b)
      const ok = want.length === got.length && want.every((v, i) => v === got[i])
      return { correct: ok ? 1 : 0, score: ok ? 1 : 0, feedback: null }
    }
    case 'text': {
      const resp = typeof response === 'string' ? response : ''
      const accepted = (Array.isArray(answer) ? answer : [answer]).map(String)
      if (!resp.trim()) return { correct: 0, score: 0, feedback: null }
      if (accepted.some((a) => normalize(a) === normalize(resp))) return { correct: 1, score: 1, feedback: null }
      try {
        const j = await judgeText(env, { stem: q.stem, accepted, response: resp, trackName })
        return { correct: j.correct ? 1 : 0, score: j.correct ? 1 : 0, feedback: j.feedback ? `AI chấm: ${j.feedback}` : null }
      } catch {
        return { correct: 0, score: 0, feedback: 'Không khớp đáp án. AI không chấm được nên giữ kết quả sai.' }
      }
    }
    case 'essay': {
      const resp = typeof response === 'string' ? response.trim() : ''
      if (resp.split(/\s+/).length < 15 && resp.length < 40) {
        return { correct: 0, score: 0, feedback: 'Bài viết quá ngắn để chấm.' }
      }
      try {
        const g = await gradeEssay(env, { stem: q.stem, rubric: typeof answer === 'string' ? answer : q.answer, response: resp, trackName })
        const s = Math.round(g.score * 10) / 100
        return { correct: s >= 0.6 ? 1 : 0, score: s, feedback: `**${g.score}/10**\n\n${g.feedback}` }
      } catch (err) {
        return { correct: null, score: null, feedback: `Chưa chấm được: ${err instanceof Error ? err.message : err}. Bấm "Chấm lại bài viết" sau.` }
      }
    }
  }
}

function assertOpen(e: ExamRow) {
  if (e.submitted_at) throw new HttpError(409, 'Bài đã nộp, không sửa được câu trả lời nữa.')
  const dl = deadlineOf(e)
  if (dl && Date.now() > dl + GRACE_MS) throw new HttpError(409, 'Đã hết giờ làm bài. Hãy nộp bài để xem kết quả.')
}

function assertInExam(e: ExamRow, qid: string) {
  if (!parseJson<string[]>(e.question_ids, []).includes(qid)) throw new HttpError(404, 'Câu hỏi không thuộc bài này')
}

export async function saveAnswer(env: Env, examId: string, qid: string, body: { response?: unknown; flagged?: unknown }) {
  const e = await loadExam(env, examId)
  assertOpen(e)
  assertInExam(e, qid)
  storedSnapshot(e) // malformed private snapshots cannot create answer writes
  const existing = await env.DB.prepare('SELECT correct FROM exam_answers WHERE exam_id = ?1 AND question_id = ?2')
    .bind(examId, qid)
    .first<{ correct: number | null }>()
  if (e.mode === 'short' && existing && existing.correct != null) throw new HttpError(409, 'Câu này đã chấm.')
  await env.DB.prepare(
    `INSERT INTO exam_answers (exam_id, question_id, response, flagged, answered_at) VALUES (?1, ?2, ?3, ?4, ?5)
     ON CONFLICT(exam_id, question_id) DO UPDATE SET
       response = COALESCE(?3, response), flagged = COALESCE(?6, flagged), answered_at = ?5`,
  )
    .bind(
      examId,
      qid,
      body.response === undefined ? null : JSON.stringify(body.response),
      body.flagged ? 1 : 0,
      Date.now(),
      body.flagged === undefined ? null : body.flagged ? 1 : 0,
    )
    .run()
  return { ok: true }
}

/** Short mode: grade a single question immediately. */
export async function checkAnswer(env: Env, examId: string, qid: string, response: unknown): Promise<CheckResult> {
  const e = await loadExam(env, examId)
  if (e.mode !== 'short') throw new HttpError(400, 'Chỉ bài test ngắn mới chấm từng câu. Bài thi dài chấm khi nộp.')
  assertOpen(e)
  assertInExam(e, qid)
  const prev = await env.DB.prepare('SELECT correct FROM exam_answers WHERE exam_id = ?1 AND question_id = ?2')
    .bind(examId, qid)
    .first<{ correct: number | null }>()
  if (prev && prev.correct != null) throw new HttpError(409, 'Câu này đã chấm.')
  const q = (await examQuestions(env, e, [qid])).get(qid)!
  const track = await loadTrack(env, e.track_id)
  const g = await grade(env, q, response, track.name)
  await env.DB.prepare(
    `INSERT INTO exam_answers (exam_id, question_id, response, correct, score, feedback, answered_at) VALUES (?1, ?2, ?3, ?4, ?5, ?6, ?7)
     ON CONFLICT(exam_id, question_id) DO UPDATE SET response = ?3, correct = ?4, score = ?5, feedback = ?6, answered_at = ?7`,
  )
    .bind(examId, qid, JSON.stringify(response ?? null), g.correct, g.score, g.feedback, Date.now())
    .run()
  return {
    correct: g.correct == null ? null : !!g.correct,
    score: g.score,
    feedback: g.feedback,
    answer: parseJson<unknown>(q.answer, q.answer),
    explanation: q.explanation,
  }
}

export function answerText(q: { type: QuestionType; options: string | null; answer: string }): string {
  const opts = parseJson<string[]>(q.options, [])
  const ans = parseJson<unknown>(q.answer, q.answer)
  if (q.type === 'single' && typeof ans === 'number') return `${LETTERS[ans]}. ${opts[ans] ?? ''}`
  if (q.type === 'multi' && Array.isArray(ans)) return ans.map((i: number) => `${LETTERS[i]}. ${opts[i] ?? ''}`).join('\n')
  if (q.type === 'text') return (Array.isArray(ans) ? ans : [ans]).join(' / ')
  return String(ans)
}

async function computeResult(env: Env, e: ExamRow, mistakesAdded: number) {
  const ids = parseJson<string[]>(e.question_ids, [])
  const qs = await examQuestions(env, e, ids)
  const track = await loadTrack(env, e.track_id)
  const blueprint = parseJson<ExamBlueprint | null>(track.exam, null)
  const names = new Map((blueprint?.domains ?? []).map((d) => [d.id, d.name]))
  const answers = new Map(
    (await env.DB.prepare('SELECT * FROM exam_answers WHERE exam_id = ?1').bind(e.id).all<AnswerRow>()).results.map((a) => [a.question_id, a]),
  )
  const domains = new Map<string, { id: string; name: string; score: number; max: number }>()
  let score = 0
  for (const id of ids) {
    const q = qs.get(id)
    if (!q) continue
    const s = answers.get(id)?.score ?? 0
    score += s
    const d = domains.get(q.domain) ?? { id: q.domain, name: names.get(q.domain) ?? q.domain, score: 0, max: 0 }
    d.score += s
    d.max += 1
    domains.set(q.domain, d)
  }
  const max = ids.filter((id) => qs.has(id)).length
  const pct = max ? Math.round((score / max) * 1000) / 10 : 0
  const result: ExamResult = {
    pct,
    passed: pct >= e.pass_pct && Object.entries(publicScope(e)?.domain_pass_pct ?? {}).every(([id, minimum]) => { const d = domains.get(id); return !!d && d.max > 0 && 100*d.score/d.max >= minimum }),
    domains: [...domains.values()].map((d) => ({ ...d, score: Math.round(d.score * 100) / 100 })),
    mistakes_added: mistakesAdded,
  }
  return { score: Math.round(score * 100) / 100, max, result }
}

export async function submitExam(env: Env, examId: string): Promise<Exam> {
  const e = await loadExam(env, examId)
  if (e.submitted_at) return getExam(env, examId)
  const ids = parseJson<string[]>(e.question_ids, [])
  const qs = await examQuestions(env, e, ids)
  const track = await loadTrack(env, e.track_id)
  const answers = new Map(
    (await env.DB.prepare('SELECT * FROM exam_answers WHERE exam_id = ?1').bind(examId).all<AnswerRow>()).results.map((a) => [a.question_id, a]),
  )
  const now = Date.now()
  const stmts: D1PreparedStatement[] = []
  const graded = new Map<string, { correct: number | null; response: unknown }>()

  // Grade sequentially: free AI tiers rate-limit bursts.
  for (const id of ids) {
    const q = qs.get(id)
    if (!q) continue
    const a = answers.get(id)
    if (a && (a.correct != null || a.score != null)) {
      graded.set(id, { correct: a.correct, response: parseJson(a.response, null) })
      continue
    }
    const response = a ? parseJson<unknown>(a.response, null) : null
    const g = response == null || response === '' ? { correct: 0, score: 0, feedback: 'Bỏ trống.' } : await grade(env, q, response, track.name)
    graded.set(id, { correct: g.correct, response })
    stmts.push(
      env.DB.prepare(
        `INSERT INTO exam_answers (exam_id, question_id, response, flagged, correct, score, feedback, answered_at)
         VALUES (?1, ?2, ?3, 0, ?4, ?5, ?6, ?7)
         ON CONFLICT(exam_id, question_id) DO UPDATE SET correct = ?4, score = ?5, feedback = ?6, answered_at = COALESCE(answered_at, ?7)`,
      ).bind(examId, id, JSON.stringify(response), g.correct, g.score, g.feedback, now),
    )
  }

  // Wrong objective answers become flashcards in the track's "Lỗi sai" deck.
  const deckId = `mistakes-${track.id}`
  const wrong = ids.map((id) => qs.get(id)).filter((q): q is QRow => !!q && q.type !== 'essay' && graded.get(q.id)?.correct === 0)
  const mistakeWrites: number[] = []
  if (wrong.length) {
    stmts.push(
      env.DB.prepare(
        `INSERT OR IGNORE INTO decks (id, track_id, name, description, source, created_at)
         SELECT ?1, ?2, ?3, ?4, 'mistake', ?5 WHERE EXISTS(SELECT 1 FROM questions q WHERE q.track_id=?2 AND q.active=1 AND q.id IN (SELECT value FROM json_each(?6)))`,
      ).bind(deckId, track.id, `Câu làm sai (${track.name})`, 'Tự thêm khi bạn trả lời sai trong bài test.', now, JSON.stringify(wrong.map(q => q.id))),
    )
    for (const q of wrong) {
      const opts = parseJson<string[]>(q.options, [])
      const front = opts.length ? `${q.stem}\n\n${opts.map((o, i) => `${LETTERS[i]}. ${o}`).join('\n')}` : q.stem
      const back = `${answerText(q)}${q.explanation ? `\n\n${q.explanation}` : ''}`
      mistakeWrites.push(stmts.length)
      stmts.push(
        env.DB.prepare(
          `INSERT INTO cards (id, deck_id, front, back, tags, position, source, created_at)
           SELECT ?1, ?2, ?3, ?4, ?5, 0, 'mistake', ?6
           WHERE EXISTS(SELECT 1 FROM questions q WHERE q.id=?7 AND q.track_id=?8 AND q.active=1)
             AND EXISTS(SELECT 1 FROM decks d WHERE d.id=?2 AND d.track_id=?8 AND d.source='mistake')
           ON CONFLICT(id) DO UPDATE SET suspended = 0 WHERE cards.source='mistake' AND cards.deck_id=?2`,
        ).bind(`m_${q.id}`, deckId, front, back, JSON.stringify([q.domain]), now, q.id, track.id),
        // A repeated active mistake resets the generated card, never a historical
        // retired version or a colliding user-owned card.
        env.DB.prepare(`DELETE FROM card_state WHERE card_id=?1 AND EXISTS(
          SELECT 1 FROM cards c JOIN decks d ON d.id=c.deck_id JOIN questions q ON q.id=?2
          WHERE c.id=?1 AND c.source='mistake' AND d.id=?3 AND d.source='mistake' AND d.track_id=?4 AND q.track_id=?4 AND q.active=1
        )`).bind(`m_${q.id}`, q.id, deckId, track.id),
      )
    }
  }
  stmts.push(env.DB.prepare('UPDATE exams SET submitted_at = ?2 WHERE id = ?1').bind(examId, now))
  const writes = await env.DB.batch(stmts)

  const fresh = await loadExam(env, examId)
  const r = await computeResult(env, fresh, mistakeWrites.reduce((n,i) => n + Number(writes[i]?.meta.changes ?? 0),0))
  await env.DB.prepare('UPDATE exams SET score = ?2, max_score = ?3, result = ?4 WHERE id = ?1')
    .bind(examId, r.score, r.max, JSON.stringify(r.result))
    .run()
  return getExam(env, examId)
}

/** Re-run AI grading for an essay whose first grading failed or that the learner disputes. */
export async function regradeEssay(env: Env, examId: string, qid: string): Promise<Exam> {
  const e = await loadExam(env, examId)
  if (!e.submitted_at) throw new HttpError(400, 'Nộp bài trước rồi mới chấm lại.')
  assertInExam(e, qid)
  const q = (await examQuestions(env, e, [qid])).get(qid)
  if (!q || q.type !== 'essay') throw new HttpError(400, 'Chỉ chấm lại được bài viết.')
  const a = await env.DB.prepare('SELECT response FROM exam_answers WHERE exam_id = ?1 AND question_id = ?2')
    .bind(examId, qid)
    .first<{ response: string | null }>()
  const track = await loadTrack(env, e.track_id)
  const g = await grade(env, q, parseJson<unknown>(a?.response, ''), track.name)
  await env.DB.prepare('UPDATE exam_answers SET correct = ?3, score = ?4, feedback = ?5 WHERE exam_id = ?1 AND question_id = ?2')
    .bind(examId, qid, g.correct, g.score, g.feedback)
    .run()
  const prev = parseJson<ExamResult | null>(e.result, null)
  const r = await computeResult(env, e, prev?.mistakes_added ?? 0)
  await env.DB.prepare('UPDATE exams SET score = ?2, max_score = ?3, result = ?4 WHERE id = ?1')
    .bind(examId, r.score, r.max, JSON.stringify(r.result))
    .run()
  return getExam(env, examId)
}

export async function essayAttempts(env: Env, questionId: string): Promise<EssayAttempt[]> {
  const question = await env.DB.prepare("SELECT id FROM questions WHERE id = ?1 AND type = 'essay'")
    .bind(questionId).first<{ id: string }>()
  if (!question) throw new HttpError(404, 'Không tìm thấy câu viết.')
  const rows = (await env.DB.prepare(`SELECT e.id AS exam_id, e.submitted_at, a.score, a.response
    FROM exam_answers a JOIN exams e ON e.id = a.exam_id
    WHERE a.question_id = ?1 AND e.submitted_at IS NOT NULL
    ORDER BY e.submitted_at DESC, e.id DESC LIMIT 5`)
    .bind(questionId).all<{ exam_id: string; submitted_at: number; score: number | null; response: string | null }>()).results
  return rows.map((row) => ({ exam_id: row.exam_id, submitted_at: row.submitted_at, score: row.score, response: parseJson<string>(row.response, '') }))
}

export async function listExams(env: Env, trackId?: string, limit = 50): Promise<ExamSummary[]> {
  const r = await env.DB.prepare(
    `SELECT e.id, e.track_id, t.name AS track_name, e.mode, e.title, e.started_at, e.submitted_at, e.score, e.max_score, e.result,
            json_array_length(e.question_ids) AS count
     FROM exams e JOIN tracks t ON t.id = e.track_id
     WHERE (?1 IS NULL OR e.track_id = ?1) ORDER BY e.started_at DESC LIMIT ?2`,
  )
    .bind(trackId ?? null, limit)
    .all<ExamSummary & { result: string | null }>()
  return r.results.map(({ result, ...e }) => {
    const res = parseJson<ExamResult | null>(result, null)
    return { ...e, pct: res?.pct ?? null, passed: res ? res.passed : null }
  })
}
