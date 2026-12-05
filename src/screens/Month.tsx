import { useState } from 'react'
import { Link, useParams, useSearchParams } from 'react-router'
import type { MonthReport } from '../../shared/types'
import { Card, Page, PageHeader } from '../components/Page'
import { Failure, Loading } from '../components/bits'
import { api, errMsg } from '../lib/api'
import { useApi, useTitle } from '../lib/hooks'
import { dayMonthYear } from '../lib/format'

const VERDICT: Record<MonthReport['verdict'], [string, string]> = {
  not_started: ['Chưa bắt đầu', 'Bấm “Bắt đầu ngày 1” để đồng hồ 30 ngày chạy. Mọi số đo tính từ ngày đó.'],
  on_track: ['Đúng tiến độ', 'Bạn đang đi đúng nhịp so với số ngày đã trôi qua. Giữ đều mỗi ngày.'],
  behind: ['Đang chậm', 'Xem bài còn thiếu và lỗi cần ôn, chọn nhiệm vụ vừa sức. Không cần tăng số thẻ hay làm đề vượt bậc để bù tiến độ.'],
  done: ['Đạt mục tiêu', 'Bạn đã chạm ≥ 90% các chỉ tiêu. Làm bài thi thử để xác nhận, rồi nâng mục tiêu tháng sau.'],
}

function loadTicks(id: string): number[] {
  try {
    return JSON.parse(localStorage.getItem(`month-outcomes:${id}`) ?? '[]')
  } catch {
    return []
  }
}

