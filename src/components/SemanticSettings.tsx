import { useEffect, useState } from 'react'
import type { SemanticStatus } from '../../shared/knowledge'
import { api, errMsg } from '../lib/api'
import { useApi } from '../lib/hooks'
import { Card } from './Page'
import { Failure } from './bits'

export function SemanticSettings({ onChange }: { onChange: () => void }) {
  const status = useApi<SemanticStatus>('/knowledge/semantic/status')
  const [consent, setConsent] = useState(false), [busy, setBusy] = useState(false), [error, setError] = useState<string | null>(null)
  useEffect(() => {
    if (!status.data?.queued) return
    const timer = setInterval(status.reload, 10_000)
    return () => clearInterval(timer)
  }, [status.data?.queued, status.reload])
  async function update(enabled: boolean) {
    setBusy(true); setError(null)
    try {
      await api('/knowledge/semantic/settings', { body: { enabled, confirm_cloud: enabled && consent } })
      status.reload(); onChange(); setConsent(false)
    } catch (e) { setError(errMsg(e)) } finally { setBusy(false) }
  }
  async function rebuild() {
    setBusy(true); setError(null)
    try { await api('/knowledge/semantic/reindex', { body: {} }); status.reload(); onChange() }
    catch (e) { setError(errMsg(e)) } finally { setBusy(false) }
  }
  async function retryFailed() {
    setBusy(true); setError(null)
    try { await api('/knowledge/semantic/retry', { body: {} }); status.reload(); onChange() }
    catch (e) { setError(errMsg(e)) } finally { setBusy(false) }
  }
  return <Card>
    <h2>Tìm theo ý nghĩa</h2>
    <p className="muted">Tìm kiến thức dù câu hỏi dùng từ khác tài liệu. Tìm theo từ khóa vẫn hoạt động khi tính năng này tắt hoặc dịch vụ chưa trả lời được.</p>
    {status.data && <div className="stack">
      <p role="status">{status.data.enabled ? 'Đang bật' : 'Đang tắt'} · {status.data.ready}/{status.data.sources} nguồn đã lập chỉ mục · {status.data.queued} công việc đang chờ · {status.data.failed} công việc lỗi.</p>
      {status.data.enabled ? <>
        <p className="small muted">Nguồn đã xác nhận và các lần sửa tiếp theo được gửi tới Workers AI để tạo embedding và lưu vector trên Cloudflare Vectorize. Agent local vẫn chỉ tìm từ khóa và không gửi câu hỏi tới dịch vụ này.</p>
        <button className="btn" disabled={busy} onClick={() => update(false)}>Tắt tìm theo ý nghĩa</button>
      </> : <>
        <label className="inline"><input type="checkbox" checked={consent} onChange={(e) => setConsent(e.target.checked)} disabled={busy || !status.data.available} />Tôi cho phép gửi các nguồn cá nhân đã lưu và câu hỏi tìm kiếm cloud tới dịch vụ embedding của Cloudflare.</label>
        <button className="btn" disabled={busy || !consent || !status.data.available} onClick={() => update(true)}>Bật tìm theo ý nghĩa</button>
      </>}
      {(status.data.available || status.data.cleanup_available) && <>
        <button className="btn btn--quiet" disabled={busy || !status.data.failed} onClick={retryFailed}>Thử lại công việc lỗi</button>
        <details><summary>Lập lại chỉ mục hoặc dọn dữ liệu</summary><p className="small muted">Khi đang bật, lập lại toàn bộ sẽ tạo lại embedding cho mọi nguồn và dùng thêm hạn mức. Để xử lý lỗi, ưu tiên nút thử lại riêng ở trên.</p><button className="btn btn--quiet" disabled={busy} onClick={rebuild}>{status.data.enabled ? 'Lập lại toàn bộ chỉ mục' : 'Thử lại dọn vector đã lưu'}</button></details>
      </>}
      {!status.data.available && <p className="small muted">Backend này chưa cấu hình dịch vụ embedding và vector. Bạn vẫn có thể lưu và tìm theo từ khóa.</p>}
      <details><summary>Dữ liệu và giới hạn</summary><p className="small muted">Bản nháp URL chưa duyệt không được gửi. Khi tắt, app ngừng tìm kiếm ngữ nghĩa và yêu cầu xóa vector ở nền; nguồn gốc trong kho được giữ. Thay đổi chỉ mục có thể mất vài phút để xuất hiện. Tạo embedding có thể dùng hạn mức hoặc phát sinh chi phí của tài khoản cloud; giới hạn ký tự/lượt gọi không phải cam kết miễn phí.</p></details>
    </div>}
    {status.error && <Failure error={status.error} retry={status.reload} />}
    {error && <Failure error={error} />}
  </Card>
}
