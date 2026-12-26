import { useCallback, useEffect, useLayoutEffect, useRef, useState } from 'react'
import { useLocation } from 'react-router'
import { routeTrack } from '../lib/chat-launcher'
import { langNames, readAloud, stopReading } from '../lib/read-aloud'
import { speechLang, speechSegments, type SpeechPiece, type SpeechSegment } from '../lib/speech'

interface Picked {
  text: string
  segments: SpeechSegment[]
  range: Range
  rangeText: string
}

const BLOCK = 'p,li,h1,h2,h3,h4,h5,h6,blockquote,pre,td,th,dt,dd,figcaption,label,div,section'
const MARKED = 'em,i,strong,b,blockquote,code,mark,[lang]'

/** Text of a range, split where the page marks a foreign word or starts a new block. */
function pieces(range: Range): SpeechPiece[] {
  const root = range.commonAncestorContainer
  const nodes: Text[] = []
  if (root.nodeType === Node.TEXT_NODE) nodes.push(root as Text)
  else {
    const walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT)
    while (walker.nextNode()) if (range.intersectsNode(walker.currentNode)) nodes.push(walker.currentNode as Text)
  }
  const out: SpeechPiece[] = []
  let block: Element | null = null
  for (const node of nodes) {
    const parent = node.parentElement
    // IPA and pinyin lines describe a sound; reading their letters aloud would be noise.
    if (!parent || parent.closest('[aria-hidden="true"],.visually-hidden,[lang*="fonipa"],[lang*="pinyin"]')) continue
    const text = node.data.slice(node === range.startContainer ? range.startOffset : 0, node === range.endContainer ? range.endOffset : undefined)
    if (!text) continue
    const here = parent.closest(BLOCK)
    const newLine = out.length > 0 && (here !== block || node.previousSibling?.nodeName === 'BR')
    block = here
    // The document itself is lang="vi", so only a closer lang attribute counts as a mark.
    const mark = parent.closest(MARKED)
    out.push({ text: (newLine ? '\n' : '') + text, marked: !!mark && mark !== document.documentElement })
  }
  return out
}

function readSelection(pathname: string): Picked | null {
  const selection = window.getSelection()
  if (!selection || selection.isCollapsed || !selection.rangeCount) return null
  const range = selection.getRangeAt(0)
  const text = selection.toString().trim()
  const node = range.commonAncestorContainer
  const el = node instanceof Element ? node : node.parentElement
  if (!text || !el?.closest('.content, .chat') || el.closest('input,textarea,select,button,[contenteditable]:not([contenteditable="false"])')) return null
  const tagged = el.closest('[lang]')
  const hint = (tagged && tagged !== document.documentElement ? speechLang(tagged.getAttribute('lang')) : null)
    ?? speechLang(el.closest<HTMLElement>('[data-track]')?.dataset.track)
    ?? speechLang(routeTrack(pathname))
  return { text, segments: speechSegments(pieces(range), hint), range: range.cloneRange(), rangeText: range.toString() }
}

