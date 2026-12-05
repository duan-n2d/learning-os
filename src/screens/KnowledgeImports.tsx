import { pageMaxBytes, formatKB, IMPORT_BODY_MAX_CHARS } from '../../shared/import-limits'
import { useEffect, useState, type FormEvent } from 'react'
import { Link, useNavigate, useParams } from 'react-router'
import type { KnowledgeImportJob } from '../../shared/knowledge'
import type { TrackSummary } from '../../shared/types'
import { Card, Page, PageHeader } from '../components/Page'
import { Failure, Loading } from '../components/bits'
import { KnowledgePreview } from '../components/KnowledgePreview'
import { ContentReview } from '../components/ContentReview'
import { api, errMsg } from '../lib/api'
import { useApi, useTitle } from '../lib/hooks'

const labels: Record<KnowledgeImportJob['status'], string> = { queued: 'Đang chờ xử lý', fetching: 'Đang tải và trích nội dung', review: 'Chờ bạn kiểm tra', saved: 'Đã lưu vào kho', failed: 'Chưa nhập được' }

export function KnowledgeImportsScreen() {
  useTitle('Nhập kiến thức từ URL')
  const [url, setUrl] = useState('')
  const [track, setTrack] = useState('')
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const config = useApi<{ enabled: boolean; hosts: string[]; image_hosts?: string[] }>('/knowledge/imports/config')
  const history = useApi<KnowledgeImportJob[]>('/knowledge/imports')
  const tracks = useApi<TrackSummary[]>('/tracks')
  const navigate = useNavigate()
  let enteredHost = ''
  try { enteredHost = new URL(url).hostname } catch { /* Native URL input reports malformed addresses. */ }
  const supportedHost = enteredHost && config.data ? config.data.hosts.includes(enteredHost) : null
  async function submit(e: FormEvent) {
    e.preventDefault(); setBusy(true); setError(null)
    try {
      const job = await api<KnowledgeImportJob>('/knowledge/imports', { body: { url, track_id: track || null } })
      navigate('/knowledge/imports/' + job.id)
    } catch (e) { setError(errMsg(e)) } finally { setBusy(false) }
  }
  return <Page>
    <PageHeader title="Nhập từ URL" sub="Bổ sung kiến thức" actions={<Link className="btn btn--quiet" to="/knowledge">Về kho kiến thức</Link>} />
    <p className="lead muted">Dán địa chỉ trang công khai. Hệ thống tải ở nền, rồi để bạn xem và sửa nội dung trước khi đưa vào kho của trợ lý.</p>
    <form onSubmit={submit} className="stack">
      <label className="field">URL tài liệu<input className="input" type="url" required maxLength={2000} value={url} onChange={(e) => setUrl(e.target.value)} placeholder="https://docs.python.org/3/tutorial/…" /></label>
      {supportedHost !== null && <p className="small muted" role="status">{supportedHost ? `Host được hỗ trợ: ${enteredHost}. Trang vẫn cần truy cập công khai và có nội dung phù hợp.` : `Host ${enteredHost} chưa được hỗ trợ. Xem danh sách bên dưới hoặc dán nội dung, nhập file trong kho kiến thức.`}</p>}
      <p className="small muted" role="status">Giới hạn tải trang{enteredHost ? ` cho ${enteredHost}` : ''}: <strong>{formatKB(pageMaxBytes(enteredHost))}</strong>; nội dung sau trích xuất tối đa 60.000 ký tự. Nếu vượt mức, hệ thống dừng và báo lỗi, không lưu một phần.</p>
      <label className="field">Liên kết lộ trình<select className="input" value={track} onChange={(e) => setTrack(e.target.value)}><option value="">Kiến thức chung</option>{tracks.data?.map((t) => <option key={t.id} value={t.id}>{t.name}</option>)}</select></label>
      <p className="small muted">Nhận HTML, Markdown và văn bản UTF-8; giữ ảnh PNG/JPEG/WebP từ host ảnh được phép, chỉ tải khi bạn bấm xem. Chưa hỗ trợ PDF, OCR, trang cần đăng nhập hoặc nội dung chỉ xuất hiện sau khi chạy JavaScript.</p>
      <button className="btn btn--primary" disabled={busy || !config.data?.enabled}>{busy ? 'Đang gửi…' : 'Tải bản nháp'}</button>
    </form>
    {config.error && <Failure error={config.error} retry={config.reload} />}
    {config.data && <Card>
      <h2>Các host được hỗ trợ ({config.data.hosts.length})</h2>
      <ul>{config.data.hosts.map((host) => <li key={host}><code style={{ overflowWrap: 'anywhere' }}>{host}</code></li>)}</ul>
      <p className="small muted">Chỉ các tên miền chính xác trong danh sách này được tải tự động; tên miền con khác cần được thêm riêng.</p>
      {!!config.data.image_hosts?.length && <><h3>Host ảnh được hỗ trợ</h3><p className="small" style={{ overflowWrap: 'anywhere' }}>{config.data.image_hosts.join(', ')}</p><p className="small muted">Chỉ tải PNG/JPEG/WebP khi bạn bấm xem; chưa kiểm duyệt hình ảnh, chưa đọc chữ trong ảnh. Host nội dung và host ảnh có thể khác nhau.</p></>}
      <h3>Muốn thêm website khác?</h3>
      <p>Hiện chưa có nút tự thêm host. Gửi URL mẫu cho người quản trị để kiểm tra trang công khai và bổ sung tên miền vào danh sách cho phép.</p>
      <p className="small muted">Trong lúc chờ, bạn có thể <Link to="/knowledge">dán nội dung hoặc nhập file trong kho kiến thức</Link>. Việc thêm host không tự tải toàn bộ website.</p>
    </Card>}
    {config.data && !config.data.enabled && <p role="status">Backend chưa bật hàng đợi nhập URL. Bạn vẫn có thể thêm ghi chú và file.</p>}
    {error && <Failure error={error} />}
    <h2>Các lượt nhập gần đây</h2>
    {history.loading ? <Loading>Đang tải lịch sử…</Loading> : history.error ? <Failure error={history.error} retry={history.reload} /> : <div className="stack">
      {!history.data?.length && <p className="muted">Chưa có lượt nhập URL.</p>}
      {history.data?.map((j) => <Card key={j.id}><Link to={'/knowledge/imports/' + j.id} style={{ overflowWrap: 'anywhere' }}>{j.title || j.url}</Link><p className="small muted">{labels[j.status]} · {new Date(j.created_at).toLocaleString('vi-VN')}</p></Card>)}
      {!!history.data?.length && <p className="small muted">Hiển thị tối đa 30 lượt gần nhất.</p>}
    </div>}
  </Page>
}

