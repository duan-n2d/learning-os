import { useEffect, useMemo, useRef, useState } from 'react'
import { Link, useNavigate, useParams } from 'react-router'
import type { CheckResult, EssayAttempt, Exam, ExamAnswer, ExamQuestion } from '../../shared/types'
import { Page, Row } from '../components/Page'
import { Failure, InlineError, Loading, Markdown } from '../components/bits'
import { api, errMsg } from '../lib/api'
import { useApi, useNow, useTitle } from '../lib/hooks'
import { clock, contentLang, dayMonthYear, minutesText } from '../lib/format'

const LETTER = (i: number) => String.fromCharCode(65 + i)
const essayScore = (score: number) => `${Math.round(score * 100) / 10}/10 nội bộ`

function isAnswered(r: unknown) {
  if (r == null) return false
  if (typeof r === 'string') return r.trim().length > 0
  if (Array.isArray(r)) return r.length > 0
  return true
}

export function ExamScreen() {
  const { id = '' } = useParams()
  const { data, error, loading, reload, setData } = useApi<Exam>(`/exams/${id}`)
  useTitle(data ? (data.submitted_at ? 'Kết quả bài làm' : data.mode === 'long' ? 'Thi thử' : 'Test ngắn') : 'Bài làm')

  if (loading && !data) {
    return (
      <Page bare>
        <Loading>Đang mở đề…</Loading>
      </Page>
    )
  }
  if (error || !data) {
    return (
      <Page>
        <Failure error={error ?? 'Không mở được bài làm.'} retry={reload} />
      </Page>
    )
  }
  if (data.questions.length === 0) {
    return (
      <Page>
        <Row m="Lỗi" mClass="m--red">
          <p className="measure">
            Đề này không còn câu hỏi nào (có thể câu hỏi đã bị xoá khỏi ngân hàng). <Link to={`/tracks/${data.track_id}`}>Về track để tạo đề mới</Link>.
          </p>
        </Row>
      </Page>
    )
  }
  return <>
    {data.scope && <aside className="card stack" role="status" style={{ margin: '1rem auto', maxWidth: '76rem' }}>
      <strong>{data.scope.stage} · {data.scope.title}{data.scope.optional ? ' · tùy chọn' : ''}</strong>
      <p>Đề lưu phạm vi và phiên bản câu hỏi khi tạo; không lấy câu ngoài danh sách bù vào. Điểm test không thay thế rubric sản phẩm hoặc đánh giá năng lực thực tế.</p>
      {!!Object.keys(data.scope.domain_pass_pct).length && <p>Ngưỡng riêng: {Object.entries(data.scope.domain_pass_pct).map(([d,p]) => `${d} ≥ ${p}%`).join('; ')}.</p>}
      {!!data.submitted_at && !data.result?.passed && <details><summary>Bài cần ôn lại</summary><ul>{data.scope.required_lessons.map(id => <li key={id}><Link to={'/tracks/'+data.track_id+'?lesson='+encodeURIComponent(id)}>{id.replace(data.track_id+'--','')}</Link></li>)}</ul></details>}
    </aside>}
    {data.submitted_at ? <ResultView exam={data} setExam={setData} /> : data.mode === 'short' ? <ShortTest exam={data} setExam={setData} /> : <LongExam exam={data} setExam={setData} />}
  </>
}

// ---------------------------------------------------------------- answer input

