import { useState } from 'react'
import { Link, useNavigate } from 'react-router'
import type { ConceptSummary, FocusSession, PlanStep, Today, TrackSummary, Week } from '../../shared/types'
import { Card, Page, PageHeader } from '../components/Page'
import { Failure, InlineError, Loading } from '../components/bits'
import { api, errMsg } from '../lib/api'
import { lsGet, lsSet, useApi, useTitle } from '../lib/hooks'
import { agoText, clock, dayMonth, dayMonthYear, firstLine, minutesText, parseDay, weekdayName } from '../lib/format'

interface DayPrefs {
  order: string[]
  skipped: string[]
}

const stepKey = (s: PlanStep) =>
  s.kind === 'review' ? 'review' : s.kind === 'lesson' ? `lesson:${s.lesson.id}` : `test:${s.track_id}:${s.domain}`

function stepTitle(s: PlanStep) {
  if (s.kind === 'review') {
    if (s.due && s.new_cards) return `Ôn ${s.due} thẻ đến hạn và ${s.new_cards} thẻ mới`
    if (s.due) return `Ôn ${s.due} thẻ đến hạn`
    return `Học ${s.new_cards} thẻ mới`
  }
  if (s.kind === 'lesson') return `Học tiếp: ${s.lesson.title}`
  return `Test ngắn ${s.track_name}: ${s.domain_name}, ${s.count} câu`
}

