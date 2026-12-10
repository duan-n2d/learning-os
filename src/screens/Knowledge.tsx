import { useEffect, useRef, useState, type FormEvent } from 'react'
import { Link, useNavigate, useParams, useSearchParams } from 'react-router'
import type { BrainResult, KnowledgeDocument, KnowledgeHit, KnowledgeSource, SemanticStatus } from '../../shared/knowledge'
import type { TrackSummary } from '../../shared/types'
import { Card, Page, PageHeader } from '../components/Page'
import { Failure, Loading, Markdown } from '../components/bits'
import { api, errMsg } from '../lib/api'
import { useApi, useTitle } from '../lib/hooks'
import { SemanticSettings } from '../components/SemanticSettings'
import { KnowledgePreview } from '../components/KnowledgePreview'
import { KnowledgeGraph } from '../components/KnowledgeGraph'
import { LearningLinks, LearningRecommendations } from '../components/LearningLinks'
import { ContentReview, SourceSafety } from '../components/ContentReview'

type SourcePage = { items: KnowledgeSource[]; next: string | null }

function SourceLinks({ hits }: { hits: KnowledgeHit[] }) {
  return <ol className="stack">{hits.map((h, i) => <li key={`${h.source_id}:${h.revision}:${h.position}`}>
    <Link to={`/knowledge/${h.source_id}?revision=${h.revision}`}>[K{i + 1}] {h.title}</Link>
    <span className="small muted"> — bản {h.revision}, đoạn {h.position + 1}</span>
    <details><summary>Xem đoạn nguồn</summary><p style={{ whiteSpace: 'pre-wrap', overflowWrap: 'anywhere' }}>{h.body}</p></details>
  </li>)}</ol>
}

function BrainPanel() {
  const [question, setQuestion] = useState('')
  const [mode, setMode] = useState<'cloud' | 'local'>(() => {
    try { return localStorage.getItem('brain-mode') === 'local' ? 'local' : 'cloud' } catch { return 'cloud' }
  })
  useEffect(() => { try { localStorage.setItem('brain-mode', mode) } catch { /* The current selection still applies in this tab. */ } }, [mode])
  const [result, setResult] = useState<BrainResult | null>(null)
  const [error, setError] = useState<string | null>(null)
  const [busy, setBusy] = useState(false)
  const status = useApi<{ local_configured: boolean }>('/brain/status')
  const history = useApi<{ id: string; question: string; created_at: number }[]>('/brain/runs')
  const [runId, setRunId] = useState<string | null>(null)
  async function ask(e: FormEvent) {
    e.preventDefault(); setBusy(true); setError(null); setResult(null); setRunId(null)
    try {
      const r = await api<BrainResult & { id: string }>('/brain/run', { body: { question, mode } })
      setResult(r); setRunId(r.id); history.reload()
    } catch (e) { setError(errMsg(e)) } finally { setBusy(false) }
  }
  async function open(id: string) {
    setBusy(true); setError(null)
    try {
      const r = await api<BrainResult & { question: string }>('/brain/runs/' + id)
      setResult(r); setQuestion(r.question); setRunId(id)
    } catch (e) { setError(errMsg(e)) } finally { setBusy(false) }
  }
  async function removeRun() {
    if (!runId || !window.confirm('Xóa lượt hỏi và bản sao các đoạn nguồn trong lượt này?')) return
    setBusy(true); setError(null)
    try { await api('/brain/runs/' + runId, { method: 'DELETE' }); setRunId(null); setResult(null); history.reload() }
    catch (e) { setError(errMsg(e)) } finally { setBusy(false) }
  }
  return <section aria-labelledby="brain-title" className="stack">
    <h2 id="brain-title">Hỏi kho kiến thức</h2>
    <p className="muted">Trợ lý tìm nguồn cá nhân, Thư viện, Bài học và mục ôn qua từ khóa/concept, xem tiến độ và đề xuất học lại. Các đề xuất chưa tự lưu vào thẻ hay lịch học.</p>
    <form onSubmit={ask} className="stack">
      <label className="field">Câu hỏi<textarea className="input" rows={3} required maxLength={2000} value={question} onChange={(e) => setQuestion(e.target.value)} placeholder="Đối chiếu ghi chú Kafka của tôi và đề xuất một bài tập 20 phút…" /></label>
      <label className="field">Xử lý bằng<select className="input" value={mode} onChange={(e) => setMode(e.target.value as 'cloud' | 'local')}>
        <option value="cloud">AI cloud đã cấu hình</option>
        <option value="local" disabled={!status.data?.local_configured}>LLM local{!status.data?.local_configured ? ' — chưa cấu hình backend' : ''}</option>
      </select></label>
      <p className="small muted">{mode === 'local' ? 'Chỉ gọi endpoint local do bạn cấu hình; không chuyển sang cloud. Tìm nguồn bằng từ khóa, không gửi câu hỏi tới embedding cloud. Nguồn và lịch sử vẫn lưu ở backend đang dùng.' : 'Câu hỏi, đoạn nguồn và tiến độ được agent đọc có thể gửi đến nhà cung cấp AI đã cấu hình.'}</p>
      <button className="btn btn--primary" disabled={busy || !question.trim() || (mode === 'local' && !status.data?.local_configured)}>{busy ? 'Đang xử lý…' : 'Hỏi trợ lý'}</button>
    </form>
    {busy && <p role="status">Đang tìm nguồn và xử lý câu hỏi…</p>}
    {error && <Failure error={error} />}
    {result && <Card>
      <p className="small muted">{result.mode === 'local' ? 'LLM local' : 'Cloud · ' + result.provider}{result.stopped_by_limit ? ' · Đã chạm giới hạn' : ''}</p>
      <Markdown text={result.answer} />
      <h3>Nguồn đã cung cấp cho trợ lý</h3>
      {result.sources.length ? <SourceLinks hits={result.sources} /> : <p>Không tìm được nguồn cá nhân phù hợp. Câu trả lời có thể dựa trên kiến thức chung.</p>}
      {!!result.learning_sources?.length && <><h3>Nguồn học tập</h3><LearningLinks hits={result.learning_sources} citations /></>}
      <details><summary>Các bước đã thực hiện</summary><ul>{result.trace.map((t, i) => <li key={i}>{{ search_knowledge: 'Tìm nguồn', search_learning: 'Tìm qua concept', get_review_recommendations: 'Tìm nguồn học lại', read_source: 'Đọc thêm nguồn', get_learning_progress: 'Xem tiến độ học tập' }[t.tool] ?? t.tool}: {t.summary}</li>)}</ul></details>
      <button type="button" className="btn btn--quiet" disabled={busy} onClick={removeRun}>Xóa lượt hỏi này</button>
    </Card>}
    <details><summary>Lịch sử gần đây</summary>
      {history.error && <Failure error={history.error} retry={history.reload} />}
      <ul>{history.data?.map((h) => <li key={h.id}><button className="btn btn--quiet" disabled={busy} onClick={() => open(h.id)}>{h.question}</button></li>)}</ul>
    </details>
  </section>
}