function AnswerInput({
  q,
  value,
  onChange,
  disabled,
  lang,
  name,
}: {
  q: ExamQuestion
  value: unknown
  onChange: (v: unknown) => void
  disabled?: boolean
  lang?: string
  name: string
}) {
  if (q.type === 'single' || q.type === 'multi') {
    const multi = q.type === 'multi'
    const chosen = multi ? ((value as number[] | null) ?? []) : value
    return (
      <fieldset className="opts" disabled={disabled}>
        <legend className="small muted">{multi ? 'Chọn tất cả đáp án đúng' : 'Chọn một đáp án'}</legend>
        {(q.options ?? []).map((o, i) => {
          const on = multi ? (chosen as number[]).includes(i) : chosen === i
          return (
            <label key={i} className={'opt' + (on ? ' opt--on' : '')}>
              <input
                type={multi ? 'checkbox' : 'radio'}
                name={name}
                checked={on}
                onChange={() => {
                  if (!multi) onChange(i)
                  else {
                    const cur = chosen as number[]
                    onChange(on ? cur.filter((x) => x !== i) : [...cur, i].sort((a, b) => a - b))
                  }
                }}
              />
              <span className="opt__letter" aria-hidden="true">
                {LETTER(i)}
              </span>
              <span lang={lang}>{o}</span>
            </label>
          )
        })}
      </fieldset>
    )
  }
  if (q.type === 'text') {
    return (
      <label className="field">
        <span className="small muted">Điền câu trả lời</span>
        <input className="input textarea--tim" value={(value as string) ?? ''} onChange={(e) => onChange(e.target.value)} disabled={disabled} lang={lang} autoComplete="off" />
      </label>
    )
  }
  const text = (value as string) ?? ''
  const words = text.trim() ? text.trim().split(/\s+/).length : 0
  return (
    <label className="field essay">
      <span className="small muted">Bài viết của bạn ({words} từ)</span>
      <textarea className="textarea textarea--tim essay__box" rows={12} value={text} onChange={(e) => onChange(e.target.value)} disabled={disabled} lang={lang} />
    </label>
  )
}

function answerLabel(q: ExamQuestion, a: unknown) {
  if (a == null) return ''
  if (q.type === 'single' && typeof a === 'number') return `${LETTER(a)}. ${q.options?.[a] ?? ''}`
  if (q.type === 'multi' && Array.isArray(a)) return (a as number[]).map((i) => `${LETTER(i)}. ${q.options?.[i] ?? ''}`).join('; ')
  if (Array.isArray(a)) return (a as string[]).join(' / ')
  return String(a)
}

function Explain({ q, response }: { q: ExamQuestion; response: unknown }) {
  const [st, setSt] = useState<{ busy: boolean; text: string | null; err: string | null }>({ busy: false, text: null, err: null })
  async function go() {
    setSt({ busy: true, text: null, err: null })
    try {
      const r = await api<{ text: string }>('/ai/explain', { body: { question_id: q.id, user_answer: response } })
      setSt({ busy: false, text: r.text, err: null })
    } catch (e) {
      setSt({ busy: false, text: null, err: `Chưa tạo được giải thích: ${errMsg(e)} Đọc giải thích có sẵn ở trên trong lúc chờ.` })
    }
  }
  return (
    <div className="stack">
      {!st.text && (
        <button type="button" className="btn btn--quiet" onClick={go} disabled={st.busy}>
          {st.busy ? 'Đang hỏi AI…' : 'Giải thích vì sao sai'}
        </button>
      )}
      {st.text && <Markdown text={st.text} className="prose ai-box" />}
      <InlineError error={st.err} />
    </div>
  )
}

// ---------------------------------------------------------------- short test

