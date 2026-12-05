import { Link } from 'react-router'
import type { LearningHit, ReviewRecommendation } from '../../shared/learning'
import { useApi } from '../lib/hooks'
import { Failure, Loading } from './bits'

const typeName: Record<LearningHit['type'], string> = { article: 'Thư viện', learn: 'Bài học', lesson: 'Lộ trình', deck: 'Ôn tập', question: 'Câu hỏi', knowledge: 'Kho cá nhân' }
export function LearningLinks({ hits, citations = false }: { hits: LearningHit[]; citations?: boolean }) {
  return <ul className="stack">{hits.map((h, i) => <li key={`${h.type}:${h.id}`}>
    <Link to={h.href}>{citations && `[L${i + 1}] `}{h.title}</Link><span className="small muted"> · {typeName[h.type]}</span>
    {!h.via.length && <span className="small muted"> · khớp từ khóa</span>}
    {!!h.via.length && <p className="small muted">Qua concept: {h.via.map((id, i) => <span key={id}>{i > 0 && ', '}<Link to={'/concepts/' + id}>{id}</Link></span>)}</p>}
  </li>)}</ul>
}

export function LearningRecommendations({ cardId }: { cardId?: string }) {
  const data = useApi<ReviewRecommendation[]>(cardId ? '/learning/cards/' + encodeURIComponent(cardId) : '/learning/recommendations')
  return <section className="stack" aria-label="Gợi ý học lại">
    <h2>Gợi ý học lại</h2>
    <p className="small muted">Dựa trên kết quả ôn và liên kết concept; không tự đổi lịch ôn hay điểm.</p>
    {data.loading && <Loading>Đang tìm nguồn học lại…</Loading>}
    {data.error && <Failure error={data.error} retry={data.reload} />}
    {data.data?.length === 0 && <p className="muted">Chưa có kết quả quên/khó hoặc câu đã chấm sai để gợi ý.</p>}
    {data.data?.map((r) => <article className="card stack" key={`${r.type}:${r.id}`}>
      <Link to={r.href}><strong>{r.title}</strong></Link>
      <p className="small muted">{r.reason}</p>
      {!!r.concepts.length && <p>{r.concepts.map((c) => <Link className="chip" key={c.id} to={'/concepts/' + c.id}>{c.title}</Link>)}</p>}
      {r.resources.length ? <LearningLinks hits={r.resources} /> : <p className="muted">Chưa có nguồn đã liên kết cho mục này. Chưa đủ dữ liệu để chọn bài học lại.</p>}
    </article>)}
  </section>
}
