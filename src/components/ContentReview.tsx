import { useEffect, useRef, useState } from 'react'
import type { ContentReviewResult } from '../../shared/content-safety'
import { api, errMsg } from '../lib/api'
import { useApi } from '../lib/hooks'
import { Failure } from './bits'

export function ContentReview({ title, body, url, onChange }: { title: string; body: string; url: string | null; onChange: (receipt: string | null) => void }) {
  const policy = useApi<{ required: boolean; available?: boolean; cloud_available?: boolean; local_available?: boolean }>('/knowledge/policy')
  const [mode, setMode] = useState<'cloud' | 'local'>('cloud'), [consent, setConsent] = useState(false)
  const [result, setResult] = useState<ContentReviewResult | null>(null), [error, setError] = useState<string | null>(null), [busy, setBusy] = useState(false)
  const fingerprint = JSON.stringify([title, body, url]), current = useRef(fingerprint); current.current = fingerprint
  useEffect(() => { setResult(null); setError(null); onChange(policy.data?.required === false ? '' : null) }, [fingerprint, policy.data?.required])
  async function review() {
    const snapshot = fingerprint
    setBusy(true); setError(null); onChange(null)
    try {
      const r = await api<ContentReviewResult>('/knowledge/policy/review', { body: { title, body, url, mode, confirm_cloud: consent } })
      if (current.current !== snapshot) return
      setResult(r); onChange(r.verdict === 'allow' ? r.receipt : null)
    } catch (e) { if (current.current === snapshot) setError(errMsg(e)) }
    finally { setBusy(false) }
  }
  if (policy.data?.required === false) return null
  return <section className="card stack" aria-label="Kiểm tra nội dung">
    <h2>Kiểm tra nội dung trước khi lưu</h2>
    <p className="small muted">Không nhận khiêu dâm, lừa đảo, kích động bạo lực hay hướng dẫn gây hại. Tài liệu giáo dục về chủ đề nhạy cảm được xét theo ngữ cảnh. AI có thể đánh giá sai; kết quả này chưa kiểm duyệt hình ảnh hoặc uy tín website.</p>
    <label className="field">Kiểm tra bằng<select className="input" value={mode} onChange={(e) => setMode(e.target.value as 'cloud' | 'local')}><option value="cloud" disabled={policy.data?.cloud_available === false}>Cloudflare Workers AI</option><option value="local" disabled={!policy.data?.local_available}>Model kiểm duyệt local{!policy.data?.local_available ? ' — chưa cấu hình' : ''}</option></select></label>
    {mode === 'cloud' ? <label className="inline"><input type="checkbox" checked={consent} onChange={(e) => setConsent(e.target.checked)} />Tôi đồng ý gửi tiêu đề, URL tham khảo và toàn bộ văn bản tới AI cloud để kiểm tra nội dung.</label> : <p className="small muted">Chỉ gọi model local, không chuyển sang cloud.</p>}
    <p className="small muted">Tối đa {Math.max(1, Math.ceil(body.trim().length / 12000))} lượt kiểm tra theo từng phần; dùng chung hạn mức AI. Sửa nội dung hoặc URL cần kiểm tra lại. Xác nhận có hiệu lực 15 phút.</p>
    {policy.data?.available === false && <p role="status">Quản trị viên chưa cấu hình khóa kiểm duyệt ở backend. Chưa thể xác nhận lưu.</p>}
    <button type="button" className="btn" disabled={busy || !policy.data || policy.data.available === false || !title.trim() || !body.trim() || (mode === 'cloud' && (!consent || policy.data.cloud_available === false))} onClick={review}>{busy ? 'Đang kiểm tra…' : 'Kiểm tra nội dung'}</button>
    {result && <p role="status">{result.verdict === 'allow' ? 'Đã kiểm tra — có thể xác nhận lưu.' : result.verdict === 'block' ? 'Không cho phép lưu nội dung này.' : 'Chưa đủ cơ sở cho phép lưu; hãy làm rõ ngữ cảnh học tập và kiểm tra lại.'} {result.reason}</p>}
    {policy.error && <Failure error={policy.error} retry={policy.reload} />}
    {error && <Failure error={error} />}
  </section>
}

export function SourceSafety({ id, revision, title, body, url, onReviewed }: { id: string; revision: number; title: string; body: string; url: string | null; onReviewed: (ready: boolean) => void }) {
  const data = useApi<{ required: boolean; reviewed: boolean; revision: number }>('/knowledge/sources/' + id + '/safety')
  const [receipt, setReceipt] = useState<string | null>(null), [error, setError] = useState<string | null>(null), [busy, setBusy] = useState(false)
  useEffect(() => { onReviewed(!!data.data && (!data.data.required || (data.data.reviewed && data.data.revision === revision))) }, [data.data, revision])
  async function approve() {
    setBusy(true); setError(null)
    try { await api('/knowledge/sources/' + id + '/safety', { body: { revision, receipt } }); data.reload() }
    catch (e) { setError(errMsg(e)) } finally { setBusy(false) }
  }
  if (data.data && !data.data.required) return null
  return <section className="stack" aria-label="Trạng thái kiểm duyệt nguồn">
    {data.data?.reviewed ? <p className="small muted">Phiên bản này đã được kiểm tra theo chính sách nội dung hiện tại.</p> : <>
      <p>Nguồn chưa được kiểm duyệt nên chưa dùng trong tìm kiếm AI, embedding hoặc graph. Bạn vẫn đọc và sửa được nội dung.</p>
      <ContentReview title={title} body={body} url={url} onChange={setReceipt} />
      <button className="btn" disabled={busy || receipt === null} onClick={approve}>Cho phép dùng nguồn với AI</button>
    </>}
    {data.error && <Failure error={data.error} retry={data.reload} />}
    {error && <Failure error={error} />}
  </section>
}
