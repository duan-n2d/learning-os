import { useState } from 'react'
import { Link, useNavigate } from 'react-router'
import type { ExamSummary, TrackSummary } from '../../shared/types'
import { Card, Page, PageHeader } from '../components/Page'
import { Failure, InlineError, Loading } from '../components/bits'
import { api, errMsg } from '../lib/api'
import { useApi, useTitle } from '../lib/hooks'
import { dayMonth } from '../lib/format'
import { AssessmentPicker } from '../components/AssessmentPicker'

export function TestsScreen() {
  useTitle('Kiểm tra')
  const tracks = useApi<TrackSummary[]>('/tracks')
  const exams = useApi<ExamSummary[]>('/exams')
  const nav = useNavigate()
  const [busy, setBusy] = useState<string | null>(null)
  const [err, setErr] = useState<string | null>(null)
  const [grammarLevel, setGrammarLevel] = useState(1)

  async function start(trackId: string, mode: 'short' | 'long', grammar = false) {
    setBusy(`${trackId}:${mode}${grammar ? ':grammar' : ''}`)
    setErr(null)
    try {
      const r = await api<{ id: string }>('/exams', { body: { track_id: trackId, mode, count: mode === 'short' ? 10 : undefined, ...(grammar ? { domain: 'grammar', difficulty: grammarLevel } : {}) } })
      nav(`/exam/${r.id}`)
    } catch (e) {
      setErr(errMsg(e))
      setBusy(null)
    }
  }

  if (tracks.loading && !tracks.data) {
    return (
      <Page>
        <Loading>Đang lấy các bài kiểm tra…</Loading>
      </Page>
    )
  }
  if (tracks.error || !tracks.data) {
    return (
      <Page>
        <Failure error={tracks.error ?? 'Chưa lấy được danh sách lộ trình.'} retry={tracks.reload} />
      </Page>
    )
  }

  const withQuestions = tracks.data.filter((t) => t.questions > 0)
  const recent = (exams.data ?? []).slice(0, 8)

  return (
    <Page
      rail={
        <Card>
          <div className="section-title" style={{ margin: 0 }}>
            <span>Đã làm gần đây</span>
          </div>
          {recent.length === 0 ? (
            <p className="small muted" style={{ marginTop: 'var(--s2)' }}>
              Chưa có bài nào. Chọn một lộ trình bên trái để làm test đầu tiên.
            </p>
          ) : (
            <div className="mini-list">
              {recent.map((e) => (
                <Link key={e.id} to={`/exam/${e.id}`}>
                  {e.mode === 'long' ? 'Thi thử' : 'Test ngắn'} {e.track_name}
                  <small>
                    {dayMonth(new Date(e.started_at))},{' '}
                    {e.submitted_at == null ? 'chưa nộp' : `${e.score ?? 0}/${e.max_score ?? e.count}${e.passed === true ? ', đạt' : e.passed === false ? ', chưa đạt' : ''}`}
                  </small>
                </Link>
              ))}
            </div>
          )}
        </Card>
      }
    >
      <PageHeader title="Kiểm tra" sub="Test ngắn chấm ngay từng câu. Thi thử có đồng hồ và chỉ cho điểm khi nộp." />
      <InlineError error={err} />
      <p className="small muted">Test/thi thử toàn lộ trình là ôn rộng. Để kiểm chapter hoặc bậc đã học, chọn “Mốc học theo phạm vi”; hệ thống kiểm bài tiên quyết và chỉ lấy câu được ánh xạ.</p>
      {withQuestions.length === 0 && (
        <Card>
          <p className="muted">
            Chưa có câu hỏi nào. Mở một <Link to="/tracks">lộ trình</Link> và nhờ AI soạn câu hỏi, hoặc thêm file trong thư mục questions.
          </p>
        </Card>
      )}
      <ul className="track-list">
        {withQuestions.map((t) => (
          <li key={t.id} className="track-row test-row">
            <div>
              <Link className="track-row__name" to={`/tracks/${t.id}`}>
                {t.name}
              </Link>
              <div className="track-row__meta">
                {t.questions} câu hỏi{t.exam ? `, thi thử ${t.exam.questions} câu trong ${t.exam.minutes} phút, đạt từ ${t.exam.pass_pct}%` : ''}
              </div>
              <AssessmentPicker trackId={t.id} />
              {t.kind === 'language' && t.exam?.domains.some((d) => d.id === 'grammar') && <div className="inline">
                <label className="field"><span>Quiz ngữ pháp</span><select className="select" value={grammarLevel} onChange={(e) => setGrammarLevel(Number(e.target.value))}><option value={1}>Dễ</option><option value={2}>Vừa</option><option value={3}>Khó</option></select></label>
                <button type="button" className="btn" onClick={() => start(t.id, 'short', true)} disabled={busy !== null}>{busy === `${t.id}:short:grammar` ? 'Đang soạn…' : 'Làm quiz'}</button>
              </div>}
            </div>
            <div className="inline test-row__actions">
              <button type="button" className="btn" onClick={() => start(t.id, 'short')} disabled={busy !== null}>
                {busy === `${t.id}:short` ? 'Đang soạn đề…' : 'Test 10 câu'}
              </button>
              {t.exam && (
                <button type="button" className="btn btn--primary" onClick={() => start(t.id, 'long')} disabled={busy !== null}>
                  {busy === `${t.id}:long` ? 'Đang soạn đề…' : 'Thi thử'}
                </button>
              )}
            </div>
          </li>
        ))}
      </ul>
    </Page>
  )
}
