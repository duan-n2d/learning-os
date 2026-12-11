import { useState } from 'react'
import { Card } from './Page'
import { api, errMsg } from '../lib/api'
import { useApi } from '../lib/hooks'

interface Attempt { id: number; response: string; reflection: string; created_at: number }

export function PracticeEvidence({ lessonId, objectives }: { lessonId: string; objectives: string[] }) {
  const { data, error, reload } = useApi<Attempt[]>(`/learn/${lessonId}/attempts`)
  const [response, setResponse] = useState('')
  const [reflection, setReflection] = useState('')
  const [busy, setBusy] = useState(false)
  const [saveError, setSaveError] = useState('')

  async function save() {
    if (!response.trim() || busy) return
    setBusy(true)
    setSaveError('')
    try {
      await api(`/learn/${lessonId}/attempts`, { method: 'POST', body: { response, reflection } })
      setResponse('')
      setReflection('')
      reload()
    } catch (e) { setSaveError(errMsg(e)) }
    finally { setBusy(false) }
  }

  return <Card>
    <h2>Thực hành và sửa bài</h2>
    <p className="small muted">Ghi câu trả lời, bản nháp hoặc đường dẫn sản phẩm thực hành. Mỗi lần lưu là một phiên bản để bạn so sánh tiến bộ; chưa có người hoặc AI chấm mục này.</p>
    {objectives.length > 0 && <details><summary>Đối chiếu với mục tiêu bài học</summary><ul>{objectives.map((item, i) => <li key={i}>{item}</li>)}</ul></details>}
    <label className="field">Bài làm hoặc đường dẫn bằng chứng
      <textarea className="textarea" rows={6} maxLength={8000} value={response} onChange={(e) => setResponse(e.target.value)} placeholder="Viết câu trả lời hoặc mô tả việc bạn đã làm…" />
    </label>
    <label className="field">Điểm cần sửa ở lần tiếp theo
      <textarea className="textarea" rows={3} maxLength={2000} value={reflection} onChange={(e) => setReflection(e.target.value)} placeholder="Điều gì còn chưa chắc? Bạn sẽ thay đổi gì?" />
    </label>
    <button type="button" className="btn btn--primary" onClick={() => void save()} disabled={busy || !response.trim()}>{busy ? 'Đang lưu…' : 'Lưu lần thực hành'}</button>
    {saveError && <p role="alert" className="red">{saveError}</p>}
    {error && <p role="alert" className="red">Chưa tải được lịch sử: {error} <button type="button" className="btn" onClick={reload}>Thử lại</button></p>}
    {data && <div aria-live="polite"><h3>Lịch sử thực hành ({data.length} lần gần nhất)</h3>
      {data.length === 0 ? <p className="small muted">Chưa có lần thực hành nào.</p> : <ol>{data.map((attempt) => <li key={attempt.id}><details><summary>{new Date(attempt.created_at).toLocaleString('vi-VN')} · Lần {attempt.id}</summary><p className="essay-read">{attempt.response}</p>{attempt.reflection && <p><strong>Cần sửa:</strong> {attempt.reflection}</p>}</details></li>)}</ol>}
    </div>}
  </Card>
}
