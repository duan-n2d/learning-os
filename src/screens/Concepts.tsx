import { useMemo, useState } from 'react'
import { Link, useNavigate, useParams } from 'react-router'
import type { Concept, ConceptSummary } from '../../shared/types'
import { Card, Page, PageHeader } from '../components/Page'
import { Failure, InlineError, Loading } from '../components/bits'
import { useApi, useTitle } from '../lib/hooks'
import { evidenceLabel } from '../lib/concept-evidence'
import { api, errMsg } from '../lib/api'

const relationLabel: Record<string, string> = {
  prerequisite: 'Cần biết trước',
  related: 'Liên quan',
  specializes: 'Chuyên biệt hóa',
  applies: 'Ứng dụng',
  assesses: 'Được đánh giá bằng',
  practices: 'Luyện tập bằng',
}

export function ConceptsScreen() {
  useTitle('Khái niệm')
  const [q, setQ] = useState('')
  const { data, error, loading } = useApi<ConceptSummary[]>(`/concepts${q.trim() ? `?q=${encodeURIComponent(q.trim())}` : ''}`)
  const groups = useMemo(() => {
    const map = new Map<string, ConceptSummary[]>()
    for (const item of data ?? []) map.set(item.kind, [...(map.get(item.kind) ?? []), item])
    return [...map.entries()]
  }, [data])

  return (
    <Page>
      <PageHeader title="Khái niệm" sub="Bản đồ kiến thức dùng chung giữa các lộ trình" />
      <p className="lead muted">Mỗi khái niệm có thể xuất hiện ở nhiều track, nhưng với góc nhìn và độ sâu khác nhau.</p>
      <label className="field concept-search">
        <span className="visually-hidden">Tìm khái niệm</span>
        <input className="input" value={q} onChange={(e) => setQ(e.target.value)} placeholder="Tìm Delta Lake, RAG, CDC…" />
      </label>
      {loading && !data && <Loading>Đang tải bản đồ khái niệm…</Loading>}
      {error && <Failure error={error} />}
      {groups.map(([kind, items]) => (
        <section className="concept-section" key={kind}>
          <h2 className="section-title">{kind}</h2>
          <div className="concept-grid">
            {items.map((item) => (
              <Link className="concept-card" to={`/concepts/${item.id}`} key={item.id}>
                <span className="concept-card__title">{item.title}</span>
                <span className="concept-card__id">{item.id}</span>
                <span className="concept-card__summary">{item.summary}</span>
                <span className="small muted">{item.evidence ? evidenceLabel[item.evidence.status] : 'Chưa có kết quả đánh giá'}</span>
              </Link>
            ))}
          </div>
        </section>
      ))}
      {data && data.length === 0 && <Card><p className="muted">Không tìm thấy khái niệm phù hợp.</p></Card>}
    </Page>
  )
}