/** Copy or read aloud whatever the learner highlights, each part in the voice of its own language. */
export function SelectionBar() {
  const { pathname, search } = useLocation()
  const [picked, setPicked] = useState<Picked | null>(null)
  const [reading, setReading] = useState(false)
  const [notice, setNotice] = useState('')
  const bar = useRef<HTMLDivElement>(null)
  const owner = useRef(Symbol('selection-toolbar')).current
  const pickedRef = useRef<Picked | null>(null)
  const previousFocus = useRef<HTMLElement | null>(null)
  const canSpeak = 'speechSynthesis' in window

  const stop = useCallback(() => {
    stopReading(owner)
    setReading(false)
  }, [owner])

  const close = useCallback(() => {
    stop()
    pickedRef.current = null
    setPicked(null)
    setNotice('')
  }, [stop])

  useEffect(() => { close(); return () => stopReading(owner) }, [pathname, search, close, owner])

  useEffect(() => {
    if (canSpeak) { try { window.speechSynthesis.getVoices() } catch { /* fail closed on read */ } }
    let dragging = false
    let timer = 0
    const update = () => {
      const next = readSelection(pathname)
      // Keyboard focus on the toolbar may collapse the browser selection.
      const previous = pickedRef.current
      if (!next && bar.current?.contains(document.activeElement) && previous?.range.startContainer.isConnected && previous.range.endContainer.isConnected) return
      if (!next) return close()
      if (previous?.text === next.text && previous.range.compareBoundaryPoints(Range.START_TO_START, next.range) === 0 && previous.range.compareBoundaryPoints(Range.END_TO_END, next.range) === 0) return
      stop()
      setNotice('')
      pickedRef.current = next
      setPicked(next)
    }
    const later = () => {
      window.clearTimeout(timer)
      if (!dragging) timer = window.setTimeout(update, 120)
    }
    const down = (e: PointerEvent) => { dragging = !bar.current?.contains(e.target as Node) }
    const up = () => {
      dragging = false
      later()
    }
    const key = (e: KeyboardEvent) => {
      if (e.altKey && e.shiftKey && e.code === 'KeyR' && bar.current) {
        e.preventDefault()
        previousFocus.current = document.activeElement instanceof HTMLElement ? document.activeElement : null
        bar.current.querySelector('button')?.focus()
        return
      }
      if (e.key !== 'Escape' || !pickedRef.current) return
      if (bar.current?.contains(document.activeElement)) previousFocus.current?.focus()
      window.getSelection()?.removeAllRanges()
      window.clearTimeout(timer) // A pending update would bring the bar straight back.
      close()
    }
    // The selected content can disappear when a chat closes or a step changes
    // without emitting selectionchange. Check only the stored range's liveness.
    const observer = new MutationObserver(() => {
      const saved = pickedRef.current
      if (saved && (!saved.range.startContainer.isConnected || !saved.range.endContainer.isConnected || saved.range.toString() !== saved.rangeText)) close()
    })
    observer.observe(document.body, { childList: true, subtree: true, characterData: true })
    document.addEventListener('selectionchange', later)
    document.addEventListener('pointerdown', down)
    document.addEventListener('pointerup', up)
    document.addEventListener('pointercancel', up)
    document.addEventListener('keydown', key)
    return () => {
      observer.disconnect()
      window.clearTimeout(timer)
      document.removeEventListener('selectionchange', later)
      document.removeEventListener('pointerdown', down)
      document.removeEventListener('pointerup', up)
      document.removeEventListener('pointercancel', up)
      document.removeEventListener('keydown', key)
    }
  }, [pathname, search, canSpeak, close, stop])

  useLayoutEffect(() => {
    if (!picked) return
    const place = () => {
      const el = bar.current
      const rects = picked.range.getClientRects()
      if (!el || !rects.length) return
      const first = rects[0]
      const last = rects[rects.length - 1]
      const { offsetWidth: w, offsetHeight: h } = el
      // Phones draw their own menu above the selection, so stay below it there.
      const below = window.matchMedia('(pointer: coarse)').matches || first.top - h - 10 < 8
      const at = below ? last : first
      const left = Math.min(Math.max(8, at.left + at.width / 2 - w / 2), Math.max(8, document.documentElement.clientWidth - w - 8))
      const top = Math.min(Math.max(8, below ? at.bottom + (window.matchMedia('(pointer: coarse)').matches ? 28 : 10) : at.top - h - 10), window.innerHeight - h - 8)
      el.style.left = `${left}px`
      el.style.top = `${top}px`
    }
    place()
    window.addEventListener('scroll', place, true)
    window.addEventListener('resize', place)
    return () => {
      window.removeEventListener('scroll', place, true)
      window.removeEventListener('resize', place)
    }
  }, [picked, notice, reading])

  if (!picked) return null
  const langs = [...new Set(picked.segments.map((s) => s.lang))]

  async function copy() {
    if (!picked) return
    try {
      await navigator.clipboard.writeText(picked.text)
      if (pickedRef.current !== picked) return
      setNotice('Đã sao chép.')
    } catch {
      if (pickedRef.current !== picked) return
      setNotice(window.getSelection()?.toString().trim() === picked.text && document.execCommand('copy') ? 'Đã sao chép.' : 'Trình duyệt chặn sao chép. Hãy bấm Ctrl+C.')
    }
  }

  function read() {
    if (!picked) return
    const { started, note } = readAloud(owner, picked.segments, (error) => {
      setReading(false)
      if (error) setNotice(error)
    })
    setReading(started)
    setNotice(note)
  }

  return (
    <div ref={bar} className="selbar" role="group" aria-keyshortcuts="Alt+Shift+R" title="Alt+Shift+R; on-device voices only" aria-label="Thao tác với đoạn đã chọn" onMouseDown={(e) => e.preventDefault()}>
      <div className="selbar__row">
        <button type="button" className="btn btn--quiet" onClick={() => void copy()}>Sao chép</button>
        {canSpeak && langs.length > 0 && (
          <button type="button" className="btn btn--quiet" onClick={reading ? stop : read}>
            {reading ? 'Dừng đọc' : `Đọc tiếng ${langNames(langs)}`}
          </button>
        )}
      </div>
      <p className="selbar__note small" role="status">{notice}</p>
    </div>
  )
}