export function MonthScreen() {
  const { id = '' } = useParams()
  const [search, setSearch] = useSearchParams()
  const stage = search.get('stage') ?? ''
  const { data, error, loading, reload, setData } = useApi<MonthReport>(`/tracks/${id}/month${stage ? `?stage=${encodeURIComponent(stage)}` : ''}`)
  useTitle('Kế hoạch 30 ngày')
  const [busy, setBusy] = useState(false)
  const [err, setErr] = useState<string | null>(null)
  const [ticks, setTicks] = useState<number[]>(() => loadTicks(id))

  if (loading && !data) {
    return (
      <Page>
        <Loading>Đang tính tiến độ…</Loading>
      </Page>
    )
  }
  if (error || !data) {
    return (
      <Page>
        <Failure error={error ?? 'Không mở được kế hoạch.'} retry={reload} />
      </Page>
    )
  }
  const r = data
  const plan = r.plan
  if (!plan) {
    return (
      <Page>
        <PageHeader title={r.track_name} sub={<Link to={`/tracks/${id}`}>← Khoá học</Link>} />
        <p className="muted measure">Khoá này chưa có kế hoạch 30 ngày.</p>
      </Page>
    )
  }

  async function start() {
    if (r.start && !window.confirm('Đặt lại ngày 1 là hôm nay? Các số đo sẽ tính lại từ hôm nay.')) return
    setBusy(true)
    setErr(null)
    try {
      setData(await api<MonthReport>(`/tracks/${id}/month/start${stage ? `?stage=${encodeURIComponent(stage)}` : ''}`, { method: 'POST' }))
    } catch (e) {
      setErr(errMsg(e))
    } finally {
      setBusy(false)
    }
  }
  function tick(i: number) {
    const next = ticks.includes(i) ? ticks.filter((x) => x !== i) : [...ticks, i]
    setTicks(next)
    try {
      localStorage.setItem(`month-outcomes:${id}`, JSON.stringify(next))
    } catch {
      /* ignore */
    }
  }

  const [vTitle, vText] = VERDICT[r.verdict]
  const week = Math.min(4, Math.max(1, Math.ceil(r.day / 7.5)))
  const activeSet = new Set(r.active)
  const doneSlugs = new Set(r.lessons_done)
  const lessonTitle = new Map(r.lessons.map((l) => [l.slug, l.title]))
  const deckInfo = new Map(r.decks.map((d) => [d.id, d]))

  return (
    <Page>
      <PageHeader
        sub={<Link to={`/tracks/${id}`}>← {r.track_name}</Link>}
        title={plan.title}
        actions={
          <button type="button" className={'btn' + (r.start ? '' : ' btn--primary')} onClick={start} disabled={busy}>
            {r.start ? 'Đặt lại ngày 1' : 'Bắt đầu ngày 1'}
          </button>
        }
      />
      {err && (
        <p className="error" role="alert">
          {err}
        </p>
      )}

      <Card as="section" className="month__hero">
        <div className="month__day">
          <span className="month__big">{r.start ? `Ngày ${Math.min(r.day, 30)}/30` : 'Ngày 0/30'}</span>
          <span className="small muted">{r.start ? `Từ ${dayMonthYear(new Date(r.start))} · còn ${r.days_left} ngày` : `${plan.daily_minutes} phút mỗi ngày`}</span>
        </div>
        <div className="month__verdict">
          <span className={'pill month__v month__v--' + r.verdict}>{vTitle}</span>
          <p className="small">{vText}</p>
          <div className="pbar" aria-label={`Tổng tiến độ ${Math.round(r.overall * 100)}%`}>
            <div className="pbar__fill" style={{ width: `${Math.round(r.overall * 100)}%` }} />
          </div>
          <p className="small muted">
            Tổng hợp {Math.round(r.overall * 100)}% mục tiêu · hôm nay đã ôn {r.words_today} thẻ
          </p>
        </div>
      </Card>

      <h2>Số đo sau 30 ngày</h2>
      {!!r.available_stages?.length && <label className="field">Bậc theo dõi điểm kiểm tra<select className="input" value={r.assessment_stage ?? ''} onChange={e => setSearch({ stage: e.target.value })}>{r.available_stages.map(s => <option key={s} value={s}>{s}</option>)}</select></label>}
      {r.assessment_stage && <p className="small muted">Điểm quiz/mock chỉ lấy đề có phạm vi {r.assessment_stage} trong tháng hiện tại. Đề ôn rộng cũ không chứng minh đã qua bậc; số thẻ/bài học vẫn là hoạt động toàn track kể từ ngày bắt đầu.</p>}
      <div className="month__metrics">
        {r.metrics.map((m) => (
          <Card key={m.key} className="month__metric">
            <span className="small muted">{m.label}</span>
            <strong className="month__num">
              {m.actual == null ? 'Chưa đo' : m.actual}
              <span className="small muted">
                {' '}
                / {m.target}
                {m.unit === '%' ? '%' : ` ${m.unit}`}
              </span>
            </strong>
            <div className="pbar">
              <div className="pbar__fill" style={{ width: `${Math.round(m.ratio * 100)}%` }} />
            </div>
          </Card>
        ))}
      </div>

      <h2>Chuỗi ngày học</h2>
      <ol className="month__strip" aria-label="30 ngày">
        {Array.from({ length: 30 }, (_, i) => (
          <li
            key={i}
            className={'month__cell' + (activeSet.has(i) ? ' month__cell--on' : '') + (r.start && i === r.day - 1 ? ' month__cell--today' : '')}
            title={`Ngày ${i + 1}${activeSet.has(i) ? ' · có học' : ''}`}
          >
            {i + 1}
          </li>
        ))}
      </ol>

      <h2>Đo trước và sau</h2>
      <Card className="month__mock">
        {r.mock.count === 0 ? (
          <p className="muted">Chưa có bài thi thử đúng phạm vi trong giai đoạn này. Học các bài tiên quyết rồi chọn mốc phù hợp; không cần làm đề bậc sau để lấy điểm gốc.</p>
        ) : (
          <p>
            Điểm gốc <strong>{r.mock.first}%</strong> → mới nhất <strong>{r.mock.latest}%</strong>
            {r.mock.first != null && r.mock.latest != null && r.mock.count > 1 && (
              <>
                {' '}
                ({r.mock.latest - r.mock.first >= 0 ? '+' : ''}
                {r.mock.latest - r.mock.first} điểm sau {r.mock.count} bài)
              </>
            )}
          </p>
        )}
        <Link className="btn" to="/tests">
          Làm bài thi thử
        </Link>
      </Card>

      <h2>Cuối tháng bạn làm được</h2>
      <ul className="checklist measure">
        {plan.outcomes.map((o, i) => (
          <li key={i}>
            <label>
              <input type="checkbox" checked={ticks.includes(i)} onChange={() => tick(i)} />
              <span>{o}</span>
            </label>
          </li>
        ))}
      </ul>
      <p className="small muted">Tự tick khi bạn làm được thật, không nhìn tài liệu.</p>

      <h2>Lịch 4 tuần</h2>
      <div className="month__weeks">
        {plan.weeks.map((w, i) => (
          <Card as="section" key={i} className={'month__week' + (r.start && i + 1 === week ? ' month__week--now' : '')}>
            <h3>{w.title}</h3>
            <p>{w.goal}</p>
            {w.lessons.length > 0 && (
              <ul className="month__list">
                {w.lessons.map((s) => (
                  <li key={s}>
                    <span className={'tree__mark' + (doneSlugs.has(s) ? ' tree__mark--done' : '')}>{doneSlugs.has(s) ? '✓' : ''}</span>
                    <Link to={`/learn/${id}/${s}`}>{lessonTitle.get(s) ?? s}</Link>
                  </li>
                ))}
              </ul>
            )}
            {w.decks.length > 0 && (
              <ul className="month__list">
                {w.decks.map((d) => {
                  const k = deckInfo.get(d)
                  return (
                    <li key={d}>
                      <span className="small muted">thẻ</span>
                      <Link to={`/decks/${d}`}>{k?.name ?? d}</Link>
                      {k && (
                        <span className="small muted">
                          {' '}
                          {k.seen}/{k.cards}
                        </span>
                      )}
                    </li>
                  )
                })}
              </ul>
            )}
            {w.daily.length > 0 && (
              <>
                <p className="small muted">Mỗi ngày</p>
                <ul className="month__daily">
                  {w.daily.map((d, j) => (
                    <li key={j}>{d}</li>
                  ))}
                </ul>
              </>
            )}
            {w.checkpoint && (
              <p className="keyidea">
                <span className="keyidea__label">Kiểm tra cuối tuần</span>
                {w.checkpoint}
              </p>
            )}
          </Card>
        ))}
      </div>
    </Page>
  )
}