export function ConceptScreen() {
  const { namespace = '', slug = '' } = useParams()
  const conceptId = `${namespace}/${slug}`
  const { data, error, loading } = useApi<Concept>(`/concepts/${conceptId}`)
  const nav = useNavigate()
  const [busyTrack, setBusyTrack] = useState<string | null>(null)
  const [practiceError, setPracticeError] = useState<string | null>(null)
  useTitle(data?.title ?? 'Khái niệm')

  async function startPractice(trackId: string) {
    setBusyTrack(trackId)
    setPracticeError(null)
    try {
      const exam = await api<{ id: string }>('/exams', { body: { track_id: trackId, mode: 'short', concept_id: conceptId, count: 5 } })
      nav(`/exam/${exam.id}`)
    } catch (e) {
      setPracticeError(errMsg(e))
      setBusyTrack(null)
    }
  }

  if (loading && !data) return <Page><Loading>Đang tải khái niệm…</Loading></Page>
  if (error || !data) return <Page><Failure error={error ?? 'Không tìm thấy khái niệm.'} /></Page>

  const direct = data.edges.filter((edge) => edge.from_id === data.id)
  const incoming = data.edges.filter((edge) => edge.to_id === data.id)
  const learning = data.content.filter((item) => item.title && ['learn', 'article', 'knowledge', 'lesson'].includes(item.content_type)).slice(0, 6)

  return (
    <Page rail={
      <Card>
        <h2 className="section-title" style={{ margin: 0 }}>Trong các track</h2>
        <p className="small muted">Một concept có thể có nhiều cách giải thích.</p>
        <div className="stack">
          {data.content.length === 0 && <span className="small muted">Chưa có bài liên kết.</span>}
          {data.content.map((item) => item.title ? (
            <Link key={`${item.content_type}:${item.content_id}`} to={contentHref(item)}>
              {item.title}<span className="small muted">{item.track_name ? ` · ${item.track_name}` : ''}</span>
            </Link>
          ) : null)}
        </div>
      </Card>
    }>
      <PageHeader title={data.title} sub={<Link to="/concepts">Khái niệm</Link>} />
      <div className="concept-hero">
        <span className="chip">{data.kind}</span>
        <span className="small muted">{data.id}</span>
        <p className="lead">{data.summary}</p>
      </div>
      <Card>
        <h2 className="section-title">Bằng chứng học tập</h2>
        {data.evidence ? (
          <p>
            <strong>{evidenceLabel[data.evidence.status]}</strong> · {data.evidence.correct_questions} câu đúng,
            {' '}{data.evidence.wrong_questions} câu sai, {data.evidence.review_passes} lượt ôn nhớ,
            {' '}{data.evidence.review_lapses} lượt ôn quên/khó.
          </p>
        ) : <p>Chưa có câu hỏi hoặc thẻ ôn được liên kết trực tiếp với khái niệm này và đã được đánh giá.</p>}
        <p className="small muted">Đã xem bài hoặc được AI giải thích chưa được tính là hiểu. Trạng thái này là tín hiệu để chọn bài ôn, không phải chứng nhận năng lực.</p>
      </Card>
      <Card>
        <h2 className="section-title">Học lại → kiểm tra lại</h2>
        <p className="small muted">Chọn một bài có liên kết trực tiếp với khái niệm, sau đó làm test chỉ gồm câu hỏi được gắn khái niệm này. Kết quả sẽ cập nhật phần bằng chứng khi bạn nộp bài.</p>
        {learning.length > 0 ? <ul className="stack">{learning.map((item) => <li key={`${item.content_type}:${item.content_id}`}>
          <Link to={contentHref(item)}>{item.title}</Link>{item.track_name && <span className="small muted"> · {item.track_name}</span>}
        </li>)}</ul> : <p className="muted">Chưa có bài học được liên kết trực tiếp với khái niệm này.</p>}
        {data.practice.length > 0 ? <div className="stack" style={{ marginTop: 'var(--s4)' }}>
          {data.practice.map((item) => <div className="inline" key={item.track_id}>
            <button type="button" className="btn btn--primary" onClick={() => startPractice(item.track_id)} disabled={busyTrack !== null}>
              {busyTrack === item.track_id ? 'Đang tạo bài…' : `Luyện lại trong ${item.track_name}`}
            </button>
            <span className="small muted">{item.questions} câu đã gắn khái niệm</span>
          </div>)}
          {data.practice.every((item) => item.questions < 2) && <p className="small muted">Cần ít nhất hai câu hỏi khác nhau được trả lời đúng sau lỗi gần nhất để có bằng chứng mạnh hơn.</p>}
        </div> : <p className="muted">Chưa có câu hỏi khách quan gắn trực tiếp; hiện chưa thể tạo bài luyện riêng cho khái niệm này.</p>}
        <InlineError error={practiceError} />
      </Card>
      {direct.length > 0 && <RelationGroup title="Liên kết đi ra" edges={direct} />}
      {incoming.length > 0 && <RelationGroup title="Được dùng bởi" edges={incoming} reverse />}
    </Page>
  )
}

function contentHref(item: Concept['content'][number]) {
  if (item.content_type === 'knowledge') return `/knowledge/${item.content_id}`
  if (item.content_type === 'article') return `/library/${item.content_id}`
  if (item.content_type === 'learn') return `/learn/${item.content_id}`
  if (item.content_type === 'deck') return `/decks/${item.content_id}`
  if (item.content_type === 'lesson' && item.track_id) return `/tracks/${item.track_id}`
  if (item.content_type === 'question' && item.track_id) return `/tracks/${item.track_id}/questions`
  return '/concepts'
}

function RelationGroup({ title, edges, reverse = false }: { title: string; edges: Concept['edges']; reverse?: boolean }) {
  return (
    <section className="concept-relations">
      <h2 className="section-title">{title}</h2>
      <div className="concept-relation-list">
        {edges.map((edge) => {
          const target = reverse ? edge.from_id : edge.to_id
          return <Link className="concept-relation" to={`/concepts/${target}`} key={`${edge.from_id}:${edge.to_id}:${edge.type}`}>
            <span>{relationLabel[edge.type] ?? edge.type}</span>
            <strong>{edge.title ?? target}</strong>
          </Link>
        })}
      </div>
    </section>
  )
}
