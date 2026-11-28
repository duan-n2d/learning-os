import { useEffect, useRef, useState } from 'react'
import { Link, useLocation, useNavigate, useParams } from 'react-router'
import type { FocusSession, Note } from '../../shared/types'
import { Page, Row } from '../components/Page'
import { Failure, InlineError, Loading, Markdown } from '../components/bits'
import { api, errMsg } from '../lib/api'
import { useApi, useDebounced, useNow, useTitle } from '../lib/hooks'
import { clock, minutesText } from '../lib/format'

type SaveState = { kind: 'idle' } | { kind: 'saving' } | { kind: 'saved'; at: number } | { kind: 'error'; msg: string }

export function FocusScreen() {
  const { id } = useParams()
  const location = useLocation()
  const nav = useNavigate()
  const justStarted = !!(location.state as { justStarted?: boolean } | null)?.justStarted
  const { data: s, error, loading, reload, setData } = useApi<FocusSession>(`/focus/${id}`)
  const [offset, setOffset] = useState(0)
  const now = useNow(5000, offset)
  const [endedByUser, setEndedByUser] = useState(false)

  // Quick note
  const [body, setBody] = useState('')
  const noteId = useRef<string | null>(null)
  const creating = useRef<Promise<Note> | null>(null)
  const [save, setSave] = useState<SaveState>({ kind: 'idle' })
  const loadedFor = useRef<string | null>(null)

  // End screen
  const [reflection, setReflection] = useState('')
  const [busy, setBusy] = useState<string | null>(null)
  const [endErr, setEndErr] = useState<string | null>(null)

  useEffect(() => {
    if (!s || loadedFor.current === s.id) return
    loadedFor.current = s.id
    setOffset(s.server_now - Date.now())
    noteId.current = s.note?.id ?? null
    setBody(s.note?.body ?? '')
  }, [s])

  const endAt = s ? s.started_at + (s.planned_min + s.extra_min) * 60000 : 0
  const total = s ? (s.planned_min + s.extra_min) * 60000 : 1
  const remainingMin = s ? Math.max(0, Math.ceil((endAt - now) / 60000)) : 0
  const timeUp = !!s && now >= endAt
  const finished = !!s?.ended_at
  const phase: 'learn' | 'end' | 'done' = finished ? 'done' : timeUp || endedByUser ? 'end' : 'learn'
  const progress = s ? (finished ? 1 : Math.min(1, (now - s.started_at) / total)) : 0

  useTitle(s && phase === 'learn' ? `còn ${remainingMin} phút` : 'Phiên học')

  async function persist(text: string): Promise<Note | null> {
    if (!s) return null
    setSave({ kind: 'saving' })
    try {
      let note: Note
      if (noteId.current) {
        note = await api<Note>(`/notes/${noteId.current}`, { method: 'PUT', body: { body: text } })
      } else if (creating.current) {
        const created = await creating.current
        note = await api<Note>(`/notes/${created.id}`, { method: 'PUT', body: { body: text } })
      } else {
        creating.current = api<Note>('/notes', {
          body: {
            kind: 'quick',
            session_id: s.id,
            lesson_id: s.lesson_id,
            track_id: s.track_id,
            title: s.lesson ? `Ghi nhanh: ${s.lesson.title}` : 'Ghi nhanh trong phiên học',
            body: text,
          },
        })
        note = await creating.current
        noteId.current = note.id
      }
      setSave({ kind: 'saved', at: note.updated_at || Date.now() })
      return note
    } catch (e) {
      setSave({ kind: 'error', msg: errMsg(e) })
      return null
    }
  }

  const autosave = useDebounced(() => {
    if (body.trim() || noteId.current) void persist(body)
  }, 800)

  async function finish(mastered: boolean) {
    if (!s) return
    setBusy(mastered ? 'mastered' : 'end')
    setEndErr(null)
    try {
      const line = reflection.trim()
      const text = line ? `${body.trim()}${body.trim() ? '\n\n' : ''}Hiểu thêm hôm nay: ${line}` : body
      if (text.trim()) {
        const saved = await persist(text)
        if (!saved) throw new Error('Chưa lưu được ghi chú. Kiểm tra kết nối rồi bấm lại.')
      }
      await api(`/focus/${s.id}/end`, { body: { mastered } })
      nav('/', { replace: true })
    } catch (e) {
      setEndErr(errMsg(e))
      setBusy(null)
    }
  }

  async function extend() {
    if (!s) return
    setBusy('extend')
    setEndErr(null)
    try {
      const updated = await api<FocusSession>(`/focus/${s.id}/extend`, { body: { minutes: 10 } })
      setData((prev) => (prev ? { ...prev, ...updated, lesson: updated.lesson ?? prev.lesson, note: prev.note } : updated))
      setEndedByUser(false)
    } catch (e) {
      setEndErr(errMsg(e))
    } finally {
      setBusy(null)
    }
  }

  if (loading && !s) {
    return (
      <Page bare>
        <Loading>Đang mở phiên học…</Loading>
      </Page>
    )
  }
  if (error || !s) {
    return (
      <Page bare topEnd={<Link to="/">Về Hôm nay</Link>}>
        <Failure error={error ?? 'Không mở được phiên học.'} retry={reload} />
      </Page>
    )
  }

  const lesson = s.lesson
  const saveLine =
    save.kind === 'saving'
      ? 'Đang lưu ghi chú…'
      : save.kind === 'saved'
        ? `Đã lưu ghi chú lúc ${clock(save.at)}`
        : save.kind === 'error'
          ? null
          : 'Tự lưu khi bạn gõ.'

  const heading = (
    <Row m={<span>Bắt đầu {clock(s.started_at)}</span>}>
      <div className="stack">
        <h1>{lesson ? lesson.title : 'Phiên học tự do'}</h1>
        {lesson && (
          <p className="muted ui">
            {s.track_name}
            {s.chapter_title ? `, ${s.chapter_title}` : ''}
          </p>
        )}
      </div>
    </Row>
  )

  if (phase === 'done') {
    return (
      <Page bare ink={1} topEnd={<Link to="/">Về Hôm nay</Link>}>
        {heading}
        <Row m={`xong lúc ${clock(s.ended_at!)}`} gap>
          <div className="stack measure">
            <p>Phiên học này đã kết thúc{s.ended_early ? ' sớm' : ''}.</p>
            {s.note ? <Link to={`/notes/${s.note.id}`}>Mở ghi chú của phiên này</Link> : <p className="muted">Phiên này không có ghi chú.</p>}
          </div>
        </Row>
      </Page>
    )
  }

  return (
    <Page
      bare
      ruling={justStarted}
      ink={progress}
      topEnd={
        phase === 'learn' ? (
          <button
            type="button"
            className="btn btn--quiet"
            onClick={() => {
              autosave.flush()
              setEndedByUser(true)
            }}
          >
            Kết thúc sớm
          </button>
        ) : null
      }
    >
      <div className="focus-body">
        {heading}

        {phase === 'learn' ? (
          <>
            <Row
              gap
              m={
                <span className="focus-left" aria-live="polite">
                  <strong className="focus-left__n">còn {minutesText(remainingMin)}</strong>
                  <br />
                  hết giờ lúc {clock(endAt)}
                </span>
              }
            >
              <div className="stack measure">
                {lesson?.guide ? <Markdown text={lesson.guide} /> : <p className="muted">Bài này chưa có hướng dẫn. Đọc tài liệu và ghi lại điều bạn hiểu.</p>}
                {lesson && lesson.resources.length > 0 && (
                  <ul className="stack ui">
                    {lesson.resources.map((r) => (
                      <li key={r.url}>
                        {r.url.startsWith('/') ? (
                          <Link to={r.url} target="_blank">
                            {r.title}
                          </Link>
                        ) : (
                          <a href={r.url} target="_blank" rel="noreferrer">
                            {r.title}
                          </a>
                        )}{' '}
                        <span className="muted small">(mở tab mới)</span>
                      </li>
                    ))}
                  </ul>
                )}
              </div>
            </Row>

            <Row gap>
              <label className="field focus-note">
                <span>Ghi nhanh</span>
                <textarea
                  className="textarea textarea--tim"
                  rows={6}
                  value={body}
                  placeholder="Viết điều bạn vừa hiểu, bằng lời của mình."
                  onChange={(e) => {
                    setBody(e.target.value)
                    autosave.queue()
                  }}
                  onBlur={autosave.flush}
                />
                <span className="status" role="status">
                  {saveLine}
                </span>
                {save.kind === 'error' && <InlineError error={`${save.msg} Nội dung vẫn còn trong ô này.`} />}
              </label>
            </Row>
          </>
        ) : (
          <Row gap m={timeUp ? `hết giờ ${clock(endAt)}` : `dừng lúc ${clock(now)}`}>
            <div className="stack-lg measure">
              <p className="lead">
                {timeUp
                  ? `Hết ${minutesText(s.planned_min + s.extra_min)}.`
                  : `Bạn dừng sau ${minutesText(Math.max(1, Math.round((now - s.started_at) / 60000)))}.`}
              </p>
              <label className="field">
                <span>Ghi lại một câu: hôm nay bạn hiểu thêm điều gì?</span>
                <input className="input textarea--tim" value={reflection} onChange={(e) => setReflection(e.target.value)} autoFocus />
              </label>
              <InlineError error={endErr} />
              <div className="inline">
                {lesson ? (
                  <>
                    <button type="button" className="btn btn--primary btn--wide-mobile" onClick={() => finish(true)} disabled={busy !== null}>
                      {busy === 'mastered' ? 'Đang lưu…' : 'Lưu và đánh dấu đã học'}
                    </button>
                    <button type="button" className="btn btn--wide-mobile" onClick={() => finish(false)} disabled={busy !== null}>
                      {busy === 'end' ? 'Đang lưu…' : 'Lưu, bài này chưa nắm hết'}
                    </button>
                  </>
                ) : (
                  <button type="button" className="btn btn--primary btn--wide-mobile" onClick={() => finish(false)} disabled={busy !== null}>
                    {busy === 'end' ? 'Đang lưu…' : 'Lưu và kết thúc'}
                  </button>
                )}
                <button type="button" className="btn btn--wide-mobile" onClick={extend} disabled={busy !== null}>
                  {busy === 'extend' ? 'Đang thêm giờ…' : 'Học thêm 10 phút'}
                </button>
              </div>
              {!timeUp && (
                <button type="button" className="btn btn--quiet" onClick={() => setEndedByUser(false)}>
                  Quay lại học tiếp
                </button>
              )}
            </div>
          </Row>
        )}
      </div>
    </Page>
  )
}
