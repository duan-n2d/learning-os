import { useCallback, useContext, useEffect, useRef, useState } from 'react'
import { Link, useLocation } from 'react-router'
import type { ChatMessage, ChatSaveResult, ChatThread, ChatThreadFull, TrackSummary } from '../../shared/types'
import { api, errMsg } from '../lib/api'
import { Markdown } from './bits'
import { studyChatRoute } from '../lib/chat-launcher'
import { CurrentLessonChat } from '../lib/lesson-chat'
import { lessonStepHref, supportsLessonChat } from '../../shared/lesson-chat'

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
export function ChatBubble({ page = false, initiallyOpen = false }: { page?: boolean; initiallyOpen?: boolean } = {}) {
  const loc = useLocation()
  const { step: lessonStep } = useContext(CurrentLessonChat)
  const activeLessonStep = lessonStep && loc.pathname === `/learn/${lessonStep.lesson_id}` ? lessonStep : null
  const [open, setOpen] = useState(page || initiallyOpen)
  const [view, setView] = useState<'chat' | 'history'>('chat')
  const [threads, setThreads] = useState<ChatThread[]>([])
  const [thread, setThread] = useState<ChatThreadFull | null>(null)
  const [tracks, setTracks] = useState<TrackSummary[]>([])
  const [text, setText] = useState('')
  const [sending, setSending] = useState(false)
  const [loadingOlder, setLoadingOlder] = useState(false)
  const preserveScroll = useRef(false)
  const [err, setErr] = useState<string | null>(null)
  const [sel, setSel] = useState<{ id: number; text: string } | null>(null)
  const [saving, setSaving] = useState<Saving | null>(null)
  const [saveTrack, setSaveTrack] = useState('')
  const [saveBusy, setSaveBusy] = useState(false)
  const [notice, setNotice] = useState<{ id: number; res?: ChatSaveResult; error?: string } | null>(null)
  const [query, setQuery] = useState('')
  const [editing, setEditing] = useState<number | null>(null)
  const [editText, setEditText] = useState('')
  const [feedback, setFeedback] = useState<Record<number, 'up' | 'down'>>({})
  const [feedbackDraft, setFeedbackDraft] = useState<{ id: number; rating: 'up' | 'down'; reason: string; consent: boolean } | null>(null)
  const request = useRef<AbortController | null>(null)
  const end = useRef<HTMLDivElement>(null)
  const input = useRef<HTMLTextAreaElement>(null)

  useEffect(() => {
    if (page) return
    const open = () => setOpen(true)
    window.addEventListener('open-chat', open)
    return () => window.removeEventListener('open-chat', open)
  }, [page])

  const loadThreads = useCallback(async () => {
    try {
      setThreads(await api<ChatThread[]>(`/chat/threads${query.trim() ? `?q=${encodeURIComponent(query.trim())}` : ''}`))
    } catch (e) {
      setErr(errMsg(e))
    }
  }, [query])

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
    if (preserveScroll.current) { preserveScroll.current = false; return }
    end.current?.scrollIntoView({ block: 'end' })
  }, [thread?.list.length, sending, open, view])

  useEffect(() => {
    if (open && view === 'chat') setTimeout(() => input.current?.focus(), 50)
  }, [open, view])

  useEffect(() => {
    if (open && view === 'history') void loadThreads()
  }, [query, open, view, loadThreads])

  const here = routeTrack(loc.pathname)

  async function loadOlder() {
    if (!thread?.list.length || loadingOlder || sending) return
    const id = thread.id
    const before = thread.list[0].id
    setLoadingOlder(true)
    try {
      const older = await api<ChatThreadFull>(`/chat/threads/${id}?before=${before}`)
      setThread((current) => {
        if (current?.id !== id || current.list[0]?.id !== before) return current
        preserveScroll.current = true
        return { ...current, has_more: older.has_more, list: [...older.list, ...current.list] }
      })
    } catch (e) { setErr(errMsg(e)) }
    finally { setLoadingOlder(false) }
  }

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
    const controller = new AbortController()
    const lessonContext = activeLessonStep
      ? { lesson_id: activeLessonStep.lesson_id, step_index: activeLessonStep.step_index }
      : undefined
    request.current = controller
    setErr(null)
    try {
      const t = await ensureThread()
      // show the question straight away
      const tmp: ChatMessage = { id: -Date.now(), thread_id: t.id, role: 'user', content: q, created_at: Date.now() }
      setThread({ ...t, list: [...t.list, tmp] })
      setText('')
      const r = await api<{ messages: ChatMessage[]; has_more?: boolean; thread: ChatThread }>(`/chat/threads/${t.id}/messages`, { body: { content: q, page: document.title, lesson_context: lessonContext }, signal: controller.signal })
      setThread({ ...t, ...r.thread, list: [...t.list, ...r.messages] })
      void loadThreads()
    } catch (e) {
      if (!controller.signal.aborted) setErr(errMsg(e))
      setThread((t) => (t ? { ...t, list: t.list.filter((m) => m.id > 0) } : t))
      setText(q)
    } finally {
      request.current = null
      setSending(false)
    }
  }

  function stop() {
    request.current?.abort()
  }

  async function regenerate() {
    if (!thread || sending) return
    setSending(true)
    const controller = new AbortController()
    request.current = controller
    try {
      const r = await api<{ message: ChatMessage; messages: ChatMessage[]; has_more?: boolean; thread: ChatThread }>(`/chat/threads/${thread.id}/regenerate`, { body: {}, signal: controller.signal })
      setThread({ ...r.thread, list: r.messages, has_more: r.has_more })
      void loadThreads()
    } catch (e) {
      if (!controller.signal.aborted) setErr(errMsg(e))
    } finally {
      request.current = null
      setSending(false)
    }
  }

  async function editMessage(id: number) {
    const q = editText.trim()
    if (!q || sending) return
    if (thread?.list.some((m) => m.id > id) && !window.confirm('Sửa câu hỏi sẽ xoá các tin nhắn phía sau và tạo câu trả lời mới. Tiếp tục?')) return
    setSending(true)
    const controller = new AbortController()
    request.current = controller
    try {
      const r = await api<{ messages: ChatMessage[]; has_more?: boolean; thread: ChatThread }>(`/chat/messages/${id}`, { method: 'PUT', body: { content: q }, signal: controller.signal })
      setThread({ ...r.thread, list: r.messages, has_more: r.has_more })
      setEditing(null)
      setEditText('')
      void loadThreads()
    } catch (e) {
      if (!controller.signal.aborted) setErr(errMsg(e))
    } finally {
      request.current = null
      setSending(false)
    }
  }

  async function rate() {
    if (!feedbackDraft) return
    const { id, rating, reason, consent } = feedbackDraft
    try {
      await api(`/chat/messages/${id}/feedback`, { body: { rating, reason: reason.trim() || null, eval_consent: consent } })
      setFeedback((f) => ({ ...f, [id]: rating }))
      setThread((t) => t ? { ...t, list: t.list.map((m) => m.id === id ? { ...m, feedback_rating: rating, feedback_reason: reason.trim() || null, eval_consent: consent ? 1 : 0 } : m) } : t)
      setFeedbackDraft(null)
    } catch (e) { setErr(errMsg(e)) }
  }

  async function rename() {
    if (!thread) return
    const title = window.prompt('Tên cuộc trò chuyện:', thread.title)
    if (!title?.trim()) return
    try {
      const t = await api<ChatThread>(`/chat/threads/${thread.id}`, { method: 'PUT', body: { title: title.trim() } })
      setThread({ ...thread, ...t })
      void loadThreads()
    } catch (e) {
      setErr(errMsg(e))
    }
  }

  async function clearHistory() {
    if (!window.confirm('Xoá toàn bộ lịch sử chat và feedback? Không thể hoàn tác.')) return
    try {
      await api('/chat/data', { method: 'DELETE' })
      setThreads([])
      fresh()
    } catch (e) {
      setErr(errMsg(e))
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
    <>
      <div className="chat__search">
        <input value={query} onChange={(e) => setQuery(e.target.value)} placeholder="Tìm lịch sử…" aria-label="Tìm lịch sử chat" />
        <button type="button" className="btn btn--quiet" onClick={() => void clearHistory()}>Xoá toàn bộ</button>
      </div>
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
    </>
  )

  if (!page && loc.pathname === '/chat') return null

  const panel = (
    <>
      {!open && !page && !studyChatRoute(loc.pathname) && (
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
              {view === 'chat' && thread && <button type="button" className="btn btn--quiet" onClick={() => void rename()}>Đổi tên</button>}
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
              {activeLessonStep ? (
                <div className="chat__ctx small" role="status">
                  <strong>Bước {activeLessonStep.step_index + 1}. {activeLessonStep.step_title}</strong>
                  <div className="muted">{activeLessonStep.lesson_title}</div>
                </div>
              ) : thread && (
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
                {thread?.has_more && <button type="button" className="btn btn--quiet" disabled={loadingOlder || sending} onClick={() => void loadOlder()}>{loadingOlder ? 'Đang tải…' : 'Xem tin nhắn cũ hơn'}</button>}
                {(!thread || thread.list.length === 0) && (
                  <div className="chat__empty">
                    <p>Hỏi bất cứ điều gì về bài đang học: từ vựng, ngữ pháp, khái niệm kỹ thuật.</p>
                    <p className="small muted">Bôi đen một đoạn trong câu trả lời rồi bấm “Thẻ” hoặc “Bài học” để lưu đúng phần đó.</p>
                    <div className="chat__suggestions">
                      {['Giải thích khái niệm này thật dễ hiểu', 'Cho mình một ví dụ thực tế', 'Tạo 5 câu hỏi ôn tập'].map((s) => (
                        <button key={s} type="button" className="btn btn--quiet" onClick={() => { setText(s); setTimeout(() => input.current?.focus(), 0) }}>{s}</button>
                      ))}
                    </div>
                  </div>
                )}
                {thread?.list.map((m) => (
                  <div key={m.id} className={'chat__msg chat__msg--' + m.role}>
                    {editing === m.id ? (
                      <>
                        <textarea aria-label="Sửa câu hỏi của bạn" value={editText} onChange={(e) => setEditText(e.target.value)} rows={3} />
                        <div className="chat__actions">
                          <button type="button" className="btn btn--primary" onClick={() => void editMessage(m.id)} disabled={sending}>Gửi lại</button>
                          <button type="button" className="btn btn--quiet" onClick={() => setEditing(null)} disabled={sending}>Huỷ</button>
                        </div>
                      </>
                    ) : m.role === 'assistant' ? (
                      <div onMouseUp={() => onSelect(m)} onKeyUp={() => onSelect(m)}>
                        <Markdown text={m.content} className="prose chat__prose" />
                        {(m.lesson_citations ?? (m.lesson_citation ? [m.lesson_citation] : [])).map((citation) => supportsLessonChat(citation.lesson_id) && (
                          <div key={lessonStepHref(citation)}>
                            <Link className="small" title={citation.lesson_title} to={lessonStepHref(citation)} onClick={() => { if (!page) setOpen(false) }}>
                              Nguồn bài học · Bước {citation.step_index + 1}. {citation.step_title}
                            </Link>
                          </div>
                        ))}
                      </div>
                    ) : (
                      <p>{m.content}</p>
                    )}
                    {m.role === 'user' && m.id > 0 && editing !== m.id && (
                      <div className="chat__actions"><button type="button" className="btn btn--quiet" onClick={() => { setEditing(m.id); setEditText(m.content) }}>Sửa & gửi lại</button></div>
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
                        <button type="button" className={'btn btn--quiet ' + ((feedback[m.id] ?? m.feedback_rating) === 'up' ? 'is-active' : '')} onClick={() => setFeedbackDraft({ id: m.id, rating: 'up', reason: m.feedback_reason ?? '', consent: Boolean(m.eval_consent) })} aria-label="Đánh giá câu trả lời hữu ích">👍</button>
                        <button type="button" className={'btn btn--quiet ' + ((feedback[m.id] ?? m.feedback_rating) === 'down' ? 'is-active' : '')} onClick={() => setFeedbackDraft({ id: m.id, rating: 'down', reason: m.feedback_reason ?? '', consent: Boolean(m.eval_consent) })} aria-label="Đánh giá câu trả lời chưa hữu ích">👎</button>
                        {m.id === [...(thread?.list ?? [])].reverse().find((x) => x.role === 'assistant')?.id && <button type="button" className="btn btn--quiet" onClick={() => void regenerate()}>Tạo lại</button>}
                      </div>
                    )}
                    {feedbackDraft?.id === m.id && (
                      <div className="chat__save">
                        <label>Nhận xét câu trả lời ({feedbackDraft.rating === 'up' ? 'hữu ích' : 'cần sửa'})
                          <select value={feedbackDraft.reason} onChange={(e) => setFeedbackDraft({ ...feedbackDraft, reason: e.target.value })}>
                            <option value="">Chọn lý do (tùy chọn)</option>
                            <option value="correct">Chính xác, dễ hiểu</option>
                            <option value="wrong-fact">Sai kiến thức hoặc bản dịch</option>
                            <option value="lost-context">Lạc ngữ cảnh</option>
                            <option value="unclear">Khó hiểu hoặc thiếu ví dụ</option>
                            <option value="unsafe">Nội dung không phù hợp</option>
                          </select>
                        </label>
                        <label><input type="checkbox" checked={feedbackDraft.consent} onChange={(e) => setFeedbackDraft({ ...feedbackDraft, consent: e.target.checked })} /> Tôi đồng ý dùng câu hỏi, câu trả lời và đánh giá này để kiểm tra chất lượng AI. Có thể rút lại bằng cách bỏ chọn và gửi lại.</label>
                        <button type="button" className="btn" onClick={() => void rate()}>Gửi đánh giá</button>
                        <button type="button" className="btn btn--quiet" onClick={() => setFeedbackDraft(null)}>Hủy</button>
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
                {sending && <div className="chat__msg chat__msg--assistant muted">Đang trả lời… <button type="button" className="btn btn--quiet" onClick={stop}>Dừng</button></div>}
                <div ref={end} />
              </div>
              {err && (
                <p className="error small chat__err" role="alert">
                  {err}
                </p>
              )}
              {!text.trim() && thread?.list.some((message) => message.role === 'assistant') && <div className="inline small" aria-label="Gợi ý học cùng AI">
                <button type="button" className="btn btn--quiet" onClick={() => {
                  setText('Về chủ đề vừa trao đổi, hãy hỏi tôi một câu vận dụng. Đừng đưa đáp án trước. Sau khi tôi trả lời, hãy nhận xét dựa trên câu trả lời của tôi và gợi ý phần cần ôn.')
                  input.current?.focus()
                }}>Kiểm tra tôi</button>
                <button type="button" className="btn btn--quiet" onClick={() => {
                  setText('Hãy lập bản đồ ngắn của chủ đề vừa trao đổi: phần đã giải thích, phần chưa học và một bài thực hành tiếp theo. Đừng coi phần đã giải thích là kiến thức tôi đã nắm vững.')
                  input.current?.focus()
                }}>Xem bản đồ chủ đề</button>
              </div>}
              <form
                className="chat__form"
                onSubmit={(e) => {
                  e.preventDefault()
                  void send()
                }}
              >
                <textarea
                  aria-label="Nhập câu hỏi cho AI Tutor"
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
