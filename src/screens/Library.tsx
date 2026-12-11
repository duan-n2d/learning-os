import { useEffect, useMemo, useState } from 'react'
import { Link, useNavigate, useParams, useSearchParams } from 'react-router'
import type { Article, ArticleSummary, TrackDetail } from '../../shared/types'
import { Card, Page, PageHeader } from '../components/Page'
import { Failure, InlineError, Loading, Markdown } from '../components/bits'
import { api, errMsg } from '../lib/api'
import { useApi, useTitle } from '../lib/hooks'
import { renderMarkdown } from '../lib/markdown'
import { ContentConnections } from '../components/LearningLinks'
import { ArticlePronunciation } from '../components/ArticlePronunciation'

const SOURCE: Record<ArticleSummary['source'], string> = { seed: '', upload: 'Bạn nhập', user: 'Bạn viết' }

// ---------------------------------------------------------------- list

export function LibraryScreen() {
  useTitle('Thư viện')
  const [params, setParams] = useSearchParams()
  const track = params.get('track') ?? ''
  const [q, setQ] = useState(params.get('q') ?? '')
  const [category, setCategory] = useState('')
  const [dq, setDq] = useState(q)
  useEffect(() => {
    const t = setTimeout(() => setDq(q.trim()), 300)
    return () => clearTimeout(t)
  }, [q])
  const { data, error, loading, reload } = useApi<ArticleSummary[]>(dq ? `/library?q=${encodeURIComponent(dq)}` : '/library')

  const tracks = useMemo(() => {
    const m = new Map<string, { id: string; name: string; count: number }>()
    for (const a of data ?? []) {
      const t = m.get(a.track_id) ?? { id: a.track_id, name: a.track_name, count: 0 }
      t.count++
      m.set(a.track_id, t)
    }
    return [...m.values()]
  }, [data])

  const trackItems = (data ?? []).filter((a) => !track || a.track_id === track)
  const categories = [...new Set(trackItems.map((a) => a.category || 'Khác'))].sort((a, b) => a.localeCompare(b, 'vi'))
  const shown = trackItems.filter((a) => !category || (a.category || 'Khác') === category)
  const total = shown.length
  const read = shown.filter((a) => a.read).length

  const groups = useMemo(() => {
    const byTrack = new Map<string, { name: string; cats: Map<string, ArticleSummary[]> }>()
    for (const a of shown) {
      const g = byTrack.get(a.track_id) ?? { name: a.track_name, cats: new Map() }
      const list = g.cats.get(a.category || 'Khác') ?? []
      list.push(a)
      g.cats.set(a.category || 'Khác', list)
      byTrack.set(a.track_id, g)
    }
    return [...byTrack.entries()]
  }, [shown])

  function pickTrack(id: string) {
    setCategory('')
    const next = new URLSearchParams(params)
    if (id) next.set('track', id)
    else next.delete('track')
    setParams(next, { replace: true })
  }

  const rail = (
    <>
      <Card>
        <div className="stat">
          <span className="stat__n">{total ? `${read}/${total}` : '0'}</span>
          <span className="stat__label">bài đã đọc{track || dq ? ' trong danh sách này' : ''}</span>
        </div>
        {total > 0 && (
          <div className="bar" style={{ marginTop: 'var(--s3)' }} role="progressbar" aria-label="Tiến độ đọc" aria-valuemin={0} aria-valuemax={100} aria-valuenow={Math.round((read / total) * 100)}>
            <span style={{ width: `${Math.round((read / total) * 100)}%` }} />
          </div>
        )}
      </Card>
      <Card>
        <h2 className="section-title" style={{ margin: 0 }}>
          Tài liệu của riêng bạn
        </h2>
        <p className="small muted" style={{ margin: 'var(--s2) 0 var(--s3)' }}>
          Nhập file Markdown, CSV, YAML hoặc dán văn bản. Bài bạn nhập hiện ở đây và xoá lại được.
        </p>
        <Link className="btn btn--wide" to="/uploads">
          Nhập nội dung
        </Link>
      </Card>
    </>
  )

  return (
    <Page rail={rail}>
      <PageHeader title="Thư viện" sub="Bài đọc về ngữ pháp, từ vựng, khái niệm và chiến lược thi" actions={<Link className="btn" to="/knowledge">Kho kiến thức cá nhân</Link>} />
      <div className="workspace-tools">
      <div className="lib-tools">
        <label className="field lib-tools__q">
          <span className="visually-hidden">Tìm bài đọc</span>
          <input className="input" type="search" value={q} onChange={(e) => setQ(e.target.value)} placeholder="Tìm trong tiêu đề và nội dung, ví dụ: passé composé" />
        </label>
      </div>
      {tracks.length > 1 && (
        <div className="chips" role="group" aria-label="Lọc theo lộ trình">
          <button type="button" className={'chip-btn' + (!track ? ' chip-btn--on' : '')} onClick={() => pickTrack('')} aria-pressed={!track}>
            Tất cả
          </button>
          {tracks.map((t) => (
            <button key={t.id} type="button" className={'chip-btn' + (track === t.id ? ' chip-btn--on' : '')} onClick={() => pickTrack(t.id)} aria-pressed={track === t.id}>
              {t.name} ({t.count})
            </button>
          ))}
        </div>
      )}
      {categories.length > 1 && <div className="chips" role="group" aria-label="Lọc theo danh mục">
        <button type="button" className={'chip-btn' + (!category ? ' chip-btn--on' : '')} onClick={() => setCategory('')} aria-pressed={!category}>Mọi danh mục</button>
        {categories.map((name) => <button key={name} type="button" className={'chip-btn' + (category === name ? ' chip-btn--on' : '')} onClick={() => setCategory(name)} aria-pressed={category === name}>{name}</button>)}
      </div>}
      </div>
      {loading && !data && <Loading>Đang mở thư viện…</Loading>}
      {error && <Failure error={error} retry={reload} />}
      {data && shown.length === 0 && (
        <Card>
          <p className="muted">
            {dq ? `Không có bài nào khớp "${dq}". Thử từ khoá ngắn hơn.` : category || track ? 'Không có bài trong bộ lọc này. Chọn danh mục hoặc lộ trình khác.' : 'Thư viện chưa có bài nào. Nhập tài liệu của bạn ở trang Nhập nội dung.'}
          </p>
        </Card>
      )}
      {groups.map(([id, g]) => (
        <section key={id} aria-labelledby={`lib-${id}`}>
          <h2 className="section-title" id={`lib-${id}`}>
            {g.name}
          </h2>
          {[...g.cats.entries()].map(([cat, list]) => (
            <div key={cat} className="lib-cat">
              <h3 className="lib-cat__title">{cat}</h3>
              <ul className="track-list">
                {list.map((a) => (
                  <li key={a.id} className="article-row">
                    <div>
                      <Link className="track-row__name" to={`/library/${a.id}`}>
                        {a.title}
                      </Link>
                      {a.summary && <div className="track-row__meta">{a.summary}</div>}
                    </div>
                    <div className="article-row__end">
                      {a.level && <span className="chip">{a.level}</span>}
                      {SOURCE[a.source] && <span className="chip">{SOURCE[a.source]}</span>}
                      {a.read ? <span className="chip chip--ok">Đã đọc</span> : a.minutes ? <span className="track-row__meta">{a.minutes} phút</span> : null}
                    </div>
                  </li>
                ))}
              </ul>
            </div>
          ))}
        </section>
      ))}
    </Page>
  )
}

