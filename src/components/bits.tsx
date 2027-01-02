import { useEffect, useMemo, useRef, useState, type ReactNode } from 'react'
import { useNavigate } from 'react-router'
import { Row } from './Page'
import type { WordExtra } from '../../shared/types'
import { renderMarkdown } from '../lib/markdown'
import { getToken } from '../lib/api'
import { speechLang } from '../lib/speech'
import { readAloud, stopReading } from '../lib/read-aloud'

/** Loading line: the margin line is already there; the body says what is being fetched. */
export function Loading({ children }: { children: ReactNode }) {
  return (
    <Row>
      <p className="muted" role="status">
        {children}
      </p>
    </Row>
  )
}

/** Error: red mark in the margin, plain explanation and a way to fix it in the body. */
export function Failure({ error, retry, retryLabel = 'Tải lại' }: { error: string; retry?: () => void; retryLabel?: string }) {
  return (
    <Row m="Lỗi" mClass="m--red">
      <div className="stack measure" role="alert">
        <p>{error}</p>
        {retry && (
          <button className="btn" type="button" onClick={retry}>
            {retryLabel}
          </button>
        )}
      </div>
    </Row>
  )
}

/** Inline error inside a body cell. */
export function InlineError({ error }: { error: string | null }) {
  if (!error) return null
  return (
    <p className="red ui" role="alert">
      {error}
    </p>
  )
}

/** Markdown block. Links that start with "/" move inside the app instead of reloading the page. */
export function Markdown({ text, className = 'prose', breaks = true }: { text: string; className?: string; breaks?: boolean }) {
  const nav = useNavigate()
  const [images, setImages] = useState<Record<string, string>>({})
  const [imageError, setImageError] = useState<string | null>(null)
  const pending = useRef(new Map<string, AbortController>()), urls = useRef<string[]>([])
  const currentText = useRef(text); currentText.current = text
  useEffect(() => {
    setImages({}); setImageError(null)
    return () => { for (const controller of pending.current.values()) controller.abort(); pending.current.clear(); for (const url of urls.current) URL.revokeObjectURL(url); urls.current = [] }
  }, [text])
  const html = useMemo(() => renderMarkdown(text, breaks, images).html, [text, breaks, images])
  async function loadImage(url: string, button: HTMLButtonElement) {
    if (pending.current.has(url)) return
    if (urls.current.length + pending.current.size >= 6) { setImageError('Tối đa 6 ảnh ngoài cùng lúc. Ẩn một ảnh trước khi tải tiếp.'); return }
    const controller = new AbortController(), snapshot = text
    pending.current.set(url, controller); button.disabled = true; setImageError(null)
    try {
      const token = getToken()
      const res = await fetch('/api/knowledge/image?url=' + encodeURIComponent(url), { headers: token ? { Authorization: 'Bearer ' + token } : {}, signal: controller.signal, credentials: 'same-origin' })
      if (!res.ok) { const json = await res.json().catch(() => ({})); throw Error(json.error || 'Không tải được ảnh.') }
      if (!['image/png','image/jpeg','image/webp'].includes(res.headers.get('content-type') ?? '')) throw Error('Loại ảnh không hợp lệ.')
      const blob = await res.blob()
      if (blob.size > 2000000) throw Error('Ảnh vượt 2 MB.')
      if (currentText.current !== snapshot || controller.signal.aborted) return
      const objectUrl = URL.createObjectURL(blob); urls.current.push(objectUrl)
      setImages((old) => ({ ...old, [url]: objectUrl }))
    } catch (e) { if (!controller.signal.aborted) setImageError(e instanceof Error ? e.message : 'Không tải được ảnh.') }
    finally { pending.current.delete(url); button.disabled = false }
  }
  return (
    <>
    <div
      className={className}
      dangerouslySetInnerHTML={{ __html: html }}
      onErrorCapture={(e) => { const target = e.target as HTMLElement; if (target.tagName === 'IMG') setImageError('Trình duyệt không giải mã được ảnh. Hãy kiểm tra URL nguồn hoặc dùng ảnh khác.') }}
      onClick={(e) => {
        const unload = (e.target as HTMLElement).closest<HTMLButtonElement>('button[data-image-unload]')?.dataset.imageUnload
        if (unload) { const blob = images[unload]; if (blob) { URL.revokeObjectURL(blob); urls.current = urls.current.filter((s) => s !== blob); setImages((old) => { const next = { ...old }; delete next[unload]; return next }) }; return }
        const button = (e.target as HTMLElement).closest<HTMLButtonElement>('button[data-image-url]')
        if (button?.dataset.imageUrl) { e.preventDefault(); void loadImage(button.dataset.imageUrl, button); return }
        const a = (e.target as HTMLElement).closest('a')
        const href = a?.getAttribute('href')
        if (href?.startsWith('https://') && !window.confirm('Mở trang bên ngoài? Hãy kiểm tra địa chỉ:\n' + href)) { e.preventDefault(); return }
        if (href && href.startsWith('/') && !e.metaKey && !e.ctrlKey && !e.shiftKey) {
          e.preventDefault()
          nav(href)
        }
      }}
    />
    {imageError && <p className="red small" role="alert">{imageError}</p>}
    </>
  )
}

/** Each Chinese character in its own 田字格 practice square. */
export function HanBoxes({ text, size = 'lg' }: { text: string; size?: 'lg' | 'sm' }) {
  const chars = Array.from(text.trim())
  return (
    <span className={'tzg-row tzg-row--' + size} lang="zh-Hans">
      {chars.map((ch, i) => (
        <span className="tzg" key={i}>
          <span className="tzg__ch">{ch}</span>
        </span>
      ))}
    </span>
  )
}

/** Plays one word, chunk or sentence with the device voice. */
export function SpeakBtn({ text, lang, label = 'Nghe', className = 'btn btn--quiet word__speak', children }: { text: string; lang: string; label?: string; className?: string; children?: ReactNode }) {
  const [missing, setMissing] = useState(false)
  return (
    <>
      <button type="button" className={className} aria-label={`${label}: ${text}`} onClick={() => setMissing(!speak(text, lang))}>
        {children ?? label}
      </button>
      {missing && <span className="small muted" role="status">Chưa có giọng đọc cục bộ.</span>}
    </>
  )
}

/** When a chunk is used, what it says word for word, and further examples to hear. */
export function ChunkNotes({ extra, lang }: { extra: WordExtra; lang: string | null }) {
  return (
    <>
      {extra.use && <p className="ui">Dùng khi: {extra.use}</p>}
      {extra.literal && <p className="ui muted">Từng chữ: {extra.literal}</p>}
      {extra.examples?.map((e) => (
        <p className="example" key={e}>
          {e} {lang && <SpeakBtn text={spoken(e)} lang={lang} label="Nghe câu" />}
        </p>
      ))}
    </>
  )
}

/** "Guten Tag! (Xin chào!)" → "Guten Tag!" */
export const spoken = (s: string) => s.split(/\s*[(（]/)[0].trim()

/** Speak text with the browser's TTS. Returns false when unavailable. */
const cardSpeechOwner = Symbol('card-speech')
export function speak(text: string, lang: string | null) {
  const language = speechLang(lang)
  if (!language) { stopReading(cardSpeechOwner); return false }
  return readAloud(cardSpeechOwner, [{ text, lang: language }]).started
}
