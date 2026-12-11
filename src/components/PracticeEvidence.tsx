import { useState } from 'react'
import { Card } from './Page'
import { api, errMsg } from '../lib/api'
import { useApi } from '../lib/hooks'

interface Attempt { id: number; response: string; reflection: string; self_scores: number[] | null; rubric_version: string | null; created_at: number }
const LANGUAGE_RUBRIC = [
  'Đúng ý và dùng từ/ngữ pháp phù hợp',
  'Diễn đạt dễ hiểu trong ngữ cảnh',
  'Có ví dụ hoặc bằng chứng cụ thể',
  'Nhận ra lỗi và nêu cách sửa',
]
const TECHNICAL_RUBRIC = [
  'Giải pháp hoặc kết quả đúng yêu cầu',
  'Có bằng chứng: thử nghiệm, đầu ra hoặc lập luận',
  'Giải thích được lựa chọn và giới hạn',
  'Nhận ra lỗi và nêu cách sửa',
]
const SCORE_LABELS = ['Chưa đạt', 'Đạt một phần', 'Có bằng chứng rõ']

export function PracticeEvidence({ lessonId, objectives }: { lessonId: string; objectives: string[] }) {
  const { data, error, reload } = useApi<Attempt[]>(`/learn/${lessonId}/attempts`)
  const [response, setResponse] = useState('')
  const [reflection, setReflection] = useState('')
  const [scores, setScores] = useState<(number | null)[]>([null, null, null, null])
  const [busy, setBusy] = useState(false)
  const [saveError, setSaveError] = useState('')
  const language = ['en', 'fr', 'de', 'zh'].includes(lessonId.split('/')[0])
  const criteria = language ? LANGUAGE_RUBRIC : TECHNICAL_RUBRIC

  async function save() {
    if (!response.trim() || scores.some((score) => score == null) || busy) return
    setBusy(true)
    setSaveError('')
    try {
      await api(`/learn/${lessonId}/attempts`, { method: 'POST', body: { response, reflection, self_scores: scores } })
      setResponse('')
      setReflection('')
      setScores([null, null, null, null])
      reload()
    } catch (e) { setSaveError(errMsg(e)) }
    finally { setBusy(false) }
  }

  return <Card>
    <h2>Thực hành và sửa bài</h2>
    <p className="small muted">Ghi câu trả lời, bản nháp hoặc đường dẫn sản phẩm thực hành. Mỗi lần lưu là một phiên bản. Điểm rubric do bạn tự chấm; chưa có người hoặc AI xác minh.</p>
    {objectives.length > 0 && <details><summary>Đối chiếu với mục tiêu bài học</summary><ul>{objectives.map((item, i) => <li key={i}>{item}</li>)}</ul></details>}
    <label className="field">Bài làm hoặc đường dẫn bằng chứng
      <textarea className="textarea" rows={6} maxLength={8000} value={response} onChange={(e) => setResponse(e.target.value)} placeholder="Viết câu trả lời hoặc mô tả việc bạn đã làm…" />
    </label>
    <label className="field">Điểm cần sửa ở lần tiếp theo
      <textarea className="textarea" rows={3} maxLength={2000} value={reflection} onChange={(e) => setReflection(e.target.value)} placeholder="Điều gì còn chưa chắc? Bạn sẽ thay đổi gì?" />
    </label>
    <fieldset className="practice-rubric"><legend>Tự đánh giá theo rubric (0–2 mỗi tiêu chí)</legend>
      <p className="small muted">0: chưa có bằng chứng · 1: có một phần · 2: có bằng chứng rõ trong bài làm.</p>
      {criteria.map((criterion, i) => <label className="field" key={criterion}>{criterion}
        <select className="select" value={scores[i] ?? ''} onChange={(event) => setScores((prev) => prev.map((value, index) => index === i ? Number(event.target.value) : value))}>
          <option value="" disabled>Chọn mức</option>
          {SCORE_LABELS.map((label, value) => <option key={value} value={value}>{value} · {label}</option>)}
        </select>
      </label>)}
    </fieldset>
    <button type="button" className="btn btn--primary" onClick={() => void save()} disabled={busy || !response.trim() || scores.some((score) => score == null)}>{busy ? 'Đang lưu…' : 'Lưu lần thực hành'}</button>
    {saveError && <p role="alert" className="red">{saveError}</p>}
    {error && <p role="alert" className="red">Chưa tải được lịch sử: {error} <button type="button" className="btn" onClick={reload}>Thử lại</button></p>}
    {data && <div aria-live="polite"><h3>Lịch sử thực hành ({data.length} lần gần nhất)</h3>
      {data.length === 0 ? <p className="small muted">Chưa có lần thực hành nào.</p> : <ol>{data.map((attempt, index) => {
        const total = attempt.self_scores?.reduce((sum, score) => sum + score, 0)
        const previous = data[index + 1]
        const previousTotal = previous?.rubric_version === attempt.rubric_version ? previous.self_scores?.reduce((sum, score) => sum + score, 0) : null
        return <li key={attempt.id}><details><summary>{new Date(attempt.created_at).toLocaleString('vi-VN')} · {total == null ? 'Chưa có rubric' : `Tự đánh giá ${total}/8`}</summary>
          {total != null && <p className="small muted">{previousTotal == null ? 'Chưa có lần trước cùng rubric để so sánh.' : `So với lần trước: ${total - previousTotal > 0 ? '+' : ''}${total - previousTotal}/8 điểm tự đánh giá.`} Điểm này không chứng minh năng lực thực tế.</p>}
          <p className="essay-read">{attempt.response}</p>
          {attempt.self_scores && <ul>{(attempt.rubric_version === 'language-v1' ? LANGUAGE_RUBRIC : TECHNICAL_RUBRIC).map((criterion, i) => <li key={criterion}>{criterion}: {attempt.self_scores?.[i]}/2</li>)}</ul>}
          {attempt.reflection && <p><strong>Cần sửa:</strong> {attempt.reflection}</p>}
        </details></li>
      })}</ol>}
    </div>}
  </Card>
}