// ---------------------------------------------------------------- one article

export function ArticleScreen() {
  const { track = '', slug = '' } = useParams()
  const id = `${track}/${slug}`
  const { data: a, error, loading, reload } = useApi<Article>(`/library/${id}`)
  const nav = useNavigate()
  useTitle(a?.title ?? 'Thư viện')
  const [err, setErr] = useState<string | null>(null)
  const [selectedSpeech, setSelectedSpeech] = useState('')
  const articleBody = useMemo(() => a?.body.replace(/^\s*# [^\n]+\r?\n+/, '').replace(/^# /gm, '## ') ?? '', [a])
  const headings = useMemo(() => renderMarkdown(articleBody, false).headings, [articleBody])

  useEffect(() => {
    window.scrollTo(0, 0)
    setSelectedSpeech('')
  }, [id])

  function captureArticleSelection(event: React.SyntheticEvent<HTMLElement>) {
    const selection = window.getSelection()
    const body = event.currentTarget.querySelector('.prose--article')
    if (!selection || selection.isCollapsed || !selection.rangeCount || !body?.contains(selection.getRangeAt(0).commonAncestorContainer)) return
    setSelectedSpeech(selection.toString().replace(/\s+/g, ' ').trim().slice(0, 180))
  }

  if (loading && !a) {
    return (
      <Page>
        <Loading>Đang mở bài đọc…</Loading>
      </Page>
    )
  }
  if (error || !a) {
    return (
      <Page>
        <Failure error={error ?? 'Không mở được bài này.'} retry={reload} retryLabel="Tải lại" />
        <p style={{ marginTop: 'var(--s4)' }}>
          <Link to="/library">Về Thư viện</Link>
        </p>
      </Page>
    )
  }

  async function toggleRead() {
    setErr(null)
    try {
      await api(`/library/${id}/read`, { method: 'PUT', body: { read: !a!.read } })
      reload()
    } catch (e) {
      setErr(errMsg(e))
    }
  }
  async function remove() {
    if (!window.confirm(`Xoá bài "${a!.title}"? Việc này không hoàn tác được.`)) return
    try {
      await api(`/library/${id}`, { method: 'DELETE' })
      nav('/library')
    } catch (e) {
      setErr(errMsg(e))
    }
  }

  const rail = (
    <>
      <Card>
        <h2 className="section-title" style={{ margin: 0 }}>
          Bài này
        </h2>
        <dl className="facts">
          <dt>Lộ trình</dt>
          <dd>
            <Link to={`/tracks/${a.track_id}`}>{a.track_name}</Link>
          </dd>
          {a.category && (
            <>
              <dt>Nhóm</dt>
              <dd>{a.category}</dd>
            </>
          )}
          {a.level && (
            <>
              <dt>Mức</dt>
              <dd>{a.level}</dd>
            </>
          )}
          {a.minutes && (
            <>
              <dt>Thời gian đọc</dt>
              <dd>khoảng {a.minutes} phút</dd>
            </>
          )}
        </dl>
        <div className="stack" style={{ marginTop: 'var(--s3)' }}>
          <button type="button" className={'btn btn--wide' + (a.read ? '' : ' btn--primary')} onClick={toggleRead}>
            {a.read ? 'Đánh dấu chưa đọc' : 'Đánh dấu đã đọc'}
          </button>
          <InlineError error={err} />
        </div>
      </Card>
      {headings.length > 2 && (
        <Card>
          <h2 className="section-title" style={{ margin: 0 }}>
            Trong bài
          </h2>
          <ul className="toc-mini">
            {headings.map((h) => (
              <li key={h.id} className={h.level === 3 ? 'toc-mini__sub' : ''}>
                <a href={`#${h.id}`}>{h.text}</a>
              </li>
            ))}
          </ul>
        </Card>
      )}
      {a.concepts.length > 0 && (
        <Card>
          <h2 className="section-title" style={{ margin: 0 }}>Khái niệm</h2>
          <div className="concept-tags">
            {a.concepts.map((concept) => (
              <Link className="chip" to={`/concepts/${concept.id}`} key={concept.id}>
                {concept.title}
              </Link>
            ))}
          </div>
        </Card>
      )}
      <MakeCards article={a} />
      {a.source !== 'seed' && (
        <Card>
          <button type="button" className="btn btn--danger" onClick={remove}>
            Xoá bài này
          </button>
        </Card>
      )}
    </>
  )

  return (
    <Page rail={rail}>
      <PageHeader title={a.title} sub={<Link to="/library">Thư viện</Link>} />
      {a.summary && <p className="lead muted article-lead">{a.summary}</p>}
      <article className="article" onMouseUp={captureArticleSelection} onKeyUp={captureArticleSelection}>
        <ArticlePronunciation key={a.id} articleId={a.id} trackId={a.track_id} selection={selectedSpeech} />
        <Markdown text={articleBody} className="prose prose--article" breaks={false} />
      </article>
      <ContentConnections key={a.id} type="article" id={a.id} />
      <nav className="article-nav" aria-label="Bài trước và bài sau">
        {a.prev ? (
          <Link to={`/library/${a.prev.id}`}>
            <span className="small muted">Bài trước</span>
            <br />
            {a.prev.title}
          </Link>
        ) : (
          <span />
        )}
        {a.next && (
          <Link to={`/library/${a.next.id}`} className="article-nav__next">
            <span className="small muted">Bài sau</span>
            <br />
            {a.next.title}
          </Link>
        )}
      </nav>
    </Page>
  )
}

function MakeCards({ article }: { article: Article }) {
  const [open, setOpen] = useState(false)
  const detail = useApi<TrackDetail>(open ? `/tracks/${article.track_id}` : null)
  const [deck, setDeck] = useState('')
  const [count, setCount] = useState(10)
  const [busy, setBusy] = useState(false)
  const [msg, setMsg] = useState<{ ok: boolean; text: string } | null>(null)
  const decks = detail.data?.decks ?? []
  const deckId = deck || decks[0]?.id || ''

  async function go() {
    setBusy(true)
    setMsg(null)
    try {
      const r = await api<{ added: number }>('/ai/cards', { body: { deck_id: deckId, topic: article.title, notes: article.body.slice(0, 6000), count } })
      setMsg({ ok: true, text: `Đã thêm ${r.added} thẻ vào bộ "${decks.find((d) => d.id === deckId)?.name ?? ''}".` })
    } catch (e) {
      setMsg({ ok: false, text: `Chưa tạo được thẻ: ${errMsg(e)}` })
    } finally {
      setBusy(false)
    }
  }

  return (
    <Card>
      <h2 className="section-title" style={{ margin: 0 }}>
        Học bài này bằng thẻ
      </h2>
      {!open ? (
        <>
          <p className="small muted" style={{ margin: 'var(--s2) 0 var(--s3)' }}>
            AI đọc bài và tạo thẻ ghi nhớ từ những ý chính.
          </p>
          <button type="button" className="btn btn--wide" onClick={() => setOpen(true)}>
            Tạo thẻ từ bài này
          </button>
        </>
      ) : (
        <div className="stack" style={{ marginTop: 'var(--s3)' }}>
          {detail.loading && <p className="small muted">Đang lấy các bộ thẻ…</p>}
          {detail.data && decks.length === 0 && <p className="small muted">Lộ trình này chưa có bộ thẻ. Tạo một bộ trong trang lộ trình trước.</p>}
          {decks.length > 0 && (
            <>
              <label className="field">
                <span>Thêm vào bộ</span>
                <select className="select" value={deckId} onChange={(e) => setDeck(e.target.value)}>
                  {decks.map((d) => (
                    <option key={d.id} value={d.id}>
                      {d.name}
                    </option>
                  ))}
                </select>
              </label>
              <label className="field">
                <span>Số thẻ</span>
                <input className="input" type="number" min={1} max={20} value={count} onChange={(e) => setCount(Number(e.target.value))} />
              </label>
              <button type="button" className="btn btn--primary" onClick={go} disabled={busy}>
                {busy ? 'AI đang soạn thẻ… (khoảng 30 giây)' : `Soạn ${count} thẻ`}
              </button>
            </>
          )}
          {msg && (
            <p className={msg.ok ? 'small' : 'small red'} role="status">
              {msg.text}
            </p>
          )}
        </div>
      )}
    </Card>
  )
}
