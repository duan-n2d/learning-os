import { useCallback, useEffect, useRef, useState } from 'react'
import { Link, useLocation } from 'react-router'
import type { ChatMessage, ChatSaveResult, ChatThread, ChatThreadFull, TrackSummary } from '../../shared/types'
import { api, errMsg } from '../lib/api'
import { Markdown } from './bits'

const KEY = 'chat-thread'

/** The track the current page belongs to, so a new conversation starts with the right context. */
function routeTrack(path: string): string | null {
  const m = path.match(/^\/(?:tracks|learn|library)\/([a-z0-9-]+)/)
  return m && m[1] !== 'questions' ? m[1] : null
}

interface Saving {
  msg: ChatMessage
  kind: 'cards' | 'lesson'
  text: string
}

/** Floating chat: ask anything, keep the history, and turn an answer (or a selected part) into flashcards or a lesson. */
export function ChatBubble({ page = false }: { page?: boolean } = {}) {
  const loc = useLocation()
  const [open, setOpen] = useState(page)
  const [view, setView] = useState<'chat' | 'history'>('chat')
  const [threads, setThreads] = useState<ChatThread[]>([])
  const [thread, setThread] = useState<ChatThreadFull | null>(null)
  const [tracks, setTracks] = useState<TrackSummary[]>([])
  const [text, setText] = useState('')
  const [sending, setSending] = useState(false)
  const [err, setErr] = useState<string | null>(null)
  const [sel, setSel] = useState<{ id: number; text: string } | null>(null)
  const [saving, setSaving] = useState<Saving | null>(null)
  const [saveTrack, setSaveTrack] = useState('')
  const [saveBusy, setSaveBusy] = useState(false)
  const [notice, setNotice] = useState<{ id: number; res?: ChatSaveResult; error?: string } | null>(null)
  const end = useRef<HTMLDivElement>(null)
  const input = useRef<HTMLTextAreaElement>(null)

  const loadThreads = useCallback(async () => {
    try {
      setThreads(await api<ChatThread[]>('/chat/threads'))
    } catch (e) {
      setErr(errMsg(e))
    }
  }, [])

  const openThread = useCallback(async (id: string) => {
    try {
      const t = await api<ChatThreadFull>(`/chat/threads/${id}`)
      setThread(t)
      setView('chat')
      try {
        localStorage.setItem(KEY, id)
      } catch {
        /* ignore */
      }
    } catch {
      setThread(null)
    }
  }, [])

  // First open: restore the last conversation and load the course list for the pickers.
  useEffect(() => {
    if (!open || tracks.length) return
    api<TrackSummary[]>('/tracks').then(setTracks).catch(() => {})
    let last: string | null = null
    try {
      last = localStorage.getItem(KEY)
    } catch {
      /* ignore */
    }
    if (last && !thread) void openThread(last)
    void loadThreads()
  }, [open]) // eslint-disable-line react-hooks/exhaustive-deps

  useEffect(() => {
    end.current?.scrollIntoView({ block: 'end' })
  }, [thread?.list.length, sending, open, view])

  useEffect(() => {
    if (open && view === 'chat') setTimeout(() => input.current?.focus(), 50)
  }, [open, view])

  const here = routeTrack(loc.pathname)

  async function ensureThread(): Promise<ChatThreadFull> {
    if (thread) return thread
    const t = await api<ChatThread>('/chat/threads', { body: { track_id: here } })
    const full: ChatThreadFull = { ...t, list: [] }
    setThread(full)
    try {
      localStorage.setItem(KEY, t.id)
    } catch {
      /* ignore */
    }
    return full
  }

  async function send() {
    const q = text.trim()
    if (!q || sending) return
    setSending(true)
    setErr(null)
    try {
      const t = await ensureThread()
      // show the question straight away
      const tmp: ChatMessage = { id: -Date.now(), thread_id: t.id, role: 'user', content: q, created_at: Date.now() }
      setThread({ ...t, list: [...t.list, tmp] })
      setText('')
      const r = await api<{ messages: ChatMessage[]; thread: ChatThread }>(`/chat/threads/${t.id}/messages`, { body: { content: q, page: document.title } })
      setThread({ ...r.thread, list: [...t.list, ...r.messages] })
      void loadThreads()
    } catch (e) {
      setErr(errMsg(e))
      setThread((t) => (t ? { ...t, list: t.list.filter((m) => m.id > 0) } : t))
      setText(q)
    } finally {
      setSending(false)
    }
  }

  function fresh() {
    setThread(null)
    setView('chat')
    setErr(null)
    try {
      localStorage.removeItem(KEY)
    } catch {
      /* ignore */
    }
  }

  async function remove(id: string) {
    if (!window.confirm('Xoá cuộc trò chuyện này?')) return
    await api(`/chat/threads/${id}`, { method: 'DELETE' }).catch((e) => setErr(errMsg(e)))
    if (thread?.id === id) fresh()
    void loadThreads()
  }

  async function setThreadTrack(track: string) {
    if (!thread) return
    const t = await api<ChatThread>(`/chat/threads/${thread.id}`, { method: 'PUT', body: { track_id: track || null } })
    setThread({ ...thread, ...t })
  }

  function startSave(msg: ChatMessage, kind: 'cards' | 'lesson') {
    const picked = sel && sel.id === msg.id ? sel.text : ''
    setSaving({ msg, kind, text: picked })
    setSaveTrack(thread?.track_id ?? here ?? tracks.find((t) => t.kind === 'language')?.id ?? tracks[0]?.id ?? '')
    setNotice(null)
  }

  async function confirmSave() {
    if (!saving || !saveTrack) return
    setSaveBusy(true)
    try {
      const res = await api<ChatSaveResult>(`/chat/messages/${saving.msg.id}/${saving.kind}`, { body: { track_id: saveTrack, text: saving.text || undefined } })
      setNotice({ id: saving.msg.id, res })
      setSel(null)
      setSaving(null)
    } catch (e) {
      setNotice({ id: saving.msg.id, error: errMsg(e) })
    } finally {
      setSaveBusy(false)
    }
  }

  const onSelect = (m: ChatMessage) => {
    const s = window.getSelection()?.toString().trim() ?? ''
    setSel(s.length > 2 ? { id: m.id, text: s } : null)
  }

  const threadList = (
      <ul className="chat__threads">
        {threads.length === 0 && <li className="muted small">Chưa có cuộc trò chuyện nào.</li>}
        {threads.map((t) => (
          <li key={t.id} className={t.id === thread?.id ? 'chat__thread chat__thread--on' : 'chat__thread'}>
            <button type="button" onClick={() => openThread(t.id)}>
              <span>{t.title}</span>
              <span className="small muted">
                {t.messages} tin · {new Date(t.updated_at).toLocaleDateString('vi-VN')}
              </span>
            </button>
            <button type="button" className="btn btn--quiet" onClick={() => remove(t.id)} aria-label="Xoá">
              Xoá
            </button>
          </li>
        ))}
      </ul>
  )

  if (!page && loc.pathname === '/chat') return null

  const panel = (
    <>
      {!open && !page && (
        <button type="button" className="chat__fab" onClick={() => setOpen(true)} aria-label="Mở khung chat hỏi AI" title="Hỏi AI">
          <svg viewBox="0 0 24 24" width="26" height="26" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
            <path d="M21 12a8 8 0 0 1-11.6 7.1L4 20l1-4.6A8 8 0 1 1 21 12Z" />
          </svg>
        </button>
      )}
      {open && (
        <section className={'chat' + (page ? ' chat--page' : '')} role="dialog" aria-label="Hỏi AI">
          <header className="chat__head">
            <strong>{view === 'history' ? 'Lịch sử' : thread?.title ?? 'Hỏi AI'}</strong>
            <span className="chat__tools">
              {!page && (
                <button type="button" className="btn btn--quiet" onClick={() => (setView(view === 'chat' ? 'history' : 'chat'), void loadThreads())}>
                  {view === 'chat' ? 'Lịch sử' : 'Quay lại'}
                </button>
              )}
              <button type="button" className="btn btn--quiet" onClick={fresh}>
                Mới
              </button>
              {!page && (
                <button type="button" className="btn btn--quiet" onClick={() => setOpen(false)} aria-label="Đóng">
                  ✕
                </button>
              )}
            </span>
          </header>

          {view === 'history' && !page ? (
            threadList
          ) : (
            <>
              {thread && (
                <div className="chat__ctx small">
                  <label>
                    Khoá học:{' '}
                    <select value={thread.track_id ?? ''} onChange={(e) => setThreadTrack(e.target.value)}>
                      <option value="">Chung</option>
                      {tracks.map((t) => (
                        <option key={t.id} value={t.id}>
                          {t.name}
                        </option>
                      ))}
                    </select>
                  </label>
                </div>
              )}
              <div className="chat__body">
                {(!thread || thread.list.length === 0) && (
                  <div className="chat__empty">
                    <p>Hỏi bất cứ điều gì về bài đang học: từ vựng, ngữ pháp, khái niệm kỹ thuật.</p>
                    <p className="small muted">Bôi đen một đoạn trong câu trả lời rồi bấm “Thẻ” hoặc “Bài học” để lưu đúng phần đó.</p>
                  </div>
                )}
                {thread?.list.map((m) => (
                  <div key={m.id} className={'chat__msg chat__msg--' + m.role}>
                    {m.role === 'assistant' ? (
                      <div onMouseUp={() => onSelect(m)} onKeyUp={() => onSelect(m)}>
                        <Markdown text={m.content} className="prose chat__prose" />
                      </div>
                    ) : (
                      <p>{m.content}</p>
                    )}
                    {m.role === 'assistant' && m.id > 0 && (
                      <div className="chat__actions">
                        <button type="button" className="btn btn--quiet" onClick={() => startSave(m, 'cards')}>
                          + Thẻ{sel?.id === m.id ? ' (phần chọn)' : ''}
                        </button>
                        <button type="button" className="btn btn--quiet" onClick={() => startSave(m, 'lesson')}>
                          + Bài học{sel?.id === m.id ? ' (phần chọn)' : ''}
                        </button>
                        <button type="button" className="btn btn--quiet" onClick={() => navigator.clipboard?.writeText(m.content)}>
                          Chép
                        </button>
                      </div>
                    )}
                    {saving?.msg.id === m.id && (
                      <div className="chat__save">
                        <p className="small">
                          {saving.kind === 'cards' ? 'Tạo thẻ ôn tập' : 'Tạo bài học trong thư viện'} từ {saving.text ? 'phần bạn chọn' : 'cả câu trả lời'}, lưu vào:
                        </p>
                        <select value={saveTrack} onChange={(e) => setSaveTrack(e.target.value)}>
                          {tracks.map((t) => (
                            <option key={t.id} value={t.id}>
                              {t.name}
                            </option>
                          ))}
                        </select>
                        <div className="inline">
                          <button type="button" className="btn btn--primary" onClick={confirmSave} disabled={saveBusy || !saveTrack}>
                            {saveBusy ? 'AI đang soạn…' : 'Lưu'}
                          </button>
                          <button type="button" className="btn btn--quiet" onClick={() => setSaving(null)} disabled={saveBusy}>
                            Huỷ
                          </button>
                        </div>
                      </div>
                    )}
                    {notice?.id === m.id && (
                      <p className={'small ' + (notice.error ? 'error' : 'chat__ok')} role="status">
                        {notice.error ??
                          (notice.res?.kind === 'cards' ? (
                            <>
                              Đã thêm {notice.res.added} thẻ{notice.res.skipped ? ` (bỏ ${notice.res.skipped} thẻ trùng)` : ''}. <Link to={`/decks/${notice.res.deck_id}`}>Xem bộ thẻ</Link>
                            </>
                          ) : (
                            <>
                              Đã tạo bài “{notice.res?.title}”. <Link to={`/library/${notice.res?.article_id}`}>Mở bài</Link>
                            </>
                          ))}
                      </p>
                    )}
                  </div>
                ))}
                {sending && <p className="chat__msg chat__msg--assistant muted">Đang trả lời…</p>}
                <div ref={end} />
              </div>
              {err && (
                <p className="error small chat__err" role="alert">
                  {err}
                </p>
              )}
              <form
                className="chat__form"
                onSubmit={(e) => {
                  e.preventDefault()
                  void send()
                }}
              >
                <textarea
                  ref={input}
                  rows={2}
                  value={text}
                  placeholder="Hỏi AI… (Enter để gửi, Shift+Enter xuống dòng)"
                  onChange={(e) => setText(e.target.value)}
                  onKeyDown={(e) => {
                    if (e.key === 'Enter' && !e.shiftKey) {
                      e.preventDefault()
                      void send()
                    }
                  }}
                />
                <button type="submit" className="btn btn--primary" disabled={sending || !text.trim()}>
                  Gửi
                </button>
              </form>
            </>
          )}
        </section>
      )}
    </>
  )

  if (!page) return panel
  return (
    <div className="chatpage">
      <aside className="chat__side">
        <h2>Lịch sử</h2>
        {threadList}
      </aside>
      {panel}
    </div>
  )
}