function ShortTest({ exam, setExam }: { exam: Exam; setExam: (e: Exam) => void }) {
  const lang = contentLang(exam.lang)
  const answersById = useMemo(() => new Map(exam.answers.map((a) => [a.question_id, a])), [exam.answers])
  const firstOpen = exam.questions.findIndex((q) => answersById.get(q.id)?.correct == null && answersById.get(q.id)?.score == null)
  const [idx, setIdx] = useState(firstOpen === -1 ? exam.questions.length - 1 : firstOpen)
  const [responses, setResponses] = useState<Record<string, unknown>>(() => Object.fromEntries(exam.answers.map((a) => [a.question_id, a.response])))
  const [checks, setChecks] = useState<Record<string, CheckResult>>(() => {
    const out: Record<string, CheckResult> = {}
    for (const q of exam.questions) {
      const a = answersById.get(q.id)
      if (a && (a.correct != null || a.score != null))
        out[q.id] = { correct: a.correct, score: a.score, feedback: a.feedback, answer: q.answer, explanation: q.explanation ?? '' }
    }
    return out
  })
  const [busy, setBusy] = useState<string | null>(null)
  const [err, setErr] = useState<string | null>(null)
  const q = exam.questions[idx]
  const check = checks[q.id]
  const doneCount = Object.keys(checks).length
  const correctCount = Object.values(checks).filter((c) => c.correct).length
  const last = idx === exam.questions.length - 1

  async function doCheck() {
    setBusy('check')
    setErr(null)
    try {
      const r = await api<CheckResult>(`/exams/${exam.id}/check/${q.id}`, { body: { response: responses[q.id] ?? null } })
      setChecks((c) => ({ ...c, [q.id]: r }))
    } catch (e) {
      setErr(errMsg(e))
    } finally {
      setBusy(null)
    }
  }
  async function submit() {
    setBusy('submit')
    setErr(null)
    try {
      setExam(await api<Exam>(`/exams/${exam.id}/submit`, { body: {} }))
    } catch (e) {
      setErr(errMsg(e))
      setBusy(null)
    }
  }

  return (
    <Page bare topEnd={<Link to={`/tracks/${exam.track_id}`}>Rời bài, làm tiếp sau</Link>}>
      <Row>
        <div className="stack">
          <h1>{exam.title}</h1>
          <p className="small muted">
            Đã làm {doneCount}/{exam.questions.length}, đúng {correctCount}
          </p>
        </div>
      </Row>
      <Row
        gap
        m={
          <span>
            <strong>
              Câu {idx + 1}/{exam.questions.length}
            </strong>
            <br />
            {exam.domain_names[q.domain] ?? q.domain}
          </span>
        }
      >
        <div className="stack-lg measure">
          <div lang={lang}>
            <Markdown text={q.stem} className="prose q-stem" />
          </div>
          <AnswerInput q={q} name={q.id} lang={lang} value={responses[q.id] ?? null} onChange={(v) => setResponses((r) => ({ ...r, [q.id]: v }))} disabled={!!check || busy !== null} />
          {!check && (
            <div className="inline">
              <button type="button" className="btn btn--primary" onClick={doCheck} disabled={busy !== null || !isAnswered(responses[q.id])}>
                {busy === 'check' ? (q.type === 'essay' ? 'AI đang chấm bài viết…' : 'Đang chấm…') : 'Kiểm tra'}
              </button>
              {!last && (
                <button type="button" className="btn btn--quiet" onClick={() => setIdx(idx + 1)}>
                  Bỏ qua câu này
                </button>
              )}
            </div>
          )}
          <InlineError error={err} />
        </div>
      </Row>
      {check && (
        <Row m={<span className={check.correct === false ? 'mark-bad' : 'mark-ok'}>{q.type === 'essay' ? (check.score == null ? 'chưa chấm' : essayScore(check.score)) : check.correct === false ? 'Sai' : check.correct ? 'Đúng' : 'chưa chấm'}</span>}>
          <div className="stack measure" role="status">
            {check.correct === false && (
              <p>
                Đáp án: <span className="tim">{answerLabel(q, check.answer)}</span>
              </p>
            )}
            {check.feedback && <Markdown text={check.feedback} />}
            {check.explanation && <Markdown text={check.explanation} className="prose muted-prose" />}
            {check.correct === false && <Explain q={q} response={responses[q.id]} />}
            <div className="inline">
              {!last ? (
                <button type="button" className="btn btn--primary" onClick={() => setIdx(idx + 1)} autoFocus>
                  Câu tiếp theo
                </button>
              ) : (
                <button type="button" className="btn btn--primary" onClick={submit} disabled={busy !== null}>
                  {busy === 'submit' ? 'Đang tính điểm…' : 'Nộp bài và xem điểm'}
                </button>
              )}
            </div>
          </div>
        </Row>
      )}
      {doneCount > 0 && !check && last && (
        <Row>
          <button type="button" className="btn" onClick={submit} disabled={busy !== null}>
            Nộp bài và xem điểm
          </button>
        </Row>
      )}
    </Page>
  )
}

// ---------------------------------------------------------------- long exam

function useMobile() {
  const [m, setM] = useState(() => window.matchMedia('(max-width: 640px)').matches)
  useEffect(() => {
    const mq = window.matchMedia('(max-width: 640px)')
    const f = () => setM(mq.matches)
    mq.addEventListener('change', f)
    return () => mq.removeEventListener('change', f)
  }, [])
  return m
}

