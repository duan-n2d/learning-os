import { useCallback, useEffect, useRef, useState } from 'react'
import { Link, useSearchParams } from 'react-router'
import type { ReviewCard, TrackSummary } from '../../shared/types'
import { Page, Row } from '../components/Page'
import { Failure, HanBoxes, InlineError, Loading, Markdown, SpeakBtn, speak, spoken, ChunkNotes } from '../components/bits'
import { api, errMsg } from '../lib/api'
import { useApi, useTitle } from '../lib/hooks'
import { contentLang, isAllHan, untilText } from '../lib/format'
import { LearningRecommendations } from '../components/LearningLinks'

interface Queue {
  cards: ReviewCard[]
  due_total: number
  new_left: number
}

type Rating = 1 | 2 | 3 | 4
const RATINGS: { r: Rating; label: string }[] = [
  { r: 1, label: 'Quên mất' },
  { r: 2, label: 'Nhớ lờ mờ' },
  { r: 3, label: 'Nhớ ra' },
  { r: 4, label: 'Thuộc rồi' },
]

export function ReviewScreen() {
  const [params, setParams] = useSearchParams()
  const track = params.get('track') ?? ''
  const deck = params.get('deck') ?? ''
  const extra = params.get('extra_new') ?? ''
  const qs = new URLSearchParams()
  if (track) qs.set('track', track)
  if (deck) qs.set('deck', deck)
  if (extra) qs.set('extra_new', extra)
  const { data, error, loading, reload } = useApi<Queue>(`/review/queue?${qs}`)
  const tracks = useApi<TrackSummary[]>('/tracks')

  const [queue, setQueue] = useState<ReviewCard[]>([])
  const [flipped, setFlipped] = useState(false)
  const [done, setDone] = useState(0)
  const [counts, setCounts] = useState<Record<Rating, number>>({ 1: 0, 2: 0, 3: 0, 4: 0 })
  const [rateErr, setRateErr] = useState<string | null>(null)
  const [sending, setSending] = useState(false)
  const [reviewHelp, setReviewHelp] = useState<string | null>(null)
  const [explain, setExplain] = useState<{ id: string; text: string | null; error: string | null; busy: boolean } | null>(null)
  const shownAt = useRef(Date.now())
  const [ttsMissing, setTtsMissing] = useState(false)

  useEffect(() => {
    if (!data) return
    setQueue(data.cards)
    setFlipped(false)
    setDone(0)
    setCounts({ 1: 0, 2: 0, 3: 0, 4: 0 })
    shownAt.current = Date.now()
  }, [data])

  const card = queue[0] ?? null
  useTitle(card ? `Ôn tập, còn ${queue.length} thẻ` : 'Ôn tập')

  const flip = useCallback(() => setFlipped(true), [])

  const rate = useCallback(
    async (r: Rating) => {
      if (!card || sending) return
      setSending(true)
      setRateErr(null)
      try {
        const res = await api<{ due: number; state: number; preview: ReviewCard['preview'] }>(`/review/${card.id}`, {
          body: { rating: r, duration_ms: Date.now() - shownAt.current },
        })
        setQueue((q) => {
          const rest = q.slice(1)
          return res.due < Date.now() + 20 * 60000 ? [...rest, { ...card, preview: res.preview, due: res.due }] : rest
        })
        setDone((n) => n + 1)
        if (r <= 2) setReviewHelp(card.id)
        setCounts((c) => ({ ...c, [r]: c[r] + 1 }))
        setFlipped(false)
        setExplain(null)
        shownAt.current = Date.now()
      } catch (e) {
        setRateErr(`Chưa ghi được mức nhớ: ${errMsg(e)}`)
      } finally {
        setSending(false)
      }
    },
    [card, sending],
  )

  useEffect(() => {
    function onKey(e: KeyboardEvent) {
      const t = e.target as HTMLElement
      if (t.closest('input, textarea, select, [contenteditable]') || document.querySelector('.chat[role="dialog"]') || e.metaKey || e.ctrlKey || e.altKey) return
      if (!card) return
      if ((e.code === 'Space' || e.key === 'Enter') && !flipped) {
        if (t.closest('button, a')) return
        e.preventDefault()
        flip()
      } else if (flipped && ['1', '2', '3', '4'].includes(e.key)) {
        e.preventDefault()
        void rate(Number(e.key) as Rating)
      }
    }
    window.addEventListener('keydown', onKey)
    return () => window.removeEventListener('keydown', onKey)
  }, [card, flipped, flip, rate])

  async function askAi(c: ReviewCard) {
    setExplain({ id: c.id, text: null, error: null, busy: true })
    try {
      const r = await api<{ text: string }>('/ai/explain', { body: { card_id: c.id } })
      setExplain({ id: c.id, text: r.text, error: null, busy: false })
    } catch (e) {
      setExplain({ id: c.id, text: null, error: errMsg(e), busy: false })
    }
  }

  const filter = (
    <label className="field review-filter">
      <span className="visually-hidden">Ôn track nào</span>
      <select
        className="select"
        value={track}
        onChange={(e) => {
          const p = new URLSearchParams()
          if (e.target.value) p.set('track', e.target.value)
          setParams(p)
        }}
      >
        <option value="">Ôn tất cả các track</option>
        {(tracks.data ?? []).map((t) => (
          <option key={t.id} value={t.id}>
            Chỉ {t.name} ({t.due} đến hạn)
          </option>
        ))}
      </select>
    </label>
  )

  const chatButton = (
    <button type="button" className="btn btn--quiet" aria-label="Mở khung chat hỏi AI" onClick={() => window.dispatchEvent(new Event('open-chat'))}>
      Hỏi AI
    </button>
  )

  if (loading && !data) {
    return (
      <Page>
        <Row>{chatButton}</Row>
        <Loading>Đang lấy thẻ đến hạn…</Loading>
      </Page>
    )
  }
  if (error || !data) {
    return (
      <Page>
        <Row>{chatButton}</Row>
        <Failure error={error ?? 'Chưa lấy được thẻ.'} retry={reload} />
      </Page>
    )
  }

  if (!card) {
    const total = done
    return (
      <Page>
        <Row m={total ? 'xong' : null}>
          <div className="stack-lg measure">
            <h1>{total ? `Ôn xong ${total} lượt thẻ` : 'Hôm nay không còn thẻ đến hạn'}</h1>
            {reviewHelp && <LearningRecommendations key={reviewHelp} cardId={reviewHelp} />}
            {total > 0 && (
              <p className="ui">
                {RATINGS.filter((x) => counts[x.r]).map((x) => `${x.label} ${counts[x.r]}`).join(', ')}.
              </p>
            )}
            <p className="muted">
              {data.new_left > 0
                ? `Còn ${data.new_left} thẻ mới chưa học hôm nay. Muốn học thêm thì bấm bên dưới; không thì thế là đủ cho tối nay.`
                : 'Thẻ tiếp theo sẽ đến hạn vào những ngày tới. Ngày mai mở lại trang này.'}
            </p>
            <div className="inline">
              {chatButton}
              <Link className="btn btn--primary" to="/">
                Về Hôm nay
              </Link>
              <button
                type="button"
                className="btn"
                onClick={() => {
                  const p = new URLSearchParams(params)
                  p.set('extra_new', String(Number(extra || 0) + 10))
                  setParams(p)
                }}
              >
                Học thêm 10 thẻ mới
              </button>
            </div>
            {filter}
          </div>
        </Row>
      </Page>
    )
  }

  const lang = contentLang(card.lang)
  const hanFront = card.lang?.startsWith('zh') && isAllHan(card.front) && Array.from(card.front.trim()).length <= 4
  const longFront = card.front.length > 32
  const now = Date.now()

  return (
    <Page bare topEnd={<span className="inline">{chatButton}<Link to="/">Thoát về Hôm nay</Link></span>}>
      <Row m={<span>còn {queue.length} thẻ</span>}>{filter}</Row>

      <Row m={<span>{card.track_name}</span>} gap>
        <article className="fcard" aria-live="polite">
          <div className="fcard__front">
            {hanFront ? (
              <HanBoxes text={card.front} />
            ) : (
              <p className={longFront ? 'fcard__q' : 'fcard__word'} lang={lang}>
                {card.front}
              </p>
            )}
          </div>

          {flipped ? (
            <div className="fcard__back">
              {card.reading && (
                <p className="fcard__reading" lang={card.lang?.startsWith('zh') ? 'zh-Latn-pinyin' : `${lang ?? 'und'}-fonipa`}>
                  {card.reading}
                </p>
              )}
              <div className="fcard__meaning">
                <Markdown text={card.back} className="prose fcard__prose" />
              </div>
              {card.han_viet && <p className="ui">Âm Hán Việt: {card.han_viet}</p>}
              {card.example && (
                <p className="example" lang={lang}>
                  {card.example} {card.lang && <SpeakBtn text={spoken(card.example)} lang={card.lang} label="Nghe câu" />}
                </p>
              )}
              {card.extra && <ChunkNotes extra={card.extra} lang={card.lang} />}
              <div className="inline">
                {card.lang && (
                  <button
                    type="button"
                    className="btn btn--quiet"
                    onClick={() => {
                      setTtsMissing(!speak(card.front, card.lang))
                    }}
                  >
                    Đọc to
                  </button>
                )}
                <button type="button" className="btn btn--quiet" onClick={() => askAi(card)} disabled={explain?.busy}>
                  {explain?.id === card.id && explain.busy ? 'Đang hỏi AI…' : card.lang ? 'Hỏi AI về từ này' : 'Hỏi AI về thẻ này'}
                </button>
              </div>
              {ttsMissing && <p className="small muted">Chưa có giọng đọc cục bộ cho ngôn ngữ này. Hãy cài giọng trên thiết bị.</p>}
              {explain?.id === card.id && explain.text && (
                <div className="fcard__ai">
                  <Markdown text={explain.text} />
                </div>
              )}
              {explain?.id === card.id && explain.error && <InlineError error={`Chưa tạo được giải thích: ${explain.error}`} />}
            </div>
          ) : (
            <div className="fcard__actions">
              <button type="button" className="btn btn--primary btn--wide-mobile" onClick={flip} autoFocus>
                Lật thẻ
              </button>
              <kbd className="hide-mobile">Space</kbd>
            </div>
          )}
          {flipped && (
            <div className="rate" role="group" aria-label="Bạn nhớ thẻ này thế nào?">
              {RATINGS.map(({ r, label }) => (
                <button key={r} type="button" className={'rate__btn' + (r === 1 ? ' rate__btn--forgot' : '')} onClick={() => rate(r)} disabled={sending}>
                  <span className="rate__label">{label}</span>
                  <span className="rate__next">gặp lại sau {untilText(card.preview[r], now)}</span>
                  <kbd className="hide-mobile">phím {r}</kbd>
                </button>
              ))}
            </div>
          )}
        </article>
        <InlineError error={rateErr} />
      </Row>
      {reviewHelp && <Row gap><div className="stack"><button className="btn btn--quiet" onClick={() => setReviewHelp(null)}>Đóng gợi ý học lại</button><LearningRecommendations key={reviewHelp} cardId={reviewHelp} /></div></Row>}

    </Page>
  )
}
