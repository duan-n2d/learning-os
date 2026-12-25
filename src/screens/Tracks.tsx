import { useEffect, useState, type FormEvent } from 'react'
import { Link, useNavigate, useParams, useSearchParams } from 'react-router'
import type { FocusSession, Goal, LearnLesson, Lesson, LessonStatus, Settings, TrackDetail, TrackKind, TrackPath, TrackSummary } from '../../shared/types'
import { evidenceLabel } from '../lib/concept-evidence'
import { Card, Page, PageHeader, Row } from '../components/Page'
import { Failure, InlineError, Loading, Markdown } from '../components/bits'
import { api, errMsg } from '../lib/api'
import { useApi, useTitle } from '../lib/hooks'
import { dayMonth, dayMonthYear, minutesText, parseDay, pct } from '../lib/format'

const KIND: Record<TrackKind, string> = { language: 'Ngoại ngữ', tech: 'Kỹ thuật', cert: 'Chứng chỉ' }
const STATUS: Record<LessonStatus, string> = { todo: 'chưa học', learning: 'đang học', mastered: 'đã nắm' }

// ---------------------------------------------------------------- list

export function TracksScreen() {
  useTitle('Lộ trình')
  const { data, error, loading, reload } = useApi<TrackSummary[]>('/tracks')
  const nav = useNavigate()
  const [form, setForm] = useState({ name: '', kind: 'language' as TrackKind, lang: '' })
  const [adding, setAdding] = useState(false)
  const [busy, setBusy] = useState(false)
  const [err, setErr] = useState<string | null>(null)

  async function create(e: FormEvent) {
    e.preventDefault()
    setBusy(true)
    setErr(null)
    try {
      const r = await api<{ id: string }>('/tracks', { body: { name: form.name, kind: form.kind, lang: form.lang || null } })
      nav(`/tracks/${r.id}`)
    } catch (e2) {
      setErr(errMsg(e2))
      setBusy(false)
    }
  }

  return (
    <Page>
      <PageHeader title="Lộ trình" sub="Mỗi khoá có thẻ ghi nhớ, câu hỏi, lộ trình đọc và bài học từng bước." />
      {loading && !data && <Loading>Đang mở mục lục các track…</Loading>}
      {error && <Failure error={error} retry={reload} />}
      {data && data.length === 0 && (
        <Row gap>
          <p className="measure">
            Chưa có track nào. Tạo track đầu tiên bên dưới, hoặc thêm thư mục <code>content/tracks/&lt;id&gt;</code> rồi chạy{' '}
            <code>npm run seed:local</code>.
          </p>
        </Row>
      )}
      {data &&
        (['language', 'cert', 'tech'] as TrackKind[]).map((k) => {
          const list = data.filter((t) => t.kind === k)
          if (!list.length) return null
          return (
            <section key={k} className="lib-cat">
              <h2 className="lib-cat__title">{KIND[k]}</h2>
              <ul className="track-grid">
                {list.map((t) => {
                  const pathDone = t.lessons_total ? (t.lessons_mastered / t.lessons_total) * 100 : 0
                  return (
                    <li key={t.id} className="track-card">
                      <div className="track-card__head">
                        <h3>
                          <Link to={`/tracks/${t.id}`}>{t.name}</Link>
                        </h3>
                        {t.due > 0 && <span className="pill pill--ok">{t.due} thẻ đến hạn</span>}
                      </div>
                      <p className="muted ui track-card__desc">{t.description}</p>
                      <div className="chips chips--tight">
                        <span className="pill">{t.cards} thẻ</span>
                        <span className="pill">{t.questions} câu hỏi</span>
                        {t.has_plan && (
                          <Link className="btn" to={`/tracks/${t.id}/month`}>
                            Kế hoạch 30 ngày
                          </Link>
                        )}
                        {t.learn_total > 0 && (
                          <span className="pill">
                            {t.learn_done}/{t.learn_total} bài từng bước
                          </span>
                        )}
                        {t.exam && <span className="pill">thi thử {t.exam.questions} câu</span>}
                      </div>
                      {t.lessons_total > 0 && (
                        <>
                          <div className="pbar" aria-hidden="true">
                            <div className="pbar__fill" style={{ width: `${pathDone}%` }} />
                          </div>
                          <p className="small muted">
                            Lộ trình đọc: {t.lessons_mastered}/{t.lessons_total} bài đã nắm
                          </p>
                        </>
                      )}
                      <div className="inline">
                        <Link className="btn btn--primary" to={`/tracks/${t.id}`}>
                          Mở khoá
                        </Link>
                        {t.learn_total > 0 && (
                          <Link className="btn" to={`/learn?track=${t.id}`}>
                            Bài học từng bước
                          </Link>
                        )}
                        {t.due > 0 && (
                          <Link className="btn btn--quiet" to={`/review?track=${t.id}`}>
                            Ôn thẻ
                          </Link>
                        )}
                      </div>
                    </li>
                  )
                })}
              </ul>
            </section>
          )
        })}
      {data && (
        <Row gap>
          {adding ? (
            <form className="stack measure" onSubmit={create}>
              <h2>Thêm track</h2>
              <label className="field">
                <span>Tên</span>
                <input className="input" required value={form.name} onChange={(e) => setForm({ ...form, name: e.target.value })} placeholder="Ví dụ: Tiếng Nhật N5" />
              </label>
              <label className="field">
                <span>Loại</span>
                <select className="select" value={form.kind} onChange={(e) => setForm({ ...form, kind: e.target.value as TrackKind })}>
                  <option value="language">Ngoại ngữ</option>
                  <option value="tech">Kỹ thuật</option>
                  <option value="cert">Chứng chỉ</option>
                </select>
              </label>
              {form.kind === 'language' && (
                <label className="field">
                  <span>Giọng đọc</span>
                  <input className="input input--short" value={form.lang} onChange={(e) => setForm({ ...form, lang: e.target.value })} placeholder="ja-JP" />
                  <small>Mã ngôn ngữ cho nút Đọc to, ví dụ en-US, fr-FR, zh-CN.</small>
                </label>
              )}
              <InlineError error={err} />
              <div className="inline">
                <button className="btn btn--primary" type="submit" disabled={busy}>
                  {busy ? 'Đang tạo track…' : 'Tạo track'}
                </button>
                <button className="btn btn--quiet" type="button" onClick={() => setAdding(false)}>
                  Thôi
                </button>
              </div>
            </form>
          ) : (
            <button className="btn" type="button" onClick={() => setAdding(true)}>
              Thêm track
            </button>
          )}
        </Row>
      )}
    </Page>
  )
}

