import { useState, type FormEvent } from 'react'
import { Link, useParams } from 'react-router'
import type { Card, Track } from '../../shared/types'
import { Page, Row } from '../components/Page'
import { Failure, InlineError, Loading } from '../components/bits'
import { api, errMsg } from '../lib/api'
import { useApi, useTitle } from '../lib/hooks'
import { contentLang, dayMonth, firstLine } from '../lib/format'

interface DeckView {
  deck: { id: string; track_id: string; name: string; description: string }
  track: Track
  cards: Card[]
}

type Draft = { front: string; back: string; reading: string; han_viet: string; example: string }
const empty: Draft = { front: '', back: '', reading: '', han_viet: '', example: '' }

export function DeckScreen() {
  const { id = '' } = useParams()
  const { data, error, loading, reload } = useApi<DeckView>(`/decks/${id}`)
  useTitle(data?.deck.name ?? 'Bộ thẻ')
  const [editing, setEditing] = useState<string | 'new' | null>(null)
  const [q, setQ] = useState('')

  if (loading && !data) {
    return (
      <Page>
        <Loading>Đang mở bộ thẻ…</Loading>
      </Page>
    )
  }
  if (error || !data) {
    return (
      <Page>
        <Failure error={error ?? 'Không mở được bộ thẻ.'} retry={reload} />
      </Page>
    )
  }
  const { deck, track, cards } = data
  const lang = contentLang(track.lang)
  const isZh = !!track.lang?.startsWith('zh')
  const shown = q.trim() ? cards.filter((c) => (c.front + ' ' + c.back + ' ' + (c.reading ?? '')).toLowerCase().includes(q.trim().toLowerCase())) : cards
  const now = Date.now()

  return (
    <Page>
      <Row m={<Link to={`/tracks/${track.id}`}>{track.name}</Link>}>
        <div className="stack measure">
          <h1>{deck.name}</h1>
          {deck.description && <p className="muted">{deck.description}</p>}
          <div className="inline">
            {cards.length > 0 && (
              <Link className="btn btn--primary" to={`/review?deck=${encodeURIComponent(deck.id)}`}>
                Ôn bộ này
              </Link>
            )}
            <button type="button" className="btn" onClick={() => setEditing('new')}>
              Thêm thẻ
            </button>
          </div>
        </div>
      </Row>

      {editing === 'new' && (
        <Row gap m="thẻ mới">
          <CardForm
            deckId={deck.id}
            isZh={isZh}
            initial={empty}
            onDone={() => {
              setEditing(null)
              reload()
            }}
            onCancel={() => setEditing(null)}
          />
        </Row>
      )}

      {cards.length === 0 ? (
        <Row gap>
          <p className="measure">Bộ này chưa có thẻ nào. Bấm Thêm thẻ, hoặc nhờ AI soạn ở trang track.</p>
        </Row>
      ) : (
        <Row gap m={<span>{cards.length} thẻ</span>}>
          <label className="field">
            <span className="visually-hidden">Tìm trong bộ thẻ</span>
            <input className="input" type="search" placeholder="Tìm từ, nghĩa, phiên âm" value={q} onChange={(e) => setQ(e.target.value)} />
          </label>
        </Row>
      )}

      <ul className="deck-list">
        {shown.map((c) => (
          <Row
            as="li"
            key={c.id}
            m={c.suspended ? 'tạm ẩn' : c.due == null ? 'chưa học' : c.due <= now ? 'đến hạn' : `ôn ${dayMonth(new Date(c.due))}`}
            className="deck-item"
          >
            {editing === c.id ? (
              <CardForm
                deckId={deck.id}
                cardId={c.id}
                isZh={isZh}
                initial={{ front: c.front, back: c.back, reading: c.reading ?? '', han_viet: c.han_viet ?? '', example: c.example ?? '' }}
                onDone={() => {
                  setEditing(null)
                  reload()
                }}
                onCancel={() => setEditing(null)}
              />
            ) : (
              <div className="deck-item__body">
                <p>
                  <span className="deck-item__front" lang={lang}>
                    {c.front}
                  </span>
                  {c.reading && (
                    <span className="muted ui" lang={isZh ? 'zh-Latn-pinyin' : `${lang ?? 'und'}-fonipa`}>
                      {' '}
                      {c.reading}
                    </span>
                  )}
                </p>
                <p className="ui">{firstLine(c.back, 140)}</p>
                <div className="inline small">
                  <button type="button" className="btn btn--quiet" onClick={() => setEditing(c.id)}>
                    Sửa thẻ
                  </button>
                  <CardActions card={c} onDone={reload} />
                </div>
              </div>
            )}
          </Row>
        ))}
      </ul>
      {q && shown.length === 0 && (
        <Row>
          <p className="muted">Không có thẻ nào khớp “{q}”.</p>
        </Row>
      )}
    </Page>
  )
}