export function KnowledgeScreen() {
  useTitle('Kho kiến thức cá nhân')
  const [query, setQuery] = useState('')
  const [search, setSearch] = useState('')
  const [cursor, setCursor] = useState('')
  const [keywordOnly, setKeywordOnly] = useState(false)
  const semantic = useApi<SemanticStatus>('/knowledge/semantic/status')
  const list = useApi<SourcePage>('/knowledge' + (cursor ? '?before=' + encodeURIComponent(cursor) : ''))
  const found = useApi<KnowledgeHit[]>(search ? '/knowledge/search?q=' + encodeURIComponent(search) + (keywordOnly ? '&mode=keyword' : '') : null)
  return <Page rail={<Card className="knowledge-assistant"><BrainPanel /></Card>}>
    <PageHeader title="Kho kiến thức" sub="Second brain của bạn" actions={<div className="inline"><Link className="btn" to="/knowledge/imports">Nhập từ URL</Link><Link className="btn btn--primary" to="/knowledge/new">Thêm kiến thức</Link></div>} />
    <p className="lead muted">Lưu ghi chú, tài liệu Markdown và nguồn tham khảo. Bạn có thể bổ sung kiến thức ngoài các lộ trình có sẵn.</p>
    <p className="small muted">Tìm kiếm và trợ lý chỉ dùng nguồn đã kiểm duyệt. Nguồn cũ chưa kiểm tra vẫn ở danh sách bên dưới; mở nguồn để kiểm tra trước khi dùng với AI.</p>
    <div className="workspace-tools">
    <SemanticSettings onChange={() => { semantic.reload(); found.reload() }} />
    {semantic.data?.enabled && <label className="inline"><input type="checkbox" checked={keywordOnly} onChange={(e) => setKeywordOnly(e.target.checked)} />Chỉ tìm theo từ khóa cho câu hỏi này</label>}
    <form className="inline" onSubmit={(e) => { e.preventDefault(); const next = query.trim(); if (next === search) found.reload(); else setSearch(next) }}>
      <label className="field" style={{ flex: 1 }}>Tìm trong nguồn cá nhân<input className="input" type="search" maxLength={500} value={query} onChange={(e) => setQuery(e.target.value)} placeholder="Nhập từ khóa hoặc chủ đề" /></label>
      <button className="btn">Tìm</button>
      {search && <button type="button" className="btn btn--quiet" onClick={() => { setSearch(''); setQuery('') }}>Xóa bộ lọc</button>}
    </form>
    </div>
    {search ? <section aria-label="Kết quả tìm kiếm">
      {found.loading ? <Loading>Đang tìm…</Loading> : found.error ? <Failure error={found.error} retry={found.reload} /> : found.data?.length ? <SourceLinks hits={found.data} /> : <p>Chưa tìm được đoạn phù hợp. Thử từ khóa khác.</p>}
    </section> : <section aria-label="Nguồn đã lưu" className="stack">
      {list.loading ? <Loading>Đang tải nguồn…</Loading> : list.error ? <Failure error={list.error} retry={list.reload} /> : <>
        {!list.data?.items.length && <Card><p>Chưa có nguồn ở trang này. Thêm ghi chú hoặc nhập file Markdown để bắt đầu.</p></Card>}
        {list.data?.items.map((s) => <Card key={s.id}><Link to={'/knowledge/' + s.id}><strong>{s.title}</strong></Link><p className="small muted">Bản {s.revision} · {new Date(s.updated_at).toLocaleDateString('vi-VN')}{s.track_id ? ' · ' + s.track_id : ' · Kiến thức chung'}</p><span className={'chip' + (s.reviewed === false ? ' chip--warn' : ' chip--ok')}>{s.reviewed === false ? 'Cần kiểm duyệt' : 'Sẵn sàng dùng với AI'}</span></Card>)}
        <div className="inline">{cursor && <button className="btn" onClick={() => setCursor('')}>Trang đầu</button>}{list.data?.next && <button className="btn" onClick={() => setCursor(list.data!.next!)}>Trang tiếp</button>}</div>
      </>}
    </section>}
    <hr />
    <LearningRecommendations />
  </Page>
}

