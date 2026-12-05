import { Markdown } from './bits'

/** The saved reader and this preview share the same Markdown renderer. No API calls. */
export function KnowledgePreview({ title, body }: { title: string; body: string }) {
  return <section className="card stack" aria-label="Xem trước khi lưu">
    <h2>Xem trước khi lưu</h2>
    <p className="small muted">Bản xem trước cập nhật khi bạn sửa. Nội dung chỉ được lưu khi bạn nhấn nút xác nhận bên dưới.</p>
    <div style={{ maxHeight: '28rem', overflow: 'auto', overflowWrap: 'anywhere' }}>
      {title.trim() && <h3>{title}</h3>}
      {body.trim() ? <Markdown text={body} /> : <p className="muted">Nhập nội dung hoặc chọn file để xem trước.</p>}
    </div>
    <details>
      <summary>Cách định dạng nội dung</summary>
      <p>Nội dung dùng Markdown hoặc văn bản, không cần YAML. Sửa phần nội dung phía trên để điều chỉnh bản đọc.</p>
      <p>Ảnh dùng cú pháp <code>![mô tả](URL ảnh)</code>. Ảnh ngoài chỉ tải khi bạn bấm xem, chưa được AI đọc hay kiểm duyệt hình ảnh.</p>
      <pre style={{ overflowX: 'auto' }}>{'## Tiêu đề mục\n\n- Ý thứ nhất\n- Ý thứ hai\n\n**Chữ đậm** và [liên kết](https://docs.python.org)\n\n| Khái niệm | Ví dụ |\n| --- | --- |\n| Retry | Thử lại khi lỗi tạm thời |\n\n```python\nprint("Hello")\n```'}</pre>
    </details>
  </section>
}
