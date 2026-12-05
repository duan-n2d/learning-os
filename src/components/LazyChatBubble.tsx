import { lazy, Suspense, useEffect, useState } from 'react'
import { useLocation } from 'react-router'
import { studyChatRoute } from '../lib/chat-launcher'

const ChatBubble = lazy(() => import('./ChatBubble').then((m) => ({ default: m.ChatBubble })))

/** The launcher stays tiny; load the chat UI and Markdown renderer on first use. */
export function LazyChatBubble() {
  const [activated, setActivated] = useState(false)
  const { pathname } = useLocation()
  const study = studyChatRoute(pathname)
  useEffect(() => {
    const open = () => setActivated(true)
    window.addEventListener('open-chat', open)
    return () => window.removeEventListener('open-chat', open)
  }, [])
  if (pathname === '/chat' || pathname === '/knowledge' || pathname.startsWith('/knowledge/')) return null
  const launcher = (loading = false) => (
    <button type="button" className="chat__fab" disabled={loading} onClick={() => setActivated(true)} aria-label={loading ? 'Đang tải khung chat' : 'Mở khung chat hỏi AI'} title="Hỏi AI">
      <svg viewBox="0 0 24 24" width="26" height="26" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
        <path d="M21 12a8 8 0 0 1-11.6 7.1L4 20l1-4.6A8 8 0 1 1 21 12Z" />
      </svg>
    </button>
  )
  const fallback = study ? <span className="visually-hidden" role="status">Đang tải khung chat…</span> : launcher(true)
  if (activated) return <Suspense fallback={fallback}><ChatBubble initiallyOpen /></Suspense>
  return study ? null : launcher()
}