export function TodayScreen() {
  useTitle('Hôm nay')
  const { data, error, loading, reload } = useApi<Today>('/today')
  const tracks = useApi<TrackSummary[]>('/tracks')
  const week = useApi<Week>('/week')
  const concepts = useApi<ConceptSummary[]>('/concepts')
  const nav = useNavigate()
  const [busy, setBusy] = useState<string | null>(null)
  const [actionErr, setActionErr] = useState<string | null>(null)
  const prefsKey = data ? `plan:${data.date}` : null
  const [prefs, setPrefsState] = useState<DayPrefs | null>(null)
  const current: DayPrefs = prefs ?? (prefsKey ? lsGet<DayPrefs>(prefsKey, { order: [], skipped: [] }) : { order: [], skipped: [] })

  function setPrefs(p: DayPrefs) {
    setPrefsState(p)
    if (prefsKey) lsSet(prefsKey, p)
  }

  if (loading && !data) {
    return (
      <Page>
        <Loading>Đang xếp kế hoạch tối nay…</Loading>
      </Page>
    )
  }
  if (error || !data) {
    return (
      <Page>
        <Failure error={error ?? 'Chưa lấy được kế hoạch hôm nay.'} retry={reload} />
      </Page>
    )
  }

  const day = parseDay(data.date)
  const keyed = data.plan.map((s) => ({ key: stepKey(s), step: s }))
  const rank = (k: string) => {
    const i = current.order.indexOf(k)
    return i === -1 ? 1000 + keyed.findIndex((x) => x.key === k) : i
  }
  const active = keyed.filter((x) => !current.skipped.includes(x.key)).sort((a, b) => rank(a.key) - rank(b.key))
  const skipped = keyed.filter((x) => current.skipped.includes(x.key))
  const total = active.reduce((n, x) => n + x.step.minutes, 0)

  function later(k: string) {
    const order = active.map((x) => x.key).filter((x) => x !== k)
    setPrefs({ ...current, order: [...order, k] })
  }
  function skip(k: string) {
    setPrefs({ ...current, skipped: [...current.skipped, k] })
  }
  function unskip(k: string) {
    setPrefs({ ...current, skipped: current.skipped.filter((x) => x !== k) })
  }

  async function startLesson(lessonId: string) {
    setBusy('lesson')
    setActionErr(null)
    try {
      const s = await api<FocusSession>('/focus', { body: { lesson_id: lessonId } })
      nav(`/focus/${s.id}`, { state: { justStarted: true } })
    } catch (e) {
      setActionErr(errMsg(e))
      setBusy(null)
    }
  }

  async function startTest(s: Extract<PlanStep, { kind: 'test' }>) {
    setBusy('test')
    setActionErr(null)
    try {
      const r = await api<{ id: string }>('/exams', { body: { track_id: s.track_id, mode: 'short', count: s.count, domain: s.domain } })
      nav(`/exam/${r.id}`)
    } catch (e) {
      setActionErr(errMsg(e))
      setBusy(null)
    }
  }


  const DAYS = ['T2', 'T3', 'T4', 'T5', 'T6', 'T7', 'CN']
  const perDay = DAYS.map((_, i) => (week.data ? week.data.rows.reduce((n, r) => n + (r.minutes[i] ?? 0), 0) : 0))
  const maxDay = Math.max(1, ...perDay)
  const dueTotal = (tracks.data ?? []).reduce((n, t) => n + t.due, 0)
  const gaps = (concepts.data ?? []).filter((c) => c.evidence?.status === 'needs_review').sort((a, b) => (b.evidence?.updated_at ?? 0) - (a.evidence?.updated_at ?? 0)).slice(0, 3)

  const progressOf = (t: TrackSummary) => {
    if (t.lessons_total > 0) {
      return { done: t.lessons_mastered, total: t.lessons_total, unit: 'bài', started: t.lessons_mastered + t.lessons_learning > 0 }
    }
    const studied = Math.max(0, t.cards - t.new_available)
    return { done: studied, total: t.cards, unit: 'thẻ', started: studied > 0 }
  }
  const trackRows = [...(tracks.data ?? [])]
    .map((t) => ({ t, p: progressOf(t) }))
    .sort((a, b) => Number(b.p.started) - Number(a.p.started) || b.t.due - a.t.due)

  const rail = (
    <>
      <Card>
        <h2 className="section-title">Mục tiêu hôm nay</h2>
        <p><strong>{minutesText(data.today_minutes)}</strong> / {minutesText(data.session_minutes)} học tập trung</p>
        <div className="pbar" role="progressbar" aria-label="Tiến độ thời gian học tập trung hôm nay" aria-valuenow={Math.min(data.today_minutes, data.session_minutes)} aria-valuemin={0} aria-valuemax={data.session_minutes}>
          <div className="pbar__fill" style={{ width: `${Math.min(100, Math.round(100 * data.today_minutes / Math.max(1, data.session_minutes)))}%` }} />
        </div>
        <p className="small muted">Chỉ tính phút của phiên học đã kết thúc. Đổi thời lượng mục tiêu trong Cài đặt.</p>
      </Card>
      <Card>
        <div className="stat">
          <span className="stat__n">{tracks.data ? dueTotal : '…'}</span>
          <span className="stat__label">thẻ đến hạn ôn hôm nay</span>
        </div>
        {dueTotal > 0 && (
          <p style={{ marginTop: 'var(--s3)' }}>
            <Link className="btn btn--wide" to="/review">
              Ôn ngay
            </Link>
          </p>
        )}
        <p style={{ marginTop: 'var(--s3)' }}>
          <Link className="btn btn--quiet btn--wide" to="/words">
            Học 5 từ mới
          </Link>
        </p>
      </Card>

      <Card>
        <div className="section-title" style={{ margin: 0 }}>
          <span>Tuần này</span>
          <span className="small muted">{data.week.minutes ? minutesText(data.week.minutes) : 'chưa học'}</span>
        </div>
        <div className="week-bars" role="img" aria-label={`Số phút học mỗi ngày: ${DAYS.map((d, i) => `${d} ${perDay[i]} phút`).join(', ')}`}>
          {DAYS.map((d, i) => (
            <div key={d} className={'week-bars__col' + (i === data.weekday - 1 ? ' week-bars__col--today' : '')}>
              <div className="week-bars__bar" style={{ height: `${Math.round((perDay[i] / maxDay) * 100)}%` }} />
              <span>{d}</span>
            </div>
          ))}
        </div>
        <p className="small muted" style={{ marginTop: 'var(--s3)' }}>
          {data.week.days > 0 ? `${data.week.days} buổi học trong tuần.` : 'Tuần này chưa có buổi học nào.'}{' '}
          <Link to="/week">{data.weekday === 7 ? 'Nhìn lại tuần này' : 'Mở trang Nhìn lại'}</Link>
        </p>
      </Card>

      {gaps.length > 0 && <Card>
        <h2 className="section-title">Khái niệm cần ôn</h2>
        <p className="small muted">Dựa trên câu trả lời hoặc lượt ôn gần nhất; chỉ hiện mục có liên kết khái niệm rõ ràng.</p>
        <ul>{gaps.map((concept) => <li key={concept.id}><Link to={`/concepts/${concept.id}`}>{concept.title}</Link></li>)}</ul>
      </Card>}

      {data.goal ? (
        <Card>
          <div className="stat">
            <span className="stat__n">{data.goal.days_left >= 0 ? data.goal.days_left : 0}</span>
            <span className="stat__label">
              ngày nữa đến {data.goal.title} ({dayMonthYear(parseDay(data.goal.target_date))})
            </span>
          </div>
        </Card>
      ) : (
        <Card>
          <p className="small muted">
            Chưa đặt hạn thi nào. <Link to="/tracks">Đặt ngày thi trong Lộ trình</Link> để app ưu tiên đúng môn.
          </p>
        </Card>
      )}

      {data.open_note && (
        <Card>
          <div className="section-title" style={{ margin: 0 }}>
            <span>Ghi chú còn dở</span>
            <span className="small muted">{agoText(data.open_note.updated_at)}</span>
          </div>
          <div className="mini-list">
            <Link to={`/notes/${data.open_note.id}`}>
              {data.open_note.title || 'Không có tiêu đề'}
              <small>{firstLine(data.open_note.body) || 'Chưa có nội dung.'}</small>
            </Link>
          </div>
        </Card>
      )}
    </>
  )

  return (
    <Page rail={rail}>
      <PageHeader
        sub={`${weekdayName(day)}, ${dayMonth(day)}`}
        title={active.length ? `Tối nay, khoảng ${minutesText(total)}` : 'Tối nay không còn việc nào trong kế hoạch'}
      />

      {data.active_session && (
        <Card className="card--notice">
          <p>
            Bạn đang có một phiên học dở{data.active_session.lesson_title ? `: ${data.active_session.lesson_title}` : ''}. Hết giờ lúc {clock(data.active_session.ends_at)}.
          </p>
          <p style={{ marginTop: 'var(--s3)' }}>
            <Link className="btn btn--primary" to={`/focus/${data.active_session.id}`}>
              Quay lại phiên học
            </Link>
          </p>
        </Card>
      )}

      {gaps[0] && <Card className="card--notice">
        <h2 className="section-title">Ưu tiên học lại: {gaps[0].title}</h2>
        <p className="small muted">Lần trả lời hoặc ôn gần nhất cho khái niệm này còn sai/khó. Xem bài liên quan, rồi làm bài luyện riêng để đo lại.</p>
        <Link className="btn btn--primary" to={`/concepts/${gaps[0].id}`}>Mở lộ trình học lại</Link>
      </Card>}

      {data.today_minutes > 0 && <Card>
        <h2 className="section-title">Sau phiên học hôm nay</h2>
        <p>Bạn đã hoàn thành {minutesText(data.today_minutes)} học tập trung. Xem kết quả theo kỹ năng, lỗi cần sửa và chọn bước tiếp theo dựa trên bằng chứng đã ghi.</p>
        <Link to="/week">Xem bằng chứng học tập</Link>
      </Card>}

      {!data.has_content && (
        <Card>
          <div className="stack measure">
            <p>Chưa có thẻ, câu hỏi hay bài học nào.</p>
            <p className="muted">
              Thêm lộ trình đầu tiên ở trang Lộ trình, hoặc nạp nội dung có sẵn bằng lệnh <code>npm run seed:local</code>.
            </p>
            <Link className="btn btn--primary" to="/tracks">
              Mở trang Lộ trình
            </Link>
          </div>
        </Card>
      )}

      {actionErr && <InlineError error={actionErr} />}

      {active.length > 0 && (
        <>
          <h2 className="section-title">Phiên tối nay</h2>
          <ol className="plan" aria-label="Kế hoạch tối nay">
            {active.map(({ key, step }, i) => {
              const primary = i === 0 && !data.active_session
              return (
                <li key={key} className={'plan-card' + (primary ? ' plan-card--first' : '')}>
                  <span className="plan-card__kind">{step.kind === 'review' ? 'Ôn thẻ' : step.kind === 'lesson' ? 'Bài học' : 'Test ngắn'}</span>
                  <h2>{stepTitle(step)}</h2>
                  {primary && <p className="plan-card__sub">Ưu tiên đầu tiên vì {step.kind === 'review' ? 'thẻ đã đến hạn và cần được nhớ lại trước khi học mới' : step.kind === 'lesson' ? 'đây là bài tiếp theo trong lộ trình đang học' : step.last ? 'kết quả lần trước cho thấy phần này cần đo lại' : 'chưa có kết quả để xác định mức hiểu hiện tại'}.</p>}
                  {step.kind === 'review' && step.by_track.length > 0 && (
                    <p className="plan-card__sub">{step.by_track.map((t) => `${t.count} ${t.name}`).join(', ')}</p>
                  )}
                  {step.kind === 'lesson' && (
                    <p className="plan-card__sub">
                      {step.track_name}, chương {step.chapter_position}: {step.chapter_title}
                    </p>
                  )}
                  {step.kind === 'test' && (
                    <p className="plan-card__sub">{step.last ? `Lần trước đúng ${step.last.correct}/${step.last.total}` : 'Chưa làm phần này lần nào'}</p>
                  )}
                  <div className="plan-card__foot">
                    <span className="plan-card__min">{minutesText(step.minutes)}</span>
                    {step.kind === 'review' && (
                      <Link className={'btn' + (primary ? ' btn--primary' : '')} to="/review">
                        {step.due ? `Ôn ${step.due + step.new_cards} thẻ` : `Học ${step.new_cards} thẻ mới`}
                      </Link>
                    )}
                    {step.kind === 'lesson' && (
                      <button type="button" className={'btn' + (primary ? ' btn--primary' : '')} onClick={() => startLesson(step.lesson.id)} disabled={busy !== null}>
                        {busy === 'lesson' ? 'Đang mở phiên học…' : `Bắt đầu ${data.session_minutes} phút`}
                      </button>
                    )}
                    {step.kind === 'test' && (
                      <button type="button" className={'btn' + (primary ? ' btn--primary' : '')} onClick={() => startTest(step)} disabled={busy !== null}>
                        {busy === 'test' ? 'Đang soạn đề…' : `Làm test ${step.count} câu`}
                      </button>
                    )}
                    <div className="plan-card__tools">
                      {step.kind === 'review' && step.by_track.length > 1 && (
                        <Link className="btn btn--quiet" to={`/review?track=${encodeURIComponent(step.by_track[0].track_id)}`}>
                          Chỉ ôn {step.by_track[0].name}
                        </Link>
                      )}
                      {active.length > 1 && i < active.length - 1 && (
                        <button type="button" className="btn btn--quiet" onClick={() => later(key)}>
                          Để sau cùng
                        </button>
                      )}
                      <button type="button" className="btn btn--quiet" onClick={() => skip(key)}>
                        Bỏ qua tối nay
                      </button>
                    </div>
                  </div>
                </li>
              )
            })}
          </ol>
        </>
      )}

      {skipped.length > 0 && (
        <>
          <h2 className="section-title">Đã bỏ qua tối nay</h2>
          <ul className="stack ui">
            {skipped.map(({ key, step }) => (
              <li key={key} className="inline">
                <span className="muted">{stepTitle(step)}</span>
                <button type="button" className="btn btn--quiet" onClick={() => unskip(key)}>
                  Đưa lại vào kế hoạch
                </button>
              </li>
            ))}
          </ul>
        </>
      )}

      <div className="section-title">
        <h2>Lộ trình</h2>
        <Link className="small" to="/tracks">
          Xem tất cả
        </Link>
      </div>
      {tracks.error && <p className="red ui">{tracks.error}</p>}
      {!tracks.data && !tracks.error && <p className="muted ui">Đang lấy các lộ trình…</p>}
      {tracks.data && (
        <ul className="track-list">
          {trackRows.map(({ t, p }) => {
            const share = p.total ? Math.round((p.done / p.total) * 100) : 0
            const state = p.total > 0 && p.done >= p.total ? { label: 'Đã xong', cls: ' chip--ok' } : p.started ? { label: 'Đang học', cls: ' chip--ok' } : { label: 'Mới', cls: '' }
            return (
              <li key={t.id} className="track-row">
                <div>
                  <Link className="track-row__name" to={`/tracks/${t.id}`}>
                    {t.name}
                  </Link>
                  <div className="track-row__meta">
                    {p.done}/{p.total} {p.unit}
                    {t.due ? `, ${t.due} thẻ đến hạn` : ''}
                  </div>
                </div>
                <div className="bar" role="progressbar" aria-label={`Tiến độ ${t.name}`} aria-valuemin={0} aria-valuemax={100} aria-valuenow={share}>
                  <span style={{ width: `${share}%` }} />
                </div>
                <span className={'chip' + state.cls}>{state.label}</span>
              </li>
            )
          })}
        </ul>
      )}
    </Page>
  )
}
