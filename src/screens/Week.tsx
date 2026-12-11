import { useEffect, useRef, useState } from 'react'
import { Link, useSearchParams } from 'react-router'
import type { ConceptSummary, Week } from '../../shared/types'
import { Page, Row } from '../components/Page'
import { Failure, InlineError, Loading } from '../components/bits'
import { api, errMsg } from '../lib/api'
import { useApi, useDebounced, useTitle } from '../lib/hooks'
import { clock, dayMonth, minutesText, parseDay, WEEKDAY_SHORT } from '../lib/format'

type Answers = { fast: string; stuck: string; next: string }
const QUESTIONS: { k: keyof Answers; q: string }[] = [
  { k: 'fast', q: 'Tuần này điều gì vào đầu nhanh nhất?' },
  { k: 'stuck', q: 'Chỗ nào còn vướng?' },
  { k: 'next', q: 'Tuần sau bỏ bớt hoặc thêm gì?' },
]

export function WeekScreen() {
  useTitle('Nhìn lại tuần')
  const [params, setParams] = useSearchParams()
  const start = params.get('start')
  const { data, error, loading, reload } = useApi<Week>(`/week${start ? `?start=${start}` : ''}`)
  const concepts = useApi<ConceptSummary[]>('/concepts')
  const [answers, setAnswers] = useState<Answers>({ fast: '', stuck: '', next: '' })
  const [save, setSave] = useState<{ kind: 'idle' | 'saving' | 'saved' | 'error'; at?: number; msg?: string }>({ kind: 'idle' })
  const forWeek = useRef<string | null>(null)

  useEffect(() => {
    if (!data || forWeek.current === data.week_start) return
    forWeek.current = data.week_start
    setAnswers({ fast: data.answers.fast ?? '', stuck: data.answers.stuck ?? '', next: data.answers.next ?? '' })
    setSave(data.updated_at ? { kind: 'saved', at: data.updated_at } : { kind: 'idle' })
  }, [data])

  async function persist() {
    if (!data) return
    setSave({ kind: 'saving' })
    try {
      await api(`/week/${data.week_start}`, { method: 'PUT', body: { answers } })
      setSave({ kind: 'saved', at: Date.now() })
    } catch (e) {
      setSave({ kind: 'error', msg: errMsg(e) })
    }
  }
  const autosave = useDebounced(() => void persist(), 1000)

  if (loading && !data) {
    return (
      <Page>
        <Loading>Đang mở thời khoá biểu tuần…</Loading>
      </Page>
    )
  }
  if (error || !data) {
    return (
      <Page>
        <Failure error={error ?? 'Chưa lấy được số liệu tuần.'} retry={reload} />
      </Page>
    )
  }

  const s = parseDay(data.week_start)
  const e = parseDay(data.week_end)
  const t = data.totals
  const dayTotals = Array.from({ length: 7 }, (_, i) => data.rows.reduce((n, r) => n + (r.minutes[i] ?? 0), 0))
  const hasAnswers = answers.fast || answers.stuck || answers.next
  const { current, previous } = data.performance
  const gaps = (concepts.data ?? []).filter((item) => item.evidence?.status === 'needs_review')
    .sort((a, b) => (b.evidence?.updated_at ?? 0) - (a.evidence?.updated_at ?? 0)).slice(0, 3)
  const demonstrated = (concepts.data ?? []).filter((item) => item.evidence?.status === 'demonstrated').length

  function go(to: string | null) {
    autosave.flush()
    const p = new URLSearchParams()
    if (to) p.set('start', to)
    setParams(p)
  }

  return (
    <Page>
      <Row
        m={
          <span>
            {dayMonth(s)} đến {dayMonth(e)}
          </span>
        }
      >
        <div className="stack">
          <h1>Nhìn lại tuần</h1>
          <p className="measure">
            {t.days
              ? `Bạn học ${t.days} buổi, tổng ${minutesText(t.minutes)}; ôn ${t.cards} lượt thẻ, nắm thêm ${t.lessons_mastered} bài, làm ${t.answers} câu hỏi.`
              : 'Tuần này chưa có buổi học nào được ghi lại.'}
          </p>
          <div className="inline ui">
            <button type="button" className="btn btn--quiet" onClick={() => go(data.prev)}>
              Tuần trước
            </button>
            {data.next && (
              <button type="button" className="btn btn--quiet" onClick={() => go(data.next)}>
                Tuần sau
              </button>
            )}
          </div>
        </div>
      </Row>

      <Row gap m="phút học">
        {data.rows.length === 0 ? (
          <p className="muted measure">Thời khoá biểu trống. Mỗi phiên học, lượt ôn thẻ và bài test sẽ được ghi vào đây theo từng ngày.</p>
        ) : (
          <div className="tbl-wrap">
            <table className="tbl timetable">
              <caption className="visually-hidden">Số phút học theo ngày và track</caption>
              <thead>
                <tr>
                  <th scope="col">Track</th>
                  {WEEKDAY_SHORT.map((d) => (
                    <th key={d} scope="col" className="num">
                      {d}
                    </th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {data.rows.map((r) => (
                  <tr key={r.track_id}>
                    <th scope="row">{r.name}</th>
                    {r.minutes.map((m, i) => (
                      <td key={i} className="num">
                        {m ? Math.round(m) : ''}
                      </td>
                    ))}
                  </tr>
                ))}
              </tbody>
              <tfoot>
                <tr>
                  <th scope="row">Cả ngày</th>
                  {dayTotals.map((m, i) => (
                    <td key={i} className="num">
                      {m ? Math.round(m) : ''}
                    </td>
                  ))}
                </tr>
              </tfoot>
            </table>
          </div>
        )}
      </Row>

      <Row gap m="kết quả">
        <div className="stack measure">
          <h2>Bằng chứng học tập</h2>
          <p>{current.attempted > 0
            ? `${current.correct}/${current.attempted} lượt trả lời câu khách quan đúng (${Math.round(100 * current.correct / current.attempted)}%).`
            : 'Tuần này chưa có lượt trả lời câu khách quan nào được nộp và chấm.'}</p>
          <p>{current.review_passes + current.review_lapses > 0
            ? `${current.review_passes} lượt ôn tự đánh giá nhớ, ${current.review_lapses} lượt quên/khó.`
            : 'Tuần này chưa có lượt ôn thẻ được đánh giá.'}</p>
          <p>{data.practice_attempts > 0 ? `${data.practice_attempts} bản thực hành mở đã lưu để so sánh và sửa lại.` : 'Tuần này chưa lưu bản thực hành mở nào.'} <Link to="/learn">Mở bài học</Link></p>
          {previous.attempted > 0 && <p className="small muted">Tuần trước: {previous.correct}/{previous.attempted} lượt đúng ({Math.round(100 * previous.correct / previous.attempted)}%). So sánh chỉ tham khảo vì câu hỏi và số lần làm có thể khác nhau.</p>}
          <p className="small muted">Lượt ôn là tự đánh giá; số lượt trả lời đúng chưa chứng minh đã vận dụng được ngoài bài test.</p>
        </div>
      </Row>

      {!data.next && <Row gap m="hiện tại">
        <div className="stack measure">
          <h2>Điểm cần củng cố</h2>
          {concepts.error && <Failure error={concepts.error} retry={concepts.reload} />}
          {concepts.loading && !concepts.data && <Loading>Đang đọc bằng chứng khái niệm…</Loading>}
          {gaps.length ? <ul className="stack">{gaps.map((item) => <li key={item.id}>
            <Link to={`/concepts/${item.id}`}>{item.title}</Link>
            <span className="small muted"> · Xem bài liên quan và luyện lại</span>
          </li>)}</ul> : concepts.data && <p className="muted">Chưa có khái niệm nào được gắn trạng thái cần ôn. Những nội dung chưa có câu hỏi liên kết vẫn chưa được đo.</p>}
          {concepts.data && <p className="small muted">{demonstrated} khái niệm có bằng chứng từ ít nhất hai câu hỏi đúng khác nhau sau lỗi gần nhất. Đây là trạng thái hiện tại, không phải số khái niệm đạt riêng trong tuần.</p>}
        </div>
      </Row>}

      <Row gap m={hasAnswers ? null : 'khoảng 5 phút'}>
        <h2>Ba câu hỏi cho tuần này</h2>
      </Row>
      {QUESTIONS.map(({ k, q }) => (
        <Row key={k}>
          <label className="field reflect">
            <span>{q}</span>
            <textarea
              className="textarea textarea--tim"
              rows={3}
              value={answers[k]}
              onChange={(ev) => {
                setAnswers((a) => ({ ...a, [k]: ev.target.value }))
                setSave({ kind: 'idle' })
                autosave.queue()
              }}
              onBlur={autosave.flush}
            />
          </label>
        </Row>
      ))}
      <Row>
        <div className="stack measure">
          <div className="inline">
            <button type="button" className="btn btn--primary" onClick={() => void persist()} disabled={save.kind === 'saving'}>
              {save.kind === 'saved' ? 'Đã lưu câu trả lời' : 'Lưu câu trả lời'}
            </button>
            <span className="status" role="status">
              {save.kind === 'saving' ? 'Đang lưu…' : save.kind === 'saved' && save.at ? `Lưu lúc ${clock(save.at)}` : 'Tự lưu khi bạn gõ.'}
            </span>
          </div>
          {save.kind === 'error' && <InlineError error={`Chưa lưu được: ${save.msg} Câu trả lời vẫn còn trong ô; bấm Lưu câu trả lời khi có mạng.`} />}
        </div>
      </Row>
    </Page>
  )
}
