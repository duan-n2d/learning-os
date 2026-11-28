import { useMemo, type ReactNode } from 'react'
import { marked } from 'marked'
import DOMPurify from 'dompurify'
import { Row } from './Page'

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

marked.setOptions({ gfm: true, breaks: true })

export function Markdown({ text, className = 'prose' }: { text: string; className?: string }) {
  const html = useMemo(() => DOMPurify.sanitize(marked.parse(text, { async: false }) as string), [text])
  return <div className={className} dangerouslySetInnerHTML={{ __html: html }} />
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

/** Speak text with the browser's TTS. Returns false when unavailable. */
export function speak(text: string, lang: string | null) {
  if (!('speechSynthesis' in window)) return false
  const u = new SpeechSynthesisUtterance(text)
  if (lang) u.lang = lang
  u.rate = 0.9
  window.speechSynthesis.cancel()
  window.speechSynthesis.speak(u)
  return true
}