export function KnowledgeSourceScreen() {
  const { id = '' } = useParams()
  const [params] = useSearchParams()
  const version = params.get('revision')
  const isNew = id === 'new'
  const navigate = useNavigate()
  const detail = useApi<KnowledgeDocument>(isNew ? null : `/knowledge/sources/${id}${version ? '/revisions/' + encodeURIComponent(version) : ''}`)
  const history = useApi<{ revision: number; title: string; created_at: number }[]>(isNew ? null : `/knowledge/sources/${id}/revisions`)
  const tracks = useApi<TrackSummary[]>('/tracks')
  const [title, setTitle] = useState('')
  const [body, setBody] = useState('')
  const [url, setUrl] = useState('')
  const [track, setTrack] = useState('')
  const [error, setError] = useState<string | null>(null)
  const [busy, setBusy] = useState(false)
  const [editing, setEditing] = useState(isNew)
  const [moderationReceipt, setModerationReceipt] = useState<string | null>(null), [sourceReviewed, setSourceReviewed] = useState(false)
  const fileRef = useRef<HTMLInputElement>(null)
  useTitle(isNew ? 'Thêm kiến thức' : detail.data?.title ?? 'Nguồn kiến thức')
  useEffect(() => {
    setError(null); setEditing(isNew)
    if (isNew) { setTitle(''); setBody(''); setUrl(''); setTrack('') }
    else if (detail.data && !detail.loading) {
      setTitle(detail.data.title); setBody(detail.data.body); setUrl(detail.data.url ?? ''); setTrack(detail.data.track_id ?? '')
    }
  }, [id, version, isNew, detail.data, detail.loading])
  async function save(e: FormEvent) {
    e.preventDefault(); if (moderationReceipt === null) { setError('Cần kiểm tra nội dung trước khi lưu.'); return }; setBusy(true); setError(null)
    try {
      const r = await api<KnowledgeDocument>('/knowledge/sources' + (isNew ? '' : '/' + id), { method: isNew ? 'POST' : 'PUT', body: { title, body, url, track_id: track || null, base_revision: detail.data?.revision, moderation_receipt: moderationReceipt } })
      if (isNew) navigate('/knowledge/' + r.id)
      else { detail.setData(r); history.reload(); setEditing(false) }
    } catch (e) { setError(errMsg(e)) } finally { setBusy(false) }
  }
  async function readFile(file?: File) {
    if (!file) return
    setError(null)
    if (!/\.(md|markdown|txt)$/i.test(file.name) || file.size > 240_000) { setError('Chọn file .md/.markdown/.txt, tối đa 240 KB và 60.000 ký tự.'); return }
    try {
      const text = (await file.text()).replace(/^\uFEFF/, '')
      if (text.length > 60_000 || text.includes('\u0000')) throw Error('Nội dung không phải văn bản hợp lệ hoặc vượt 60.000 ký tự.')
      setBody(text); if (!title.trim()) setTitle(file.name.replace(/\.[^.]+$/, '').slice(0, 200))
    } catch (e) { setError(errMsg(e)) }
    if (fileRef.current) fileRef.current.value = ''
  }
  async function remove() {
    if (!window.confirm('Xóa nguồn, toàn bộ phiên bản và chỉ mục tìm kiếm? Các lượt hỏi cũ vẫn giữ bản sao đoạn nguồn; có thể xóa riêng trong lịch sử.')) return
    setBusy(true); setError(null)
    try { await api('/knowledge/sources/' + id, { method: 'DELETE' }); navigate('/knowledge') }
    catch (e) { setError(errMsg(e)); setBusy(false) }
  }
  return <Page>
    <PageHeader title={isNew ? 'Thêm kiến thức' : detail.data?.title ?? 'Nguồn kiến thức'} actions={<Link className="btn btn--quiet" to="/knowledge">Về kho kiến thức</Link>} />
    {!isNew && detail.loading ? <Loading>Đang tải nguồn…</Loading> : !isNew && detail.error ? <Failure error={detail.error} retry={detail.reload} /> : editing ? <form className="stack" onSubmit={save}>
      <label className="field">Tiêu đề<input className="input" required maxLength={200} value={title} onChange={(e) => setTitle(e.target.value)} /></label>
      <label className="field">URL tham khảo (không bắt buộc)<input className="input" type="url" maxLength={2000} value={url} onChange={(e) => setUrl(e.target.value)} /></label>
      <p className="small muted">URL ghi nhận xuất xứ; hiện bạn cần dán nội dung hoặc nhập file. Chưa tự tải trang web hay PDF.</p>
      <label className="field">Liên kết lộ trình<select className="input" value={track} onChange={(e) => setTrack(e.target.value)}><option value="">Kiến thức chung</option>{tracks.data?.map((t) => <option key={t.id} value={t.id}>{t.name}</option>)}</select></label>
      <label className="field">Nhập file văn bản<input ref={fileRef} type="file" accept=".md,.markdown,.txt" onChange={(e) => readFile(e.target.files?.[0])} /></label>
      <label className="field">Nội dung (Markdown hoặc văn bản)<textarea className="input" rows={16} required maxLength={60000} value={body} onChange={(e) => setBody(e.target.value)} /></label>
      <p className="small muted">{body.length.toLocaleString('vi-VN')}/60.000 ký tự. Nội dung được lưu nguyên văn; định dạng Markdown hiển thị trong bản xem trước.</p>
      <KnowledgePreview title={title} body={body} />
      <ContentReview title={title} body={body} url={url || null} onChange={setModerationReceipt} />
      <div className="inline"><button className="btn btn--primary" disabled={busy || moderationReceipt === null}>{busy ? 'Đang lưu…' : 'Lưu nguồn'}</button>{!isNew && <button type="button" className="btn btn--quiet" disabled={busy} onClick={() => { setTitle(detail.data!.title); setBody(detail.data!.body); setUrl(detail.data!.url ?? ''); setTrack(detail.data!.track_id ?? ''); setEditing(false) }}>Hủy</button>}</div>
    </form> : detail.data && <>
      <p className="muted">Phiên bản {detail.data.revision}{version ? ' · Đang xem bản lưu lịch sử' : ''}</p>
      {detail.data.url && <p><a href={detail.data.url} target="_blank" rel="noreferrer">Mở URL nguồn</a></p>}
      <Markdown text={detail.data.body} />
      <div className="inline">{version ? <Link className="btn" to={'/knowledge/' + id}>Mở bản hiện tại</Link> : <button className="btn" onClick={() => setEditing(true)}>Sửa nguồn</button>}<button className="btn btn--quiet" disabled={busy} onClick={remove}>Xóa nguồn</button></div>
      <details><summary>Các phiên bản đã lưu (100 bản gần nhất)</summary>{history.error && <Failure error={history.error} retry={history.reload} />}<ul>{history.data?.map((r) => <li key={r.revision}><Link to={`/knowledge/${id}?revision=${r.revision}`}>Bản {r.revision} — {r.title}</Link></li>)}</ul></details>
      {!version && <SourceSafety key={`safety:${id}:${detail.data.revision}`} id={id} revision={detail.data.revision} title={detail.data.title} body={detail.data.body} url={detail.data.url} onReviewed={setSourceReviewed} />}
      {!version && sourceReviewed && <KnowledgeGraph key={`${id}:${detail.data.revision}`} sourceId={id} />}
    </>}
    {error && <Failure error={error} />}
  </Page>
}