function CardActions({ card, onDone }: { card: Card; onDone: () => void }) {
  const [err, setErr] = useState<string | null>(null)
  async function run(fn: () => Promise<unknown>) {
    setErr(null)
    try {
      await fn()
      onDone()
    } catch (e) {
      setErr(errMsg(e))
    }
  }
  return (
    <>
      {card.state != null && (
        <button type="button" className="btn btn--quiet" onClick={() => run(() => api(`/cards/${card.id}/reset`, { body: {} }))}>
          Học lại từ đầu
        </button>
      )}
      <button
        type="button"
        className="btn btn--danger"
        onClick={() => {
          if (window.confirm(`Xoá thẻ “${card.front}”? Lịch sử ôn của thẻ cũng mất.`)) void run(() => api(`/cards/${card.id}`, { method: 'DELETE' }))
        }}
      >
        Xoá thẻ
      </button>
      <InlineError error={err} />
    </>
  )
}

function CardForm({
  deckId,
  cardId,
  isZh,
  initial,
  onDone,
  onCancel,
}: {
  deckId: string
  cardId?: string
  isZh: boolean
  initial: Draft
  onDone: () => void
  onCancel: () => void
}) {
  const [d, setD] = useState<Draft>(initial)
  const [busy, setBusy] = useState(false)
  const [err, setErr] = useState<string | null>(null)
  const set = (k: keyof Draft) => (e: { target: { value: string } }) => setD({ ...d, [k]: e.target.value })

  async function submit(e: FormEvent) {
    e.preventDefault()
    setBusy(true)
    setErr(null)
    const payload = {
      front: d.front,
      back: d.back,
      reading: d.reading || null,
      han_viet: d.han_viet || null,
      example: d.example || null,
    }
    try {
      if (cardId) await api(`/cards/${cardId}`, { method: 'PUT', body: payload })
      else await api('/cards', { body: { ...payload, deck_id: deckId } })
      onDone()
    } catch (e2) {
      setErr(errMsg(e2))
      setBusy(false)
    }
  }

  return (
    <form className="stack measure" onSubmit={submit}>
      <label className="field">
        <span>Mặt trước</span>
        <input className="input" value={d.front} onChange={set('front')} required autoFocus />
      </label>
      <label className="field">
        <span>Mặt sau (nghĩa, giải thích)</span>
        <textarea className="textarea" rows={3} value={d.back} onChange={set('back')} required />
      </label>
      <label className="field">
        <span>{isZh ? 'Pinyin' : 'Phiên âm IPA'}</span>
        <input className="input" value={d.reading} onChange={set('reading')} placeholder={isZh ? 'xièxie' : '/ˈæn.əl.aɪz/'} />
      </label>
      {isZh && (
        <label className="field">
          <span>Âm Hán Việt</span>
          <input className="input" value={d.han_viet} onChange={set('han_viet')} placeholder="tạ tạ" />
        </label>
      )}
      <label className="field">
        <span>Câu ví dụ</span>
        <input className="input" value={d.example} onChange={set('example')} />
      </label>
      <InlineError error={err} />
      <div className="inline">
        <button className="btn btn--primary" type="submit" disabled={busy}>
          {busy ? 'Đang lưu thẻ…' : cardId ? 'Lưu thẻ' : 'Thêm thẻ'}
        </button>
        <button className="btn btn--quiet" type="button" onClick={onCancel}>
          Thôi
        </button>
      </div>
    </form>
  )
}
