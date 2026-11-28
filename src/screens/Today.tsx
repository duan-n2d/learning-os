import { useState } from 'react'
import { Link, useNavigate } from 'react-router'
import type { FocusSession, PlanStep, Today } from '../../shared/types'
import { Page, Row } from '../components/Page'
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

  const weekLine =
    data.week.days > 0
      ? `Tuần này bạn học ${data.week.days} buổi, tổng ${minutesText(data.week.minutes)}.`
      : 'Tuần này chưa có buổi học nào.'

  return (
    <Page>
      <Row m={<span className="today-date">{weekdayName(day)} {dayMonth(day)}</span>} className="today-head">
        <h1 className="lead today-lead">{active.length ? `Tối nay, khoảng ${minutesText(total)}` : 'Tối nay không còn việc nào trong kế hoạch'}</h1>
      </Row>

      {data.active_session && (
        <Row m={`hết giờ ${clock(data.active_session.ends_at)}`} gap>
          <div className="stack">
            <p>
              Bạn đang có một phiên học dở{data.active_session.lesson_title ? `: ${data.active_session.lesson_title}` : ''}.
            </p>
            <Link className="btn btn--primary" to={`/focus/${data.active_session.id}`}>
              Quay lại phiên học
            </Link>
          </div>
        </Row>
      )}

      {!data.has_content && (
        <Row gap>
          <div className="stack measure">
            <p>Vở còn trống: chưa có thẻ, câu hỏi hay bài học nào.</p>
            <p className="muted">
              Thêm lộ trình đầu tiên ở trang Lộ trình, hoặc nạp nội dung có sẵn bằng lệnh <code>npm run seed:local</code>.
            </p>
            <Link className="btn btn--primary" to="/tracks">
              Mở trang Lộ trình
            </Link>
          </div>
        </Row>
      )}

      {actionErr && (
        <Row m="Lỗi" mClass="m--red">
          <InlineError error={actionErr} />
        </Row>
      )}

      <ol className="plan" aria-label="Kế hoạch tối nay">
        {active.map(({ key, step }, i) => {
          const primary = i === 0 && !data.active_session
          return (
            <Row as="li" key={key} m={minutesText(step.minutes)} className="plan-step" gap={i === 0}>
              <div className="plan-step__grid">
                <span className="plan-step__n" aria-hidden="true">
                  {i + 1}
                </span>
                <div className="stack">
                  <h2>{stepTitle(step)}</h2>
                  {step.kind === 'review' && step.by_track.length > 0 && (
                    <p className="muted ui">{step.by_track.map((t) => `${t.count} ${t.name}`).join(', ')}</p>
                  )}
                  {step.kind === 'lesson' && (
                    <p className="muted ui">
                      {step.track_name}, chương {step.chapter_position}: {step.chapter_title}
                    </p>
                  )}
                  {step.kind === 'test' && (
                    <p className="muted ui">{step.last ? `Lần trước đúng ${step.last.correct}/${step.last.total}` : 'Chưa làm phần này lần nào'}</p>
                  )}
                  <div className="inline">
                    {step.kind === 'review' && (
                      <Link className={'btn btn--wide-mobile' + (primary ? ' btn--primary' : '')} to="/review">
                        {step.due ? `Ôn ${step.due + step.new_cards} thẻ` : `Học ${step.new_cards} thẻ mới`}
                      </Link>
                    )}
                    {step.kind === 'lesson' && (
                      <button
                        type="button"
                        className={'btn btn--wide-mobile' + (primary ? ' btn--primary' : '')}
                        onClick={() => startLesson(step.lesson.id)}
                        disabled={busy !== null}
                      >
                        {busy === 'lesson' ? 'Đang mở phiên học…' : `Bắt đầu ${data.session_minutes} phút`}
                      </button>
                    )}
                    {step.kind === 'test' && (
                      <button
                        type="button"
                        className={'btn btn--wide-mobile' + (primary ? ' btn--primary' : '')}
                        onClick={() => startTest(step)}
                        disabled={busy !== null}
                      >
                        {busy === 'test' ? 'Đang soạn đề…' : `Làm test ${step.count} câu`}
                      </button>
                    )}
                  </div>
                  {step.kind === 'review' && step.by_track.length > 1 && (
                    <ul className="inline ui">
                      {step.by_track.map((t) => (
                        <li key={t.track_id}>
                          <Link to={`/review?track=${encodeURIComponent(t.track_id)}`}>
                            Chỉ ôn {t.name} ({t.count})
                          </Link>
                        </li>
                      ))}
                    </ul>
                  )}
                  <div className="inline plan-step__tools">
                    {active.length > 1 && i < active.length - 1 && (
                      <button type="button" className="btn btn--quiet small" onClick={() => later(key)}>
                        Để sau cùng
                      </button>
                    )}
                    <button type="button" className="btn btn--quiet small" onClick={() => skip(key)}>
                      Bỏ qua tối nay
                    </button>
                  </div>
                </div>
              </div>
            </Row>
          )
        })}
      </ol>

      {skipped.length > 0 && (
        <Row m="Đã bỏ qua" gap>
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
        </Row>
      )}

      {data.open_note && (
        <Row m={`sửa ${agoText(data.open_note.updated_at)}`} gap>
          <div className="stack measure">
            <h2>Ghi chú còn dở</h2>
            <p>
              {data.open_note.title ? <strong>{data.open_note.title}. </strong> : null}
              {firstLine(data.open_note.body) || 'Chưa có nội dung.'}
            </p>
            <Link to={`/notes/${data.open_note.id}`}>Viết tiếp ghi chú này</Link>
          </div>
        </Row>
      )}

      <Row
        gap
        m={
          data.goal ? (
            <span className="today-goal">
              Hạn: {data.goal.title}
              <br />
              <strong>{dayMonthYear(parseDay(data.goal.target_date))}</strong>, còn {data.goal.days_left} ngày
            </span>
          ) : null
        }
      >
        <div className="stack measure">
          <p>{weekLine}</p>
          <p className="muted ui">
            {data.weekday === 7 ? (
              <Link to="/week">Nhìn lại tuần này</Link>
            ) : (
              <>
                Nhìn lại tuần vào Chủ nhật, hoặc <Link to="/week">mở trang Nhìn lại</Link> bất cứ lúc nào.
              </>
            )}
          </p>
          {!data.goal && (
            <p className="muted ui">
              Chưa đặt hạn thi nào. <Link to="/tracks">Đặt ngày thi trong Lộ trình</Link> để app ưu tiên đúng môn.
            </p>
          )}
        </div>
      </Row>
    </Page>
  )
}
