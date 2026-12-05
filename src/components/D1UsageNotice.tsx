import { useEffect } from 'react'
import { Link } from 'react-router'
import type { D1Usage } from '../../shared/d1-usage'
import { useApi } from '../lib/hooks'

/** Account analytics only; no D1 counters and no browser-side Cloudflare token. */
export function D1UsageNotice({ compact = false }: { compact?: boolean }) {
  const usage = useApi<D1Usage>('/storage/usage')
  useEffect(() => {
    const timer = setInterval(() => { if (!document.hidden) usage.reload() }, 600_000)
    return () => clearInterval(timer)
  }, [usage.reload])
  const data = usage.data
  if (compact && (!data || data.status === 'unconfigured' || (data.level === 'normal' && !data.stale))) return null
  const percent = (n: number, max: number) => (n * 100 / max).toLocaleString('vi-VN', { maximumFractionDigits: 1 }) + '%'
  const alert = data && ['warning', 'critical', 'exceeded'].includes(data.level)
  return <aside className="card stack" role={alert ? 'alert' : 'status'} aria-label="Mức sử dụng D1" style={compact ? { margin: '1rem auto', maxWidth: '76rem' } : undefined}>
    <strong>{alert ? 'Cảnh báo quota D1' : 'Mức sử dụng D1'}</strong>
    {usage.loading && !data && <p>Đang đọc số liệu tài khoản…</p>}
    {usage.error && <p>Chưa cập nhật được số liệu. Không thể kết luận quota còn đủ.</p>}
    {data?.status === 'unconfigured' && <p>Chưa bật theo dõi tự động. Người vận hành cần cấu hình token Cloudflare có quyền Account Analytics Read; không dán token vào nội dung học hoặc trình duyệt.</p>}
    {data?.status === 'unavailable' && <p>{data.stale ? 'Đang hiển thị số liệu cũ; lần cập nhật mới chưa thành công.' : 'Chưa đọc được số liệu hôm nay. Đây không phải mức sử dụng 0%.'}</p>}
    {data?.reads != null && data.writes != null && <>
      <p>Ghi: <strong>{data.writes.toLocaleString('vi-VN')} / {data.write_limit.toLocaleString('vi-VN')} hàng ({percent(data.writes, data.write_limit)})</strong> · Đọc: {data.reads.toLocaleString('vi-VN')} / {data.read_limit.toLocaleString('vi-VN')} ({percent(data.reads, data.read_limit)})</p>
      <p className="small muted">Toàn tài khoản, ngày UTC {data.day}. Cập nhật: {data.checked_at ? new Date(data.checked_at).toLocaleString('vi-VN', { timeZone: 'Asia/Ho_Chi_Minh' }) : 'chưa có'} (giờ Việt Nam). Analytics có độ trễ, không phải số đếm tức thời.</p>
      {alert && <p>{data.level === 'exceeded' ? 'Số liệu đã đạt/vượt hạn mức cấu hình. D1 có thể từ chối truy vấn; giữ bản nháp và tránh bấm lưu liên tục.' : 'Đã đạt ngưỡng cảnh báo. Tạm hoãn seed/reindex toàn bộ và kiểm tra database đang ghi nhiều.'}</p>}
    </>}
    {!compact && <p className="small muted">Ngưỡng cảnh báo 80%, nghiêm trọng 95%, đạt hạn mức 100%. Đọc analytics không ghi vào D1. Hạn mức hiển thị phải khớp gói tài khoản; không tự nâng gói.</p>}
    {compact ? <Link to="/settings">Xem trạng thái và hướng xử lý</Link> : <button type="button" className="btn" onClick={usage.reload}>Cập nhật số liệu</button>}
  </aside>
}