function LongExam({ exam, setExam }: { exam: Exam; setExam: (e: Exam) => void }) {
  const lang = contentLang(exam.lang)
  const [offset] = useState(() => exam.server_now - Date.now())
  const now = useNow(1000, offset)
  const mobile = useMobile()
  const [idx, setIdx] = useState(0)
  const [answers, setAnswers] = useState<Record<string, ExamAnswer>>(() => Object.fromEntries(exam.answers.map((a) => [a.question_id, a])))
  const [saveErr, setSaveErr] = useState<string | null>(null)
  const [confirming, setConfirming] = useState(false)
  const [busy, setBusy] = useState(false)
  const [err, setErr] = useState<string | null>(null)
  const timers = useRef<Record<string, ReturnType<typeof setTimeout>>>({})
  const submitted = useRef(false)

  const q = exam.questions[idx]
  const total = exam.time_limit_s ? exam.time_limit_s * 1000 : null
  const left = exam.deadline ? Math.max(0, exam.deadline - now) : null
  const answeredCount = exam.questions.filter((x) => isAnswered(answers[x.id]?.response)).length
  const flaggedCount = exam.questions.filter((x) => answers[x.id]?.flagged).length

  async function put(qid: string, patch: { response?: unknown; flagged?: boolean }) {
    try {
      await api(`/exams/${exam.id}/answers/${qid}`, { method: 'PUT', body: patch })
      setSaveErr(null)
    } catch (e) {
      setSaveErr(`Chưa lưu được câu trả lời: ${errMsg(e)} Câu trả lời vẫn ở trên máy, sẽ gửi lại khi bạn sửa hoặc nộp bài.`)
    }
  }

  function setResponse(v: unknown) {
    const cur = answers[q.id]
    setAnswers((a) => ({ ...a, [q.id]: { question_id: q.id, flagged: cur?.flagged ?? false, correct: null, score: null, feedback: null, response: v } }))
    clearTimeout(timers.current[q.id])
    const delay = q.type === 'text' || q.type === 'essay' ? 800 : 0
    const qid = q.id
    timers.current[qid] = setTimeout(() => void put(qid, { response: v }), delay)
  }

  function toggleFlag() {
    const cur = answers[q.id]
    const flagged = !cur?.flagged
    setAnswers((a) => ({ ...a, [q.id]: { question_id: q.id, response: cur?.response ?? null, correct: null, score: null, feedback: null, flagged } }))
    void put(q.id, { flagged })
  }

  async function submit() {
    if (submitted.current) return
    submitted.current = true
    setBusy(true)
    setErr(null)
    // Flush pending text answers first.
    const pending = Object.keys(timers.current)
    for (const qid of pending) clearTimeout(timers.current[qid])
    try {
      await Promise.all(pending.filter((qid) => answers[qid]).map((qid) => put(qid, { response: answers[qid].response })))
      setExam(await api<Exam>(`/exams/${exam.id}/submit`, { body: {} }))
    } catch (e) {
      submitted.current = false
      setErr(errMsg(e))
      setBusy(false)
    }
  }

  useEffect(() => {
    if (left === 0 && !submitted.current) void submit()
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [left])

  const list = (
    <ol className="qnums" aria-label="Danh sách câu">
      {exam.questions.map((x, i) => {
        const a = answers[x.id]
        const cls = ['qnum', isAnswered(a?.response) ? 'qnum--done' : '', a?.flagged ? 'qnum--flag' : '', i === idx ? 'qnum--current' : ''].join(' ')
        return (
          <li key={x.id}>
            <button
              type="button"
              className={cls}
              aria-current={i === idx ? 'step' : undefined}
              aria-label={`Câu ${i + 1}${isAnswered(a?.response) ? ', đã làm' : ', chưa làm'}${a?.flagged ? ', cần xem lại' : ''}`}
              onClick={() => setIdx(i)}
            >
              {i + 1}
              {a?.flagged ? '?' : ''}
            </button>
          </li>
        )
      })}
    </ol>
  )

  const timeLine =
    left != null ? (
      <span className="exam-clock" aria-live={left < 5 * 60000 ? 'polite' : 'off'}>
        <strong className={left < 5 * 60000 ? 'red' : undefined}>còn {minutesText(Math.ceil(left / 60000))}</strong>
        <br />
        nộp trước {clock(exam.deadline!)}
      </span>
    ) : null

  return (
    <Page bare ink={total && left != null ? 1 - left / total : null} topEnd={<span className="small muted">Bài được lưu từng câu</span>}>
      <Row m={timeLine}>
        <div className="stack">
          <h1>{exam.title}</h1>
          <p className="small muted">
            {exam.track_name}. Đã làm {answeredCount}/{exam.questions.length}
            {flaggedCount ? `, ${flaggedCount} câu cần xem lại` : ''}. Đạt từ {exam.pass_pct}%.
          </p>
        </div>
      </Row>
      <div className="row exam-grid">
        <div className="m exam-grid__nums">
          {mobile ? (
            <details className="qnums-wrap">
              <summary>Danh sách câu</summary>
              {list}
            </details>
          ) : (
            list
          )}
        </div>
        <div className="b stack-lg measure">
          <div className="stack">
            <p className="small muted">
              <strong className="ink">Câu {idx + 1}</strong>, {exam.domain_names[q.domain] ?? q.domain}
            </p>
            <div lang={lang}>
              <Markdown text={q.stem} className="prose q-stem" />
            </div>
          </div>
          <AnswerInput q={q} name={q.id} lang={lang} value={answers[q.id]?.response ?? null} onChange={setResponse} disabled={busy} />
          <div className="inline">
            <button type="button" className="btn" onClick={() => setIdx(Math.max(0, idx - 1))} disabled={idx === 0}>
              Câu trước
            </button>
            <button type="button" className="btn" onClick={() => setIdx(Math.min(exam.questions.length - 1, idx + 1))} disabled={idx === exam.questions.length - 1}>
              Câu sau
            </button>
            <button type="button" className="btn btn--quiet" aria-pressed={!!answers[q.id]?.flagged} onClick={toggleFlag}>
              {answers[q.id]?.flagged ? 'Bỏ đánh dấu xem lại' : 'Đánh dấu xem lại'}
            </button>
          </div>
          <InlineError error={saveErr} />
          <div className="stack exam-submit">
            {confirming ? (
              <>
                <p>
                  {answeredCount < exam.questions.length
                    ? `Còn ${exam.questions.length - answeredCount} câu chưa làm${flaggedCount ? ` và ${flaggedCount} câu đánh dấu xem lại` : ''}. Nộp bài bây giờ?`
                    : flaggedCount
                      ? `Còn ${flaggedCount} câu đánh dấu xem lại. Nộp bài bây giờ?`
                      : 'Đã làm hết các câu. Nộp bài bây giờ?'}
                </p>
                <div className="inline">
                  <button type="button" className="btn btn--primary" onClick={submit} disabled={busy}>
                    {busy ? 'Đang chấm bài…' : 'Nộp bài'}
                  </button>
                  <button type="button" className="btn btn--quiet" onClick={() => setConfirming(false)} disabled={busy}>
                    Làm tiếp
                  </button>
                </div>
              </>
            ) : (
              <button type="button" className="btn" onClick={() => setConfirming(true)}>
                Nộp bài
              </button>
            )}
            {busy && <p className="small muted">Bài viết được AI chấm lần lượt, có thể mất một phút.</p>}
            <InlineError error={err} />
          </div>
        </div>
      </div>
    </Page>
  )
}

// ---------------------------------------------------------------- result

function ResultView({ exam, setExam }: { exam: Exam; setExam: (e: Exam) => void }) {
  const nav = useNavigate()
  const lang = contentLang(exam.lang)
  const [onlyWrong, setOnlyWrong] = useState(false)
  const [regrading, setRegrading] = useState<string | null>(null)
  const [retrying, setRetrying] = useState<string | null>(null)
  const [retryingDomain, setRetryingDomain] = useState<string | null>(null)
  const [err, setErr] = useState<string | null>(null)
  const answers = new Map(exam.answers.map((a) => [a.question_id, a]))
  const r = exam.result
  const pctVal = r?.pct ?? (exam.max_score ? Math.round(((exam.score ?? 0) / exam.max_score) * 100) : 0)
  const wrongCount = exam.questions.filter((q) => answers.get(q.id)?.correct === false || !answers.get(q.id)).length

  async function regrade(qid: string) {
    setRegrading(qid)
    setErr(null)
    try {
      setExam(await api<Exam>(`/exams/${exam.id}/regrade/${qid}`, { body: {} }))
    } catch (e) {
      setErr(errMsg(e))
    } finally {
      setRegrading(null)
    }
  }

  async function retryEssay(qid: string) {
    setRetrying(qid)
    setErr(null)
    try {
      const next = await api<{ id: string }>('/exams', { body: { track_id: exam.track_id, mode: 'short', retry_question_id: qid } })
      nav(`/exam/${next.id}`)
    } catch (e) {
      setErr(errMsg(e))
      setRetrying(null)
    }
  }

  async function practiceDomain(domain: string) {
    setRetryingDomain(domain)
    setErr(null)
    try {
      const next = await api<{ id: string }>('/exams', { body: { track_id: exam.track_id, mode: 'short', domain, count: 5 } })
      nav(`/exam/${next.id}`)
    } catch (e) {
      setErr(errMsg(e))
      setRetryingDomain(null)
    }
  }

  return (
    <Page>
      <Row m={<span className="m--score">{`${exam.score ?? 0}/${exam.max_score ?? exam.questions.length}`}</span>}>
        <div className="stack measure">
          <h1>{exam.title}</h1>
          <p className="lead">
            {r ? (r.passed ? 'Đạt' : 'Chưa đạt') : 'Đã chấm'}: {pctVal}%, cần {exam.pass_pct}%.
          </p>
          <p className="small muted">
            {exam.track_name}. {exam.mode === 'long' ? 'Thi thử' : 'Test ngắn'}, nộp lúc {clock(exam.submitted_at!)}.
          </p>
          {r && r.mistakes_added > 0 && (
            <p className="ui">
              {r.mistakes_added} câu làm sai đã thành thẻ ôn. <Link to="/review">Ôn chúng trong Ôn tập</Link>.
            </p>
          )}
        </div>
      </Row>

      {r && r.domains.length > 0 && (
        <Row gap m="theo phần">
          <div className="tbl-wrap">
            <table className="tbl">
              <thead>
                <tr>
                  <th>Phần</th>
                  <th className="num">Điểm</th>
                  <th className="num">Tỉ lệ</th>
                </tr>
              </thead>
              <tbody>
                {r.domains.map((d) => (
                  <tr key={d.id}>
                    <td>{d.name}</td>
                    <td className="num">
                      {Math.round(d.score * 10) / 10}/{d.max}
                    </td>
                    <td className={'num' + (d.max && d.score / d.max < exam.pass_pct / 100 ? ' red' : '')}>{d.max ? Math.round((d.score / d.max) * 100) : 0}%</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </Row>
      )}

      <Row gap>
        <div className="inline">
          <h2>Xem lại từng câu</h2>
          {wrongCount > 0 && (
            <label className="check small">
              <input type="checkbox" checked={onlyWrong} onChange={(e) => setOnlyWrong(e.target.checked)} />
              <span>Chỉ xem {wrongCount} câu sai hoặc bỏ trống</span>
            </label>
          )}
        </div>
      </Row>
      <InlineError error={err} />

      <ol>
        {exam.questions.map((q, i) => {
          const a = answers.get(q.id)
          const wrong = !a || a.correct === false
          if (onlyWrong && !wrong) return null
          const isEssay = q.type === 'essay'
          const mark = isEssay ? (
            <span className="mark-ok">{a?.score != null ? essayScore(a.score) : 'chưa chấm'}</span>
          ) : !a || !isAnswered(a.response) ? (
            <span className="mark-bad">Bỏ trống</span>
          ) : a.correct ? (
            <span className="mark-ok">✓ Đúng</span>
          ) : (
            <span className="mark-bad">Sai</span>
          )
          return (
            <Row
              as="li"
              key={q.id}
              m={
                <span>
                  Câu {i + 1}
                  <br />
                  {mark}
                </span>
              }
              className={'result-q' + (wrong && !isEssay ? ' result-q--wrong' : '')}
            >
              <div className="stack measure">
                <div lang={lang}>
                  <Markdown text={q.stem} className="prose q-stem" />
                </div>
                {q.options ? (
                  <ul className="opts-plain" lang={lang}>
                    {q.options.map((o, k) => {
                      const right = Array.isArray(q.answer) ? (q.answer as number[]).includes(k) : q.answer === k
                      const mine = Array.isArray(a?.response) ? (a!.response as number[]).includes(k) : a?.response === k
                      return (
                        <li key={k} className={right ? 'tim' : mine ? 'red' : undefined}>
                          {LETTER(k)}. {o}
                          {right && mine ? ' (bạn chọn, đúng)' : right ? ' (đáp án)' : mine ? ' (bạn chọn)' : ''}
                        </li>
                      )
                    })}
                  </ul>
                ) : isEssay ? (
                  <div className="stack">
                    <p className="small muted">Bài của bạn</p>
                    <p className="tim essay-read" lang={lang}>
                      {String(a?.response ?? '') || 'Bỏ trống'}
                    </p>
                  </div>
                ) : (
                  <p>
                    Bạn điền: <span className={a?.correct ? 'tim' : 'red'}>{String(a?.response ?? '') || 'bỏ trống'}</span>
                    {!a?.correct && (
                      <>
                        . Đáp án: <span className="tim">{answerLabel(q, q.answer)}</span>
                      </>
                    )}
                  </p>
                )}
                {a?.feedback && <Markdown text={a.feedback} />}
                {q.explanation && <Markdown text={q.explanation} className="prose muted-prose" />}
                {isEssay && <>
                  <p className="small muted">Điểm AI là ước tính nội bộ theo rubric, không phải band IELTS hay chứng nhận trình độ.</p>
                  <div className="inline">
                    <button type="button" className="btn btn--quiet" onClick={() => regrade(q.id)} disabled={regrading !== null || retrying !== null}>
                      {regrading === q.id ? 'AI đang chấm lại…' : 'Chấm lại bài viết'}
                    </button>
                    <button type="button" className="btn btn--primary" onClick={() => retryEssay(q.id)} disabled={retrying !== null || regrading !== null}>
                      {retrying === q.id ? 'Đang mở bản mới…' : 'Viết lại đề này'}
                    </button>
                  </div>
                  <EssayHistory questionId={q.id} currentExamId={exam.id} lang={lang} />
                </>}
                {wrong && !isEssay && <Explain q={q} response={a?.response ?? null} />}
                {!!q.concepts?.length && <p className="small">
                  {wrong ? 'Học lại khái niệm: ' : 'Khái niệm liên quan: '}
                  {q.concepts.map((concept, index) => <span key={concept.id}>{index > 0 && ' · '}<Link to={`/concepts/${concept.id}`}>{concept.title}</Link></span>)}
                </p>}
                {wrong && !isEssay && !q.concepts?.length && <div className="stack">
                  <p className="small muted">Câu này chưa được gắn khái niệm cụ thể. Bạn vẫn có thể luyện tiếp theo phần.</p>
                  <button type="button" className="btn" onClick={() => practiceDomain(q.domain)} disabled={retryingDomain !== null}>
                    {retryingDomain === q.domain ? 'Đang tạo bài…' : `Luyện phần ${exam.domain_names[q.domain] ?? q.domain}`}
                  </button>
                </div>}
              </div>
            </Row>
          )
        })}
      </ol>
      <Row gap>
        <div className="inline">
          <Link className="btn btn--primary" to={`/tracks/${exam.track_id}#thi`}>
            Về track {exam.track_name}
          </Link>
          <Link className="btn" to="/">
            Về Hôm nay
          </Link>
        </div>
      </Row>
    </Page>
  )
}

function EssayHistory({ questionId, currentExamId, lang }: { questionId: string; currentExamId: string; lang?: string }) {
  const { data, error } = useApi<EssayAttempt[]>(`/questions/${encodeURIComponent(questionId)}/attempts`)
  if (error) return <p className="small muted">Chưa tải được lịch sử các lần viết.</p>
  if (!data || data.length < 2) return null
  return <details>
    <summary>So sánh {data.length} lần viết đề này</summary>
    <ol className="stack">
      {data.map((attempt) => <li key={attempt.exam_id}>
        <Link to={`/exam/${attempt.exam_id}`}>{attempt.exam_id === currentExamId ? 'Bản hiện tại' : dayMonthYear(new Date(attempt.submitted_at))}</Link>
        <span className="small muted"> · {attempt.score == null ? 'chưa chấm' : essayScore(attempt.score)}</span>
        {attempt.exam_id !== currentExamId && <details><summary>Xem bản viết này</summary><p className="essay-read" lang={lang}>{attempt.response}</p></details>}
      </li>)}
    </ol>
  </details>
}
