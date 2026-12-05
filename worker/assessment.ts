import { Hono } from 'hono'
import catalog from '../content/assessments/scopes.json' with { type: 'json' }
import type { AssessmentScope, AssessmentAvailability, AssessmentSnapshot, ScopedQuestion } from '../shared/assessment'
import { type Env, HttpError, shuffle } from './util'

export const assessmentScopes = catalog.scopes as unknown as AssessmentScope[]
for (const scope of assessmentScopes) {
  if (!['chapter','stage'].includes(scope.kind) || !scope.required_lessons.length || scope.minutes < 1 || scope.pass_pct < 1 || scope.pass_pct > 100 ||
    Object.values(scope.targets).some(n => !Number.isInteger(n) || n < 1) || new Set(scope.questions.map(q => q.id)).size !== scope.questions.length ||
    scope.questions.some(q => !/^s_[a-f0-9]{16}$/.test(q.id) || ![1,2,3].includes(q.difficulty))) throw Error(`Invalid assessment manifest: ${scope.id}`)
}
export const assessmentApi = new Hono<{ Bindings: Env }>()
interface Context { questions: ScopedQuestion[]; lessons: Map<string, string | null> }
async function context(env: Env, track: string): Promise<Context> {
  const [questions, lessons] = await Promise.all([
    env.DB.prepare('SELECT id,domain,type,difficulty FROM questions WHERE track_id=?1 AND active=1').bind(track).all<ScopedQuestion>(),
    env.DB.prepare('SELECT l.id,p.status FROM lessons l LEFT JOIN lesson_progress p ON p.lesson_id=l.id WHERE l.track_id=?1').bind(track).all<{ id: string; status: string | null }>(),
  ])
  return { questions: questions.results, lessons: new Map(lessons.results.map(l => [l.id, l.status])) }
}
function availableQuestions(scope: AssessmentScope, ctx: Context) {
  const expected = new Map(scope.questions.map(q => [q.id, q]))
  return ctx.questions.filter(q => {
    const wanted = expected.get(q.id)
    return wanted && wanted.type === q.type && wanted.domain === q.domain && wanted.difficulty === q.difficulty
  })
}
export function assessAvailability(scope: AssessmentScope, ctx: Context): AssessmentAvailability {
  const pool = availableQuestions(scope, ctx)
  const shortfalls = Object.entries(scope.targets).map(([domain,need]) => ({ domain, need, available: pool.filter(q => q.domain === domain).length })).filter(d => d.available < d.need)
  const unpublished = scope.required_lessons.filter(id => !ctx.lessons.has(id))
  const unfinished = scope.required_lessons.filter(id => ctx.lessons.has(id) && ctx.lessons.get(id) !== 'mastered')
  const { questions: _questions, ...publicScope } = scope
  return { ...publicScope, pool_size: scope.questions.length, available: pool.length, required_count: Object.values(scope.targets).reduce((a,b) => a+b,0),
    shortfalls, unpublished_lessons: unpublished, unfinished_lessons: unfinished, ready: !shortfalls.length && !unpublished.length && !unfinished.length }
}
export async function listAssessmentScopes(env: Env, track: string) {
  const scopes = assessmentScopes.filter(s => s.track_id === track)
  if (!scopes.length) return []
  const ctx = await context(env, track)
  return scopes.map(s => assessAvailability(s, ctx))
}
export async function chooseScopedQuestions(env: Env, track: string, scopeId: string, override?: AssessmentScope): Promise<AssessmentSnapshot> {
  // override is for isolated tests/internal composition, never accepted from HTTP.
  const scope = override ?? assessmentScopes.find(s => s.id === scopeId && s.track_id === track)
  if (!scope || scope.track_id !== track) throw new HttpError(404, 'Không có mốc học này trong lộ trình.')
  const ctx = await context(env, track), availability = assessAvailability(scope, ctx)
  if (availability.unpublished_lessons.length) throw new HttpError(409, `Mốc chưa phát hành đủ bài tiên quyết (${availability.unpublished_lessons.length} bài). Không lấy đề ngoài phạm vi thay thế.`)
  if (availability.unfinished_lessons.length) throw new HttpError(409, `Cần hoàn thành ${availability.unfinished_lessons.length} bài tiên quyết trước mốc này. Xem danh sách bài cần ôn.`)
  if (availability.shortfalls.length) throw new HttpError(422, 'Chưa đủ câu đúng phạm vi: ' + availability.shortfalls.map(d => `${d.domain} có ${d.available}/${d.need}`).join('; ') + '. Không lấy câu bậc sau hoặc câu đang chờ duyệt để bù.')
  const pool = availableQuestions(scope, ctx), picked: string[] = []
  for (const [domain, count] of Object.entries(scope.targets)) picked.push(...shuffle(pool.filter(q => q.domain === domain)).slice(0,count).map(q => q.id))
  const { questions: _questions, ...snapshot } = scope
  return { ...snapshot, version: 1, question_ids: shuffle(picked), selected_questions: pool.filter(q => picked.includes(q.id)), created_at: Date.now() }
}
assessmentApi.get('/assessment-scopes', async c => c.json(await listAssessmentScopes(c.env, c.req.query('track_id') ?? '')))