export function KnowledgeImportScreen() {
  const { id = '' } = useParams()
  const detail = useApi<KnowledgeImportJob>('/knowledge/imports/' + id)
  const [title, setTitle] = useState(''), [body, setBody] = useState('')
  const [moderationReceipt, setModerationReceipt] = useState<string | null>(null)
  const [busy, setBusy] = useState(false), [error, setError] = useState<string | null>(null)
  const navigate = useNavigate()
  const current = detail.data
  useTitle(current?.title || 'Lượt nhập URL')
  useEffect(() => { setTitle(detail.data?.title ?? ''); setBody(detail.data?.body ?? '') }, [detail.data?.id, detail.data?.status])
  useEffect(() => {
    if (!current || !['queued', 'fetching'].includes(current.status)) return
    const timer = setInterval(detail.reload, 2500)
    return () => clearInterval(timer)
  }, [current?.id, current?.status, detail.reload])
  async function approve(e: FormEvent) {
    e.preventDefault(); if (body.length > IMPORT_BODY_MAX_CHARS) { setError('Nội dung vượt 60.000 ký tự. Hãy chia nhỏ trước khi lưu.'); return }; if (moderationReceipt === null) { setError('Cần kiểm tra nội dung trước khi lưu.'); return }; setBusy(true); setError(null)
    try { detail.setData(await api<KnowledgeImportJob>('/knowledge/imports/' + id + '/approve', { body: { title, body, moderation_receipt: moderationReceipt } })) }
    catch (e) { setError(errMsg(e)) } finally { setBusy(false) }
  }
  async function retry() {
    setBusy(true); setError(null)
    try { detail.setData(await api<KnowledgeImportJob>('/knowledge/imports/' + id + '/retry', { body: {} })) }
    catch (e) { setError(errMsg(e)) } finally { setBusy(false) }
  }
  async function remove() {
    if (!window.confirm('Xóa lượt nhập và bản nháp? Nguồn đã xác nhận lưu vào kho vẫn được giữ.')) return
    setBusy(true); setError(null)
    try { await api('/knowledge/imports/' + id, { method: 'DELETE' }); navigate('/knowledge/imports') }
    catch (e) { setError(errMsg(e)); setBusy(false) }
  }
  return <Page>
    <PageHeader title="Kiểm tra lượt nhập" sub="Nhập kiến thức từ URL" actions={<Link className="btn btn--quiet" to="/knowledge/imports">Về danh sách nhập</Link>} />
    {detail.loading && !current ? <Loading>Đang tải lượt nhập…</Loading> : detail.error ? <Failure error={detail.error} retry={detail.reload} /> : current && <div className="stack">
      <p role="status"><strong>{labels[current.status]}</strong></p>
      <p style={{ overflowWrap: 'anywhere' }}><a href={current.url} target="_blank" rel="noreferrer">{current.url}</a></p>
      {current.final_url && current.final_url !== current.url && <p className="small muted" style={{ overflowWrap: 'anywhere' }}>Địa chỉ cuối: {current.final_url}</p>}
      {['queued', 'fetching'].includes(current.status) && <><p>Bạn có thể đóng trang này; hệ thống tiếp tục xử lý ở nền. Bản nháp chưa xuất hiện trong tìm kiếm của trợ lý.</p><button className="btn" disabled={busy} onClick={detail.reload}>Cập nhật trạng thái</button>{Date.now() - current.updated_at > 120_000 && <button className="btn" disabled={busy} onClick={retry}>Thử lại lượt bị gián đoạn</button>}</>}
      {current.error && <p className="red" role="alert">{current.error}</p>}
      {current.status === 'failed' && <button className="btn" disabled={busy} onClick={retry}>Thử lại</button>}
      {current.status === 'review' && <form className="stack" onSubmit={approve}>
        <p>Kiểm tra xem nội dung có đúng và đầy đủ không. Bước tải chưa gọi AI; kiểm duyệt văn bản bên dưới chỉ chạy khi bạn xác nhận chế độ kiểm tra.</p>
        <label className="field">Tiêu đề bản nháp<input className="input" required maxLength={200} value={title} onChange={(e) => setTitle(e.target.value)} /></label>
        <label className="field">Nội dung bản nháp<textarea className="input" rows={18} required aria-describedby="draft-size" aria-invalid={body.length > IMPORT_BODY_MAX_CHARS} value={body} onChange={(e) => setBody(e.target.value)} /></label>
        <p id="draft-size" className="small muted">{body.length.toLocaleString('vi-VN')}/60.000 ký tự. Chỉ bản đã xác nhận mới được đưa vào tìm kiếm.</p>
        <meter min={0} max={IMPORT_BODY_MAX_CHARS} low={48000} high={54000} optimum={0} value={Math.min(body.length, IMPORT_BODY_MAX_CHARS)} aria-label="Mức sử dụng giới hạn bản nháp" style={{ width: '100%' }} />
        {body.length >= 48000 && <p role={body.length > IMPORT_BODY_MAX_CHARS ? 'alert' : 'status'} className={body.length > IMPORT_BODY_MAX_CHARS ? 'red' : 'small'}>{body.length > IMPORT_BODY_MAX_CHARS ? 'Vượt giới hạn 60.000 ký tự. Chưa thể lưu; hãy chia nhỏ nội dung.' : `Bản nháp đã dùng ${Math.floor(body.length * 100 / IMPORT_BODY_MAX_CHARS)}% giới hạn. Cân nhắc chia nhỏ để dễ học và bổ sung.`}</p>}
        {body.length <= IMPORT_BODY_MAX_CHARS ? <KnowledgePreview title={title} body={body} /> : <p className="small muted">Tạm dừng preview khi nội dung quá dài. Văn bản trong ô sửa vẫn được giữ nguyên.</p>}
        {body.length <= IMPORT_BODY_MAX_CHARS && <ContentReview title={title} body={body} url={current.final_url ?? current.url} onChange={setModerationReceipt} />}
        <button className="btn btn--primary" disabled={busy || body.length > IMPORT_BODY_MAX_CHARS || moderationReceipt === null}>{busy ? 'Đang lưu…' : 'Xác nhận lưu vào kho'}</button>
      </form>}
      {current.status === 'saved' && (current.source_id ? <Link className="btn btn--primary" to={'/knowledge/' + current.source_id}>Mở nguồn trong kho</Link> : <p>Nguồn đã được lưu trước đó nhưng hiện đã bị xóa khỏi kho.</p>)}
      <button className="btn btn--quiet" disabled={busy} onClick={remove}>Xóa lượt nhập</button>
    </div>}
    {error && <Failure error={error} />}
  </Page>
}
