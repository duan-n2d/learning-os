import { useEffect, useMemo, useRef, useState } from 'react'
import { useNavigate } from 'react-router'
import type { ArticleSummary, LearnSummary, TrackSummary } from '../../shared/types'
import { api } from '../lib/api'

interface Item {
  key: string
  title: string
  sub: string
  kind: string
  to: string
  hay: string
}

const PAGES: Item[] = [
  ['Hôm nay', '/'],
  ['Lộ trình', '/tracks'],
  ['Bài học từng bước', '/learn'],
  ['Thư viện', '/library'],
  ['Kho kiến thức cá nhân', '/knowledge'],
  ['5 từ mới', '/words'],
  ['Hỏi AI (chat)', '/chat'],
  ['Ôn tập thẻ', '/review'],
  ['Ghi chú', '/notes'],
  ['Bài ngắn và thi thử', '/tests'],
  ['Nhìn lại tuần', '/week'],
  ['Nhập nội dung', '/uploads'],
  ['Cài đặt', '/settings'],
].map(([title, to]) => ({ key: 'p' + to, title, sub: '', kind: 'Trang', to, hay: norm(title) }))

function norm(s: string) {
  return s
    .normalize('NFD')
    .replace(/[̀-ͯ]/g, '')
    .replace(/đ/gi, 'd')
    .toLowerCase()
}

/** Ctrl K (or "/" outside inputs): jump to any page, track, step lesson or library article. */
export function Palette() {
  const [open, setOpen] = useState(false)
  const [q, setQ] = useState('')
  const [items, setItems] = useState<Item[] | null>(null)
  const [sel, setSel] = useState(0)
  const navigate = useNavigate()
  const input = useRef<HTMLInputElement>(null)

  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'k') {
        e.preventDefault()
        setOpen((o) => !o)
      } else if (e.key === 'Escape') setOpen(false)
    }
    const onOpen = () => setOpen(true)
    window.addEventListener('keydown', onKey)
    window.addEventListener('open-palette', onOpen)
    return () => {
      window.removeEventListener('keydown', onKey)
      window.removeEventListener('open-palette', onOpen)
    }
  }, [])

  useEffect(() => {
    if (!open) return
    setQ('')
    setSel(0)
    setTimeout(() => input.current?.focus(), 0)
    if (items) return
    Promise.all([api<TrackSummary[]>('/tracks'), api<LearnSummary[]>('/learn'), api<ArticleSummary[]>('/library')])
      .then(([tracks, learn, lib]) => {
        const out: Item[] = [
          ...tracks.map((t) => ({ key: 't' + t.id, title: t.name, sub: 'Lộ trình', kind: 'Khoá', to: `/tracks/${t.id}`, hay: norm(t.name + ' ' + t.description) })),
          ...learn.map((l) => ({ key: 'l' + l.id, title: l.title, sub: `${l.track_name} · ${l.chapter}`, kind: 'Bài học', to: `/learn/${l.id}`, hay: norm(`${l.title} ${l.summary} ${l.chapter} ${l.track_name}`) })),
          ...lib.map((a) => ({ key: 'a' + a.id, title: a.title, sub: `${a.track_name} · ${a.category}`, kind: 'Bài đọc', to: `/library/${a.id}`, hay: norm(`${a.title} ${a.summary} ${a.category} ${a.tags.join(' ')}`) })),
        ]
        setItems(out)
      })
      .catch(() => setItems([]))
  }, [open]) // eslint-disable-line react-hooks/exhaustive-deps

  const results = useMemo(() => {
    const all = [...PAGES, ...(items ?? [])]
    const terms = norm(q).split(/\s+/).filter(Boolean)
    if (!terms.length) return all.slice(0, 12)
    return all
      .filter((it) => terms.every((t) => it.hay.includes(t)))
      .sort((a, b) => Number(norm(b.title).startsWith(terms[0])) - Number(norm(a.title).startsWith(terms[0])))
      .slice(0, 30)
  }, [q, items])

  if (!open) return null

  function go(it: Item | undefined) {
    if (!it) return
    setOpen(false)
    navigate(it.to)
  }

  return (
    <div className="palette" role="dialog" aria-modal="true" aria-label="Tìm nhanh" onMouseDown={(e) => e.target === e.currentTarget && setOpen(false)}>
      <div className="palette__box">
        <input
          ref={input}
          className="palette__input"
          placeholder="Tìm trang, khoá, bài học, bài đọc…"
          value={q}
          onChange={(e) => {
            setQ(e.target.value)
            setSel(0)
          }}
          onKeyDown={(e) => {
            if (e.key === 'ArrowDown') {
              e.preventDefault()
              setSel((s) => Math.min(results.length - 1, s + 1))
            } else if (e.key === 'ArrowUp') {
              e.preventDefault()
              setSel((s) => Math.max(0, s - 1))
            } else if (e.key === 'Enter') go(results[sel])
          }}
        />
        {results.length === 0 ? (
          <p className="palette__empty">{items ? 'Không có kết quả.' : 'Đang tải…'}</p>
        ) : (
          <ul className="palette__list">
            {results.map((it, i) => (
              <li key={it.key}>
                <button type="button" className={'palette__item' + (i === sel ? ' palette__item--on' : '')} onMouseEnter={() => setSel(i)} onClick={() => go(it)}>
                  <span>
                    {it.title}
                    {it.sub && <span className="small muted"> · {it.sub}</span>}
                  </span>
                  <span className="palette__kind">{it.kind}</span>
                </button>
              </li>
            ))}
          </ul>
        )}
      </div>
    </div>
  )
}
