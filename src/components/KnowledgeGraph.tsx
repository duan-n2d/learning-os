import { useEffect, useState } from 'react'
import { Link } from 'react-router'
import type { LinkProposal, LinkConcept, LearningHit } from '../../shared/learning'
import type { ConceptSummary } from '../../shared/types'
import { useApi } from '../lib/hooks'
import { api, errMsg } from '../lib/api'
import { Failure, Loading } from './bits'
import { LearningLinks } from './LearningLinks'

interface GraphState { revision: number; proposal: LinkProposal | null; links: { concept_id: string; title: string; quote: string; role: string }[] }
const roleNames: Record<LinkConcept['role'], string> = { explains: 'Giải thích', practices: 'Thực hành', assesses: 'Kiểm tra', related: 'Liên quan' }

export function KnowledgeGraph({ sourceId }: { sourceId: string }) {
  const path = '/knowledge/sources/' + sourceId
  const state = useApi<GraphState>(path + '/links')
  const related = useApi<LearningHit[]>(path + '/related')
  const catalog = useApi<ConceptSummary[]>('/concepts')
  const config = useApi<{ local_configured: boolean }>('/brain/status')
  const [mode, setMode] = useState<'cloud' | 'local'>('cloud')
  const [consent, setConsent] = useState(false)
  const [error, setError] = useState<string | null>(null), [busy, setBusy] = useState(false)
  const [selected, setSelected] = useState<Record<number, { checked: boolean; concept_id: string; role: LinkConcept['role']; title: string; aliases: string }>>({})
  const [edges, setEdges] = useState<number[]>([])
  const proposal = state.data?.proposal
  useEffect(() => {
    setSelected(Object.fromEntries((proposal?.draft?.concepts ?? []).map((c, index) => [index, { checked: true, concept_id: c.id, role: c.role, title: c.title, aliases: c.aliases.join(', ') }])))
    setEdges([])
  }, [proposal?.draft])
  useEffect(() => {
    if (proposal?.state !== 'analyzing') return
    const timer = setInterval(state.reload, 3000)
    return () => clearInterval(timer)
  }, [proposal?.state, state.reload])
  async function analyze() {
    setBusy(true); setError(null)
    try {
      const p = await api<LinkProposal>(path + '/links/analyze', { body: { mode, confirm_cloud: consent, retry: proposal?.state === 'rejected' } })
      state.setData((s) => s ? { ...s, proposal: p } : s)
    } catch (e) { setError(errMsg(e)); state.reload() } finally { setBusy(false) }
  }
  async function approve() {
    setBusy(true); setError(null)
    try {
      const picked = Object.entries(selected).filter(([, s]) => s.checked).map(([index, s]) => ({ index: Number(index), concept_id: s.concept_id, role: s.role, title: s.title, aliases: s.aliases.split(',').map((s) => s.trim()).filter(Boolean) }))
      const approvedEdges = edges.filter((i) => { const edge = proposal!.draft!.edges[i]; return selected[edge.from]?.checked && selected[edge.to]?.checked })
      await api(path + '/links/approve', { body: { revision: state.data!.revision, selected: picked, edges: approvedEdges } })
      state.reload(); related.reload()
    } catch (e) { setError(errMsg(e)) } finally { setBusy(false) }
  }
  async function revoke() {
    if (!window.confirm('Gỡ các liên kết của phiên bản này? Nội dung nguồn, bài học và lịch ôn vẫn được giữ.')) return
    setBusy(true); setError(null)
    try { await api(path + '/links', { method: 'DELETE' }); state.reload(); related.reload() }
    catch (e) { setError(errMsg(e)) } finally { setBusy(false) }
  }
  return <section className="card stack" aria-label="Liên kết kiến thức">
    <h2>Liên kết kiến thức</h2>
    <p>AI đề xuất concept và quan hệ có dẫn chứng. Bạn sửa lựa chọn rồi duyệt trước khi dùng chúng để tìm bài học và nguồn ôn tập.</p>
    <p className="small muted">Chỉ phân tích khi bạn yêu cầu, dùng lại đề xuất của cùng phiên bản. Sửa nguồn cần duyệt lại liên kết.</p>
    {state.loading && !state.data && <Loading>Đang tải liên kết…</Loading>}
    {state.error && <Failure error={state.error} retry={state.reload} />}
    {proposal?.state === 'approved' && <p role="status">Đã áp dụng các liên kết bạn duyệt cho bản {state.data?.revision}.</p>}
    {state.data?.links.map((l) => <div key={l.concept_id}><Link to={'/concepts/' + l.concept_id}><strong>{l.title}</strong></Link><span className="small muted"> · {roleNames[l.role as LinkConcept['role']] ?? l.role}</span><blockquote>{l.quote}</blockquote></div>)}
    {(!proposal || ['failed', 'rejected'].includes(proposal.state)) && <div className="stack">
      <label className="field">Phân tích bằng<select className="input" value={mode} onChange={(e) => setMode(e.target.value as 'local' | 'cloud')}><option value="cloud">AI cloud đã cấu hình</option><option value="local" disabled={!config.data?.local_configured}>LLM local{!config.data?.local_configured ? ' — chưa cấu hình' : ''}</option></select></label>
      {mode === 'cloud' ? <label className="inline"><input type="checkbox" checked={consent} onChange={(e) => setConsent(e.target.checked)} />Tôi đồng ý gửi tiêu đề và tối đa 6 đoạn đầu của nguồn tới AI cloud để đề xuất liên kết.</label> : <p className="small muted">Chỉ gọi model local đã cấu hình, không chuyển sang cloud.</p>}
      <button className="btn" disabled={busy || !state.data || (mode === 'cloud' && !consent)} onClick={analyze}>{busy ? 'Đang phân tích…' : 'Đề xuất liên kết bằng AI'}</button>
    </div>}
    {proposal?.state === 'analyzing' && <p role="status">Đang phân tích nguồn. Bạn có thể quay lại sau; nếu bị gián đoạn quá 90 giây, <button className="btn btn--quiet" disabled={busy} onClick={analyze}>thử tiếp phân tích</button>.</p>}
    {proposal?.error && <p className="red">{proposal.error}</p>}
    {proposal?.state === 'ready' && proposal.draft && <div className="stack">
      <p role="status">Đề xuất chưa được áp dụng. Đã xem {proposal.draft.analyzed_chunks}/{proposal.draft.total_chunks} đoạn; nhà cung cấp: {proposal.provider}. Dẫn chứng nguyên văn không bảo đảm AI phân loại đúng.</p>
      {proposal.draft.concepts.length === 0 && <p>Không có concept đủ dẫn chứng trong phần đã phân tích.</p>}
      {proposal.draft.concepts.map((c, i) => <article className="card stack" key={i}>
        <label className="inline"><input type="checkbox" checked={selected[i]?.checked ?? false} onChange={(e) => setSelected((s) => ({ ...s, [i]: { ...s[i], checked: e.target.checked } }))} />{c.title}{c.is_new ? ' · concept mới' : ' · concept có sẵn'}</label>
        <label className="field">Concept {i + 1}<select className="input" value={selected[i]?.concept_id ?? c.id} onChange={(e) => setSelected((s) => ({ ...s, [i]: { ...s[i], concept_id: e.target.value } }))}><option value={c.id}>{c.title}{c.is_new ? ' (tạo mới nếu duyệt)' : ''}</option>{catalog.data?.filter((x) => x.id !== c.id).map((x) => <option key={x.id} value={x.id}>{x.title} · {x.id}</option>)}</select></label>
        <label className="field">Vai trò {i + 1}<select className="input" value={selected[i]?.role ?? c.role} onChange={(e) => setSelected((s) => ({ ...s, [i]: { ...s[i], role: e.target.value as LinkConcept['role'] } }))}>{Object.entries(roleNames).map(([role, name]) => <option key={role} value={role}>{name}</option>)}</select></label>
        {c.is_new && selected[i]?.concept_id === c.id && <><label className="field">Tên concept mới {i + 1}<input className="input" maxLength={100} value={selected[i]?.title ?? c.title} onChange={(e) => setSelected((s) => ({ ...s, [i]: { ...s[i], title: e.target.value } }))} /></label><label className="field">Tên khác {i + 1} (tối đa 5, cách nhau bằng dấu phẩy)<input className="input" value={selected[i]?.aliases ?? ''} onChange={(e) => setSelected((s) => ({ ...s, [i]: { ...s[i], aliases: e.target.value } }))} /></label></>}
        {!!c.summary && <p>{c.summary}</p>}
        {!!c.aliases.length && <p className="small muted">Tên khác: {c.aliases.join(', ')}</p>}
        <blockquote style={{ overflowWrap: 'anywhere' }}>{c.quote}</blockquote><p className="small muted">Đoạn {c.position + 1}</p>
      </article>)}
      {proposal.draft.edges.map((edge, i) => <label className="inline" key={i}><input type="checkbox" checked={edges.includes(i)} disabled={!selected[edge.from]?.checked || !selected[edge.to]?.checked} onChange={(e) => setEdges((s) => e.target.checked ? [...s, i] : s.filter((x) => x !== i))} />{proposal.draft!.concepts[edge.from].title} — {edge.type === 'prerequisite' ? 'cần biết trước' : 'liên quan'} → {proposal.draft!.concepts[edge.to].title}</label>)}
      <button className="btn btn--primary" disabled={busy} onClick={approve}>Áp dụng các liên kết đã chọn</button>
    </div>}
    {!!proposal && proposal.state !== 'rejected' && proposal.state !== 'analyzing' && <button className="btn btn--quiet" disabled={busy} onClick={revoke}>{proposal.state === 'approved' ? 'Gỡ các liên kết đã duyệt' : 'Bỏ đề xuất'}</button>}
    {error && <Failure error={error} />}
    <h3>Bài và nguồn liên quan</h3>
    {related.error ? <Failure error={related.error} retry={related.reload} /> : related.data?.length ? <LearningLinks hits={related.data} /> : <p className="muted">Chưa có nguồn nối qua concept đã duyệt. Không tự suy đoán liên kết.</p>}
  </section>
}