// ---------------------------------------------------------------- one track

export function TrackScreen() {
  const { id = '' } = useParams()
  const detail = useApi<TrackDetail>(`/tracks/${id}`)
  const path = useApi<TrackPath>(`/tracks/${id}/path`)
  const goals = useApi<Goal[]>('/goals')
  const settings = useApi<Settings>('/settings')
  useTitle(detail.data?.track.name ?? 'Lộ trình')

  if (detail.loading && !detail.data) {
    return (
      <Page>
        <Loading>Đang mở mục lục…</Loading>
      </Page>
    )
  }
  if (detail.error || !detail.data) {
    return (
      <Page>
        <Failure error={detail.error ?? 'Không mở được track này.'} retry={detail.reload} />
      </Page>
    )
  }
  const { track, decks, domains, exams, concepts } = detail.data
  const trackGoals = (goals.data ?? []).filter((g) => g.track_id === track.id)

  return (
    <Page>
      <Row m={<Link to="/tracks">Tất cả track</Link>}>
        <div className="stack measure">
          <h1>{track.name}</h1>
          <p className="muted">{track.description}</p>
          <nav className="inline ui" aria-label="Trong track này">
            {track.kind === 'language' && <Link to={`/tracks/${track.id}/month`}>Kế hoạch 30 ngày</Link>}
            <a href="#muc-luc">Mục lục</a>
            <a href="#thi">Test và thi thử</a>
            <a href="#the">Bộ thẻ</a>
            <a href="#ai">Soạn thêm bằng AI</a>
          </nav>
        </div>
      </Row>

      <section className="track-overview" aria-label="Tóm tắt track">
        <div className="track-overview__lead">
          <span className="chip">{KIND[track.kind]}</span>
          <strong>{path.data?.current_lesson_id ? 'Đang học theo lộ trình' : 'Bắt đầu theo lộ trình'}</strong>
          <span className="muted small">Mỗi bài có guide, bài giảng từng bước và cách kiểm tra.</span>
        </div>
        <div className="track-overview__stats">
          <span><b>{path.data?.chapters.reduce((sum, chapter) => sum + chapter.lessons.length, 0) ?? '—'}</b> bài trong lộ trình</span>
          <span><b>{concepts.length}</b> khái niệm liên kết</span>
          <span><b>{decks.length}</b> bộ thẻ</span>
        </div>
      </section>

      {concepts.length > 0 && (
        <section className="track-concepts" aria-labelledby="h-concepts">
          <Row gap>
            <div>
              <h2 id="h-concepts">Bản đồ khái niệm</h2>
              <p className="muted small">Cùng concept có thể xuất hiện ở nhiều track; đây là góc nhìn đang dùng trong track này.</p>
            </div>
            <Link className="btn btn--quiet" to="/concepts">Mở graph chung</Link>
          </Row>
          <div className="track-concepts__grid">
            {concepts.map((concept) => (
              <Link className="track-concept" to={`/concepts/${concept.id}`} key={concept.id}>
                <span className="small muted">{concept.kind}</span>
                <strong>{concept.title}</strong>
                <span className="small">{concept.summary}</span>
                <span className="small muted">{concept.evidence ? evidenceLabel[concept.evidence.status] : 'Chưa có kết quả đánh giá'}</span>
              </Link>
            ))}
          </div>
        </section>
      )}

      <section id="muc-luc" aria-labelledby="h-toc">
        <Row gap>
          <h2 id="h-toc">Mục lục</h2>
        </Row>
        {path.loading && !path.data && <Loading>Đang lấy các chương…</Loading>}
        {path.error && <Failure error={path.error} retry={path.reload} />}
        {path.data && <Toc path={path.data} sessionMin={settings.data?.session_minutes ?? 25} reload={path.reload} />}
      </section>

      <section id="han" aria-labelledby="h-goal">
        <Row gap m={trackGoals[0] ? <span>còn {trackGoals[0].days_left} ngày</span> : null}>
          <h2 id="h-goal">Hạn thi</h2>
        </Row>
        <Goals trackId={track.id} defaultTitle={track.exam ? `Thi ${track.exam.title}` : `Mục tiêu ${track.name}`} goals={trackGoals} reload={goals.reload} error={goals.error} />
      </section>

      <section id="thi" aria-labelledby="h-exam">
        <Row gap>
          <h2 id="h-exam">Test và thi thử</h2>
        </Row>
        <ExamStart trackId={track.id} exam={track.exam} hasQuestions={domains.some((d) => d.questions > 0)} />
        {domains.length > 0 && (
          <Row m="theo phần">
            <div className="stack">
              <div className="tbl-wrap">
                <table className="tbl">
                  <thead>
                    <tr>
                      <th>Phần</th>
                      <th className="num">Câu hỏi</th>
                      <th className="num">Đã làm</th>
                      <th className="num">Đúng</th>
                    </tr>
                  </thead>
                  <tbody>
                    {domains.map((d) => (
                      <tr key={d.id}>
                        <td>{d.name}</td>
                        <td className="num">{d.questions}</td>
                        <td className="num">{d.attempts}</td>
                        <td className="num">{d.attempts ? `${pct(d.correct, d.attempts)}%` : 'chưa làm'}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
              <Link to={`/tracks/${track.id}/questions`}>Xem ngân hàng câu hỏi</Link>
            </div>
          </Row>
        )}
        {exams.length > 0 && (
          <Row m="đã làm">
            <ul className="stack ui">
              {exams.map((e) => (
                <li key={e.id}>
                  <Link to={`/exam/${e.id}`}>
                    {e.mode === 'long' ? 'Thi thử' : 'Test ngắn'} ngày {dayMonth(new Date(e.started_at))}
                  </Link>
                  <span className="muted">
                    {' '}
                    {e.submitted_at == null
                      ? 'chưa nộp'
                      : `${e.score ?? 0}/${e.max_score ?? e.count}${e.passed === true ? ', đạt' : e.passed === false ? ', chưa đạt' : ''}`}
                  </span>
                </li>
              ))}
            </ul>
          </Row>
        )}
      </section>

      <section id="the" aria-labelledby="h-decks">
        <Row gap>
          <h2 id="h-decks">Bộ thẻ</h2>
        </Row>
        {decks.length === 0 && (
          <Row>
            <p className="measure muted">Track này chưa có bộ thẻ. Tạo một bộ bên dưới rồi thêm thẻ tay hoặc nhờ AI soạn.</p>
          </Row>
        )}
        <ul>
          {decks.map((d) => (
            <Row as="li" key={d.id} m={d.due ? <span>{d.due} đến hạn</span> : null}>
              <div className="stack measure">
                <p>
                  <Link to={`/decks/${d.id}`}>{d.name}</Link> <span className="muted small">{d.cards} thẻ, {d.new_cards} chưa học</span>
                </p>
                {d.description && <p className="muted small">{d.description}</p>}
                {d.due + d.new_cards > 0 && (
                  <p className="small">
                    <Link to={`/review?deck=${encodeURIComponent(d.id)}`}>Chỉ ôn bộ này</Link>
                  </p>
                )}
              </div>
            </Row>
          ))}
        </ul>
        <NewDeck trackId={track.id} onDone={detail.reload} />
      </section>

      <section id="ai" aria-labelledby="h-ai">
        <Row gap>
          <h2 id="h-ai">Soạn thêm bằng AI</h2>
        </Row>
        <AiCompose detail={detail.data} onDone={detail.reload} />
      </section>
    </Page>
  )
}

// ---------------------------------------------------------------- table of contents

function Toc({ path, sessionMin, reload }: { path: TrackPath; sessionMin: number; reload: () => void }) {
  const [query] = useSearchParams()
  const requested = query.get('lesson')
  const [open, setOpen] = useState<string | null>(path.current_lesson_id)
  useEffect(() => { if (requested && path.chapters.some(c => c.lessons.some(l => l.id === requested))) setOpen(requested) }, [requested, path.chapters])
  if (path.chapters.length === 0) {
    return (
      <Row>
        <p className="measure muted">
          Track này chưa có lộ trình chương, bài. Thêm file <code>path.yaml</code> trong thư mục của track rồi chạy lại seed; trong lúc chờ, bạn vẫn ôn thẻ và làm test được.
        </p>
      </Row>
    )
  }
  return (
    <ol className="toc">
      {path.chapters.map((ch) => (
        <li key={ch.id}>
          <Row m={<span>Chương {ch.position}</span>} className="toc-chapter">
            <h3 className="toc-chapter__title">{ch.title}</h3>
          </Row>
          <ol>
            {ch.lessons.map((l) => (
              <LessonLine
                key={l.id}
                lesson={l}
                current={l.id === path.current_lesson_id}
                open={open === l.id}
                onToggle={() => setOpen(open === l.id ? null : l.id)}
                sessionMin={sessionMin}
                reload={reload}
              />
            ))}
          </ol>
        </li>
      ))}
    </ol>
  )
}

function LessonLine({
  lesson: l,
  current,
  open,
  onToggle,
  sessionMin,
  reload,
}: {
  lesson: Lesson
  current: boolean
  open: boolean
  onToggle: () => void
  sessionMin: number
  reload: () => void
}) {
  const nav = useNavigate()
  const [busy, setBusy] = useState<string | null>(null)
  const [err, setErr] = useState<string | null>(null)

  async function start() {
    setBusy('start')
    setErr(null)
    try {
      const s = await api<FocusSession>('/focus', { body: { lesson_id: l.id } })
      nav(`/focus/${s.id}`, { state: { justStarted: true } })
    } catch (e) {
      setErr(errMsg(e))
      setBusy(null)
    }
  }

  async function startCheckpointTest() {
    if (!l.domain) return
    setBusy('checkpoint')
    setErr(null)
    try {
      const r = await api<{ id: string }>('/exams', { body: { track_id: l.track_id, mode: 'long', count: 10, domain: l.domain, time_limit_s: 600, pass_pct: 80 } })
      nav(`/exam/${r.id}`)
    } catch (e) {
      setErr(errMsg(e))
      setBusy(null)
    }
  }
  async function mark(status: LessonStatus) {
    setBusy(status)
    setErr(null)
    try {
      await api(`/lessons/${l.id}/progress`, { method: 'PUT', body: { status } })
      reload()
    } catch (e) {
      setErr(errMsg(e))
    } finally {
      setBusy(null)
    }
  }

  const margin =
    l.status === 'mastered' ? (
      <span className="toc-mark">✓ {l.mastered_at ? dayMonth(new Date(l.mastered_at)) : ''}</span>
    ) : current ? (
      <span className="tim">đang ở đây</span>
    ) : null

  return (
    <Row as="li" m={margin} className={'toc-lesson' + (current ? ' toc-lesson--current' : '') + (open ? ' toc-lesson--open' : '')}>
      <div>
        <button type="button" className="toc-line" aria-expanded={open} onClick={onToggle}>
          <span className="toc-line__title">
            {l.position}. {l.title}
          </span>
          <span className="toc-line__dots" aria-hidden="true" />
          <span className={'toc-line__status' + (l.status === 'mastered' ? ' tim' : '')}>{STATUS[l.status]}</span>
        </button>
        {open && (
          <div className="toc-detail stack measure">
            <p className="small muted">
              Khoảng {minutesText(l.minutes)}
              {l.notes ? `, ${l.notes} ghi chú` : ''}
            </p>
            {l.guide && <Markdown text={l.guide} />}
            {!l.id.endsWith('-checkpoint') && <LessonLearnPreview lesson={l} open={open} />}
            {l.resources.length > 0 && (
              <ul className="stack ui">
                {l.resources.map((r) => (
                  <li key={r.url}>
                    {r.url.startsWith('/') ? (
                      <Link to={r.url}>{r.title}</Link>
                    ) : (
                      <a href={r.url} target="_blank" rel="noreferrer">
                        {r.title}
                      </a>
                    )}
                  </li>
                ))}
              </ul>
            )}
            <InlineError error={err} />
            <div className="inline">
              <button type="button" className={'btn' + (current ? ' btn--primary' : '')} onClick={start} disabled={busy !== null}>
                {busy === 'start' ? 'Đang mở phiên học…' : `Bắt đầu ${sessionMin} phút`}
              </button>
              {l.status !== 'mastered' ? (
                <button type="button" className="btn btn--quiet" onClick={() => mark('mastered')} disabled={busy !== null}>
                  Đánh dấu đã nắm
                </button>
              ) : (
                <button type="button" className="btn btn--quiet" onClick={() => mark('learning')} disabled={busy !== null}>
                  Học lại bài này
                </button>
              )}
              {l.notes > 0 && <Link to={`/notes?lesson=${encodeURIComponent(l.id)}`}>Xem ghi chú của bài</Link>}
              {l.deck_id && <Link to={`/review?deck=${encodeURIComponent(l.deck_id)}`}>Ôn thẻ của bài</Link>}
              {l.id.endsWith('-checkpoint') && l.domain && (
                <button type="button" className="btn btn--quiet" onClick={startCheckpointTest} disabled={busy !== null}>
                  {busy === 'checkpoint' ? 'Đang soạn checkpoint…' : 'Làm checkpoint: 10 câu, 10 phút, đạt 8/10'}
                </button>
              )}
            </div>
          </div>
        )}
      </div>
    </Row>
  )
}

function LessonLearnPreview({ lesson, open }: { lesson: Lesson; open: boolean }) {
  const learn = useApi<LearnLesson>(open && lesson.learn_id ? `/learn/${lesson.learn_id}` : null)
  if (!lesson.learn_id) {
    return <p className="lesson-depth lesson-depth--empty">Bài này chưa có bài giảng từng bước. Guide và tài liệu bên trên là tài liệu tham chiếu.</p>
  }
  if (learn.loading && !learn.data) return <p className="lesson-depth muted">Đang tải bài giảng chi tiết…</p>
  if (learn.error || !learn.data) return <p className="lesson-depth lesson-depth--empty">Chưa tải được bài giảng chi tiết. <Link to={`/learn/${lesson.learn_id}`}>Mở trang bài học</Link></p>
  const item = learn.data
  return (
    <Card className="lesson-depth">
      <div className="lesson-depth__head">
        <div>
          <span className="small muted">BÀI GIẢNG CHI TIẾT</span>
          <h3>{item.title}</h3>
        </div>
        <Link className="btn btn--quiet" to={`/learn/${lesson.learn_id}`}>Mở toàn bài</Link>
      </div>
      <p>{item.summary}</p>
      {item.learn.length > 0 && <ul className="lesson-depth__outcomes">{item.learn.slice(0, 4).map((goal) => <li key={goal}>{goal}</li>)}</ul>}
      <div className="lesson-depth__steps">
        {item.stepList.slice(0, 4).map((step, index) => <span key={step.key ?? `${index}-${step.title}`}><b>{index + 1}</b>{step.title}</span>)}
        {item.stepList.length > 4 && <span className="muted">+ {item.stepList.length - 4} bước trong trang chi tiết</span>}
      </div>
    </Card>
  )
}

// ---------------------------------------------------------------- goals

function Goals({ trackId, defaultTitle, goals, reload, error }: { trackId: string; defaultTitle: string; goals: Goal[]; reload: () => void; error: string | null }) {
  const [title, setTitle] = useState(defaultTitle)
  const [date, setDate] = useState('')
  const [busy, setBusy] = useState(false)
  const [err, setErr] = useState<string | null>(null)

  async function add(e: FormEvent) {
    e.preventDefault()
    setBusy(true)
    setErr(null)
    try {
      await api('/goals', { body: { track_id: trackId, title, target_date: date } })
      setDate('')
      reload()
    } catch (e2) {
      setErr(errMsg(e2))
    } finally {
      setBusy(false)
    }
  }
  async function remove(id: string) {
    try {
      await api(`/goals/${id}`, { method: 'DELETE' })
      reload()
    } catch (e2) {
      setErr(errMsg(e2))
    }
  }

  return (
    <>
      {error && <Failure error={error} retry={reload} />}
      {goals.map((g) => (
        <Row key={g.id} m={<strong>{dayMonthYear(parseDay(g.target_date))}</strong>}>
          <p className="inline">
            <span>{g.title}</span>
            <span className="muted small">{g.days_left >= 0 ? `còn ${g.days_left} ngày` : `đã qua ${-g.days_left} ngày`}</span>
            <button type="button" className="btn btn--danger small" onClick={() => remove(g.id)}>
              Xoá hạn này
            </button>
          </p>
        </Row>
      ))}
      <Row>
        <form className="goal-form" onSubmit={add}>
          {goals.length === 0 && <p className="muted ui goal-form__hint">Chưa có ngày thi. Đặt ngày để app ưu tiên track này khi xếp kế hoạch tối.</p>}
          <label className="field">
            <span>Tên kỳ thi</span>
            <input className="input" value={title} onChange={(e) => setTitle(e.target.value)} required />
          </label>
          <label className="field">
            <span>Ngày thi</span>
            <input className="input" type="date" value={date} onChange={(e) => setDate(e.target.value)} required />
          </label>
          <button className="btn" type="submit" disabled={busy}>
            {busy ? 'Đang lưu…' : 'Lưu ngày thi'}
          </button>
          <InlineError error={err} />
        </form>
      </Row>
    </>
  )
}

// ---------------------------------------------------------------- exam start

function ExamStart({ trackId, exam, hasQuestions }: { trackId: string; exam: TrackDetail['track']['exam']; hasQuestions: boolean }) {
  const nav = useNavigate()
  const [busy, setBusy] = useState<string | null>(null)
  const [err, setErr] = useState<string | null>(null)

  async function start(mode: 'short' | 'long') {
    setBusy(mode)
    setErr(null)
    try {
      const r = await api<{ id: string }>('/exams', { body: { track_id: trackId, mode, count: mode === 'short' ? 10 : undefined } })
      nav(`/exam/${r.id}`)
    } catch (e) {
      setErr(errMsg(e))
      setBusy(null)
    }
  }

  if (!hasQuestions) {
    return (
      <Row>
        <p className="measure muted">Chưa có câu hỏi nào cho track này. Nhờ AI soạn ở phần cuối trang, hoặc thêm file trong thư mục questions.</p>
      </Row>
    )
  }
  return (
    <Row m={exam ? <span>{exam.minutes} phút</span> : null}>
      <div className="stack">
        <div className="inline">
          <button type="button" className="btn" onClick={() => start('short')} disabled={busy !== null}>
            {busy === 'short' ? 'Đang soạn đề…' : 'Làm test 10 câu'}
          </button>
          {exam && (
            <button type="button" className="btn" onClick={() => start('long')} disabled={busy !== null}>
              {busy === 'long' ? 'Đang soạn đề…' : `Thi thử ${exam.questions} câu, ${exam.minutes} phút`}
            </button>
          )}
        </div>
        {exam && (
          <p className="small muted measure">
            Test ngắn chấm ngay từng câu. Thi thử có đồng hồ, chỉ biết điểm khi nộp; đạt từ {exam.pass_pct}%.
          </p>
        )}
        <InlineError error={err} />
      </div>
    </Row>
  )
}

// ---------------------------------------------------------------- new deck

function NewDeck({ trackId, onDone }: { trackId: string; onDone: () => void }) {
  const [open, setOpen] = useState(false)
  const [name, setName] = useState('')
  const [busy, setBusy] = useState(false)
  const [err, setErr] = useState<string | null>(null)
  async function submit(e: FormEvent) {
    e.preventDefault()
    setBusy(true)
    setErr(null)
    try {
      await api('/decks', { body: { track_id: trackId, name } })
      setName('')
      setOpen(false)
      onDone()
    } catch (e2) {
      setErr(errMsg(e2))
    } finally {
      setBusy(false)
    }
  }
  return (
    <Row>
      {open ? (
        <form className="inline" onSubmit={submit}>
          <label className="field">
            <span>Tên bộ thẻ mới</span>
            <input className="input" value={name} onChange={(e) => setName(e.target.value)} required autoFocus />
          </label>
          <button className="btn" type="submit" disabled={busy}>
            {busy ? 'Đang tạo…' : 'Tạo bộ thẻ'}
          </button>
          <button className="btn btn--quiet" type="button" onClick={() => setOpen(false)}>
            Thôi
          </button>
          <InlineError error={err} />
        </form>
      ) : (
        <button className="btn btn--quiet" type="button" onClick={() => setOpen(true)}>
          Tạo bộ thẻ mới
        </button>
      )}
    </Row>
  )
}

// ---------------------------------------------------------------- AI compose

function AiCompose({ detail, onDone }: { detail: TrackDetail; onDone: () => void }) {
  const { track, decks } = detail
  const domains = track.exam?.domains ?? detail.domains.map((d) => ({ id: d.id, name: d.name, weight: 1 }))
  const [cardForm, setCardForm] = useState({ deck: decks[0]?.id ?? '', topic: '', count: 10 })
  const [qForm, setQForm] = useState({ domain: domains[0]?.id ?? '', topic: '', count: 5, difficulty: 2 })
  const [busy, setBusy] = useState<string | null>(null)
  const [msg, setMsg] = useState<{ kind: 'ok' | 'err'; text: string; where: 'cards' | 'questions' } | null>(null)

  async function makeCards(e: FormEvent) {
    e.preventDefault()
    setBusy('cards')
    setMsg(null)
    try {
      const r = await api<{ added: number }>('/ai/cards', { body: { deck_id: cardForm.deck, topic: cardForm.topic, notes: '', count: cardForm.count } })
      const deckName = decks.find((d) => d.id === cardForm.deck)?.name ?? 'bộ thẻ'
      setMsg({ kind: 'ok', text: `Đã thêm ${r.added} thẻ vào ${deckName}.`, where: 'cards' })
      onDone()
    } catch (e2) {
      setMsg({ kind: 'err', text: `Chưa soạn được thẻ: ${errMsg(e2)}`, where: 'cards' })
    } finally {
      setBusy(null)
    }
  }
  async function makeQuestions(e: FormEvent) {
    e.preventDefault()
    setBusy('questions')
    setMsg(null)
    try {
      const r = await api<{ added: number }>('/ai/questions', {
        body: { track_id: track.id, domain: qForm.domain, topic: qForm.topic, count: qForm.count, difficulty: qForm.difficulty },
      })
      setMsg({ kind: 'ok', text: `Đã thêm ${r.added} câu hỏi.`, where: 'questions' })
      onDone()
    } catch (e2) {
      setMsg({ kind: 'err', text: `Chưa soạn được câu hỏi: ${errMsg(e2)}`, where: 'questions' })
    } finally {
      setBusy(null)
    }
  }
  const note = (where: 'cards' | 'questions') =>
    msg && msg.where === where ? <p className={msg.kind === 'err' ? 'red ui' : 'tim ui'} role="status">{msg.text}</p> : null

  const cardSecs = cardForm.count > 8 ? 60 : 40

  return (
    <>
      <Row m={<span>Thẻ ghi nhớ</span>}>
        {decks.length === 0 ? (
          <p className="muted measure">Cần ít nhất một bộ thẻ để AI thêm thẻ vào.</p>
        ) : (
          <form className="ai-form" onSubmit={makeCards}>
            <label className="field ai-form__wide">
              <span>Chủ đề</span>
              <input
                className="input"
                value={cardForm.topic}
                onChange={(e) => setCardForm({ ...cardForm, topic: e.target.value })}
                placeholder={track.kind === 'language' ? 'Ví dụ: từ vựng chủ đề môi trường' : 'Ví dụ: Delta Lake time travel'}
                required
              />
            </label>
            <label className="field">
              <span>Thêm vào bộ</span>
              <select className="select" value={cardForm.deck} onChange={(e) => setCardForm({ ...cardForm, deck: e.target.value })}>
                {decks.map((d) => (
                  <option key={d.id} value={d.id}>
                    {d.name}
                  </option>
                ))}
              </select>
            </label>
            <label className="field ai-form__count">
              <span>Số thẻ</span>
              <input className="input" type="number" min={1} max={30} value={cardForm.count} onChange={(e) => setCardForm({ ...cardForm, count: Number(e.target.value) })} />
            </label>
            <div className="ai-form__wide inline">
              <button className="btn btn--primary" type="submit" disabled={busy !== null}>
                {busy === 'cards' ? 'AI đang soạn thẻ…' : `Soạn ${cardForm.count} thẻ`}
              </button>
              <span className="small muted">{busy === 'cards' ? `Chờ khoảng ${cardSecs} giây, đừng đóng trang.` : 'Thẻ mới vào hàng chờ học, bạn sửa hoặc xoá được trong bộ thẻ.'}</span>
            </div>
            <div className="ai-form__wide">{note('cards')}</div>
          </form>
        )}
      </Row>
      <Row m={<span>Câu hỏi thi</span>} gap>
        {domains.length === 0 ? (
          <p className="muted measure">Track này chưa có phần thi (domain) nào để AI soạn câu hỏi theo.</p>
        ) : (
          <form className="ai-form" onSubmit={makeQuestions}>
            <label className="field ai-form__wide">
              <span>Chủ đề (tuỳ chọn)</span>
              <input className="input" value={qForm.topic} onChange={(e) => setQForm({ ...qForm, topic: e.target.value })} placeholder="Để trống thì AI rải đều trong phần thi" />
            </label>
            <label className="field">
              <span>Phần thi</span>
              <select className="select" value={qForm.domain} onChange={(e) => setQForm({ ...qForm, domain: e.target.value })}>
                {domains.map((d) => (
                  <option key={d.id} value={d.id}>
                    {d.name}
                  </option>
                ))}
              </select>
            </label>
            <div className="ai-form__pair">
              <label className="field ai-form__count">
                <span>Số câu</span>
                <input className="input" type="number" min={1} max={15} value={qForm.count} onChange={(e) => setQForm({ ...qForm, count: Number(e.target.value) })} />
              </label>
              <label className="field">
                <span>Độ khó</span>
                <select className="select" value={qForm.difficulty} onChange={(e) => setQForm({ ...qForm, difficulty: Number(e.target.value) })}>
                  <option value={1}>Dễ</option>
                  <option value={2}>Vừa</option>
                  <option value={3}>Khó</option>
                </select>
              </label>
            </div>
            <div className="ai-form__wide inline">
              <button className="btn btn--primary" type="submit" disabled={busy !== null}>
                {busy === 'questions' ? 'AI đang soạn câu hỏi…' : `Soạn ${qForm.count} câu hỏi`}
              </button>
              <span className="small muted">Câu hỏi mới vào ngân hàng câu hỏi và xuất hiện trong test.</span>
            </div>
            <div className="ai-form__wide">{note('questions')}</div>
          </form>
        )}
      </Row>
    </>
  )
}
