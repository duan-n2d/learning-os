import { useMemo, type ReactNode } from 'react'
import { useNavigate } from 'react-router'
import { Row } from './Page'
import { renderMarkdown } from '../lib/markdown'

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
  const html = useMemo(() => renderMarkdown(text, breaks).html, [text, breaks])
  return (
    <div
      className={className}
      dangerouslySetInnerHTML={{ __html: html }}
      onClick={(e) => {
        const a = (e.target as HTMLElement).closest('a')
        const href = a?.getAttribute('href')
        if (href && href.startsWith('/') && !e.metaKey && !e.ctrlKey && !e.shiftKey) {
          e.preventDefault()
          nav(href)
        }
      }}
    />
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
