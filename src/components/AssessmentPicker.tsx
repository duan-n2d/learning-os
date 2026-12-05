import { useState } from 'react'
import { Link, useNavigate } from 'react-router'
import type { AssessmentAvailability } from '../../shared/assessment'
import { api, errMsg } from '../lib/api'
import { useApi } from '../lib/hooks'

export function AssessmentPicker({ trackId }: { trackId: string }) {
  const scopes = useApi<AssessmentAvailability[]>('/assessment-scopes?track_id=' + encodeURIComponent(trackId))
  const [selected, setSelected] = useState(''), [busy, setBusy] = useState(false), [error, setError] = useState<string | null>(null)
  const navigate = useNavigate(), scope = scopes.data?.find(s => s.id === selected)
  async function start() {
    if (!scope?.ready) return
    setBusy(true); setError(null)
    try { const exam = await api<{ id: string }>('/exams', { body: { track_id: trackId, scope_id: scope.id } }); navigate('/exam/' + exam.id) }
    catch (e) { setError(errMsg(e)); scopes.reload() } finally { setBusy(false) }
  }
  if (!scopes.data?.length && !scopes.error) return null
  return <div className="stack" style={{ width: '100%', marginTop: '1rem' }}>
    <label className="field">Mốc học theo phạm vi<select className="input" value={selected} onChange={e => setSelected(e.target.value)}>
      <option value="">Chọn chapter hoặc bậc…</option>
      {scopes.data?.map(s => <option key={s.id} value={s.id}>{s.stage} · {s.title}{s.optional ? ' · tùy chọn' : ''}</option>)}
    </select></label>
    {scopes.error && <p role="alert">Chưa tải được mốc học. Các nút test rộng không thay thế mốc này.</p>}
    {scope && <>
      <p>{scope.required_count} câu · {scope.minutes} phút · đạt từ {scope.pass_pct}%. Ngân hàng đúng phạm vi hiện có {scope.available}/{scope.pool_size} câu.</p>
      {!!scope.shortfalls.length && <p role="status">Chưa đủ câu đúng phạm vi: {scope.shortfalls.map(d => `${d.domain}: ${d.available}/${d.need}`).join('; ')}. Không lấy câu bậc sau bù vào.</p>}
      {!!scope.unpublished_lessons.length && <p role="status">Chưa phát hành đủ {scope.unpublished_lessons.length} bài tiên quyết của mốc này.</p>}
      {!!scope.unfinished_lessons.length && <details><summary>Còn {scope.unfinished_lessons.length} bài tiên quyết cần hoàn thành</summary><ul>{scope.unfinished_lessons.map(id => <li key={id}><Link to={'/tracks/' + trackId + '?lesson=' + encodeURIComponent(id)}>{id.replace(trackId + '--','')}</Link></li>)}</ul></details>}
      <p className="small muted">Điểm đề chỉ xác nhận phần câu hỏi; checklist, sản phẩm và rubric dự án vẫn cần kiểm riêng. Đây không phải chứng nhận trình độ.</p>
      <button type="button" className="btn btn--primary" disabled={busy || !scope.ready} onClick={start}>{busy ? 'Đang tạo đề…' : 'Làm đề đúng phạm vi'}</button>
    </>}
    {error && <p role="alert">{error}</p>}
  </div>
}
