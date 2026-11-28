import { useEffect, useRef, useState } from 'react'
import { Link, useNavigate, useParams, useSearchParams } from 'react-router'
import type { Note, TrackDetail, TrackPath, TrackSummary } from '../../shared/types'
import { Page, Row } from '../components/Page'
import { Failure, InlineError, Loading, Markdown } from '../components/bits'
import { api, errMsg } from '../lib/api'
import { useApi, useDebounced, useTitle } from '../lib/hooks'
import { agoText, clock, dayMonth, firstLine } from '../lib/format'

// ---------------------------------------------------------------- list

export function NotesScreen() {
  useTitle('Ghi chú')
  const [params, setParams] = useSearchParams()
  const q = params.get('q') ?? ''
  const track = params.get('track') ?? ''
  const lesson = params.get('lesson') ?? ''
  const [text, setText] = useState(q)
  const qs = new URLSearchParams()
  if (q) qs.set('q', q)
  if (track) qs.set('track', track)
  if (lesson) qs.set('lesson', lesson)
  const { data, error, loading, reload } = useApi<Note[]>(`/notes?${qs}`)
  const tracks = useApi<TrackSummary[]>('/tracks')

  const search = useDebounced(() => {
    const p = new URLSearchParams(params)
    if (text.trim()) p.set('q', text.trim())
    else p.delete('q')
    setParams(p, { replace: true })
  }, 400)

  const filtered = q || track || lesson
  const newLink = `/notes/new${lesson ? `?lesson=${encodeURIComponent(lesson)}` : track ? `?track=${encodeURIComponent(track)}` : ''}`

  return (
    <Page>
      <Row>
        <div className="stack measure">
          <div className="inline notes-head">
            <h1>Ghi chú</h1>
            <Link className="btn btn--primary" to={newLink}>
              Viết ghi chú
            </Link>
          </div>
          <div className="inline notes-filter">
            <label className="field notes-filter__q">
              <span className="visually-hidden">Tìm trong ghi chú</span>
              <input
                className="input"
                type="search"
                placeholder="Tìm trong ghi chú"
                value={text}
                onChange={(e) => {
                  setText(e.target.value)
                  search.queue()
                }}
              />
            </label>
            <label className="field">
              <span className="visually-hidden">Lọc theo track</span>
              <select
                className="select"
                value={track}
                onChange={(e) => {
                  const p = new URLSearchParams(params)
                  p.delete('lesson')
                  if (e.target.value) p.set('track', e.target.value)
                  else p.delete('track')
                  setParams(p)
                }}
              >
                <option value="">Mọi track</option>
                {(tracks.data ?? []).map((t) => (
                  <option key={t.id} value={t.id}>
                    {t.name}
                  </option>
                ))}
              </select>
            </label>
          </div>
          {lesson && (
            <p className="small">
              Đang xem ghi chú của một bài. <Link to="/notes">Xem mọi ghi chú</Link>
            </p>
          )}
        </div>
      </Row>

      {loading && !data && <Loading>Đang lấy ghi chú…</Loading>}
      {error && <Failure error={error} retry={reload} />}
      {data && data.length === 0 && (
        <Row gap>
          <div className="stack measure">
            {filtered ? (
              <p>Không có ghi chú nào khớp. Thử từ khác, hoặc bỏ bộ lọc.</p>
            ) : (
              <>
                <p>Chưa có ghi chú nào. Viết lại một điều bạn vừa hiểu, ví dụ CDC khác batch ở đâu, dù chỉ một câu.</p>
                <Link className="btn" to="/notes/new">
                  Viết ghi chú
                </Link>
              </>
            )}
          </div>
        </Row>
      )}
      <ul>
        {data?.map((n, i) => (
          <Row
            as="li"
            key={n.id}
            gap={i === 0}
            m={
              <span>
                {dayMonth(new Date(n.updated_at))}
                {n.kind === 'quick' ? (
                  <>
                    <br />
                    ghi nhanh
                  </>
                ) : null}
              </span>
            }
          >
            <article className="note-item measure">
              <h2>
                <Link to={`/notes/${n.id}`}>{n.title || firstLine(n.body, 60) || 'Ghi chú chưa đặt tên'}</Link>
              </h2>
              {n.title && n.body && <p className="ui">{firstLine(n.body, 140)}</p>}
              {(n.lesson_title || n.track_name) && <p className="small muted">{n.lesson_title ? `Bài: ${n.lesson_title}` : n.track_name}</p>}
            </article>
          </Row>
        ))}
      </ul>
    </Page>
  )
}

// ---------------------------------------------------------------- editor

type SaveState = { kind: 'idle' } | { kind: 'dirty' } | { kind: 'saving' } | { kind: 'saved'; at: number } | { kind: 'error'; msg: string }

export function NoteEditorScreen() {
  const { id } = useParams()
  const [params] = useSearchParams()
  const nav = useNavigate()
  // One route handles /notes/new and /notes/:id, so the editor is not remounted when a new note gets its id.
  const startedNew = useRef(!id || id === 'new')
  const isNew = startedNew.current
  const loaded = useApi<Note>(isNew ? null : `/notes/${id}`)
  const tracks = useApi<TrackSummary[]>('/tracks')

  const [title, setTitle] = useState('')
  const [body, setBody] = useState('')
  const [trackId, setTrackId] = useState<string>(params.get('track') ?? '')
  const [lessonId, setLessonId] = useState<string>(params.get('lesson') ?? '')
  const [kind, setKind] = useState<'quick' | 'long'>('long')
  const [save, setSave] = useState<SaveState>({ kind: 'idle' })
  const [reading, setReading] = useState(false)
  const noteId = useRef<string | null>(isNew ? null : (id ?? null))
  const creating = useRef<Promise<Note> | null>(null)
  const init = useRef(false)
  useTitle(title || 'Ghi chú mới')

  useEffect(() => {
    if (!loaded.data || init.current) return
    init.current = true
    const n = loaded.data
    setTitle(n.title)
    setBody(n.body)
    setTrackId(n.track_id ?? '')
    setLessonId(n.lesson_id ?? '')
    setKind(n.kind)
    setSave({ kind: 'saved', at: n.updated_at })
    if (n.body.trim()) setReading(true)
  }, [loaded.data])

  // If only a lesson was given (new note from a lesson), find its track.
  useEffect(() => {
    if (!isNew || !lessonId || trackId) return
    api<{ track_id: string }>(`/lessons/${lessonId}`)
      .then((l) => setTrackId(l.track_id))
      .catch(() => {})
  }, [isNew, lessonId, trackId])

  const path = useApi<TrackPath>(trackId ? `/tracks/${trackId}/path` : null)
  const detail = useApi<TrackDetail>(trackId ? `/tracks/${trackId}` : null)

  async function persist(): Promise<boolean> {
    if (!title.trim() && !body.trim() && !noteId.current) return true
    setSave({ kind: 'saving' })
    const payload = { title, body, kind, track_id: trackId || null, lesson_id: lessonId || null }
    try {
      let n: Note
      if (noteId.current) n = await api<Note>(`/notes/${noteId.current}`, { method: 'PUT', body: payload })
      else {
        creating.current ??= api<Note>('/notes', { body: payload })
        n = await creating.current
        noteId.current = n.id
        nav(`/notes/${n.id}`, { replace: true })
      }
      setSave({ kind: 'saved', at: n.updated_at || Date.now() })
      return true
    } catch (e) {
      setSave({ kind: 'error', msg: errMsg(e) })
      return false
    }
  }
  const autosave = useDebounced(() => void persist(), 1000)
  const touch = () => {
    setSave({ kind: 'dirty' })
    autosave.queue()
  }

  // AI cards from this note
  const [deckId, setDeckId] = useState('')
  const [ai, setAi] = useState<{ busy: boolean; msg: string | null; err: string | null }>({ busy: false, msg: null, err: null })
  const decks = detail.data?.decks ?? []
  const chosenDeck = deckId || decks[0]?.id || ''

  async function makeCards() {
    if (!chosenDeck) return
    setAi({ busy: true, msg: null, err: null })
    try {
      const r = await api<{ added: number }>('/ai/cards', { body: { deck_id: chosenDeck, topic: title, notes: body, count: 8 } })
      const name = decks.find((d) => d.id === chosenDeck)?.name ?? 'bộ thẻ'
      setAi({ busy: false, msg: `Đã thêm ${r.added} thẻ vào ${name}. Chúng sẽ xuất hiện trong Ôn tập như thẻ mới.`, err: null })
    } catch (e) {
      setAi({ busy: false, msg: null, err: `Chưa tạo được thẻ: ${errMsg(e)}` })
    }
  }

  async function remove() {
    if (!noteId.current) {
      nav('/notes')
      return
    }
    if (!window.confirm('Xoá ghi chú này? Không lấy lại được.')) return
    try {
      await api(`/notes/${noteId.current}`, { method: 'DELETE' })
      nav('/notes', { replace: true })
    } catch (e) {
      setSave({ kind: 'error', msg: errMsg(e) })
    }
  }

  if (!isNew && loaded.loading && !loaded.data) {
    return (
      <Page>
        <Loading>Đang mở ghi chú…</Loading>
      </Page>
    )
  }
  if (!isNew && (loaded.error || !loaded.data)) {
    return (
      <Page>
        <Failure error={loaded.error ?? 'Không mở được ghi chú.'} retry={loaded.reload} />
      </Page>
    )
  }

  const statusText =
    save.kind === 'saving'
      ? 'Đang lưu ghi chú…'
      : save.kind === 'saved'
        ? `Đã lưu ghi chú lúc ${clock(save.at)}`
        : save.kind === 'dirty'
          ? 'Có thay đổi chưa lưu'
          : isNew
            ? 'Tự lưu khi bạn gõ.'
            : ''
  const lessons = path.data?.chapters.flatMap((ch) => ch.lessons.map((l) => ({ ...l, chapter: ch }))) ?? []
  const linked = lessons.find((l) => l.id === lessonId)

  return (
    <Page>
      <Row m={<Link to="/notes">Mọi ghi chú</Link>}>
        <div className="note-editor measure">
          <label className="visually-hidden" htmlFor="note-title">
            Tiêu đề
          </label>
          <input
            id="note-title"
            className="note-editor__title"
            value={title}
            placeholder="Tiêu đề, ví dụ: SCD type 2 khác snapshot ở đâu"
            onChange={(e) => {
              setTitle(e.target.value)
              touch()
            }}
            onBlur={autosave.flush}
          />
        </div>
      </Row>

      <Row
        m={
          <span>
            {loaded.data ? <>viết {agoText(loaded.data.created_at)}</> : 'ghi chú mới'}
            {linked ? (
              <>
                <br />
                Chương {linked.chapter.position}, bài {linked.position}
              </>
            ) : null}
          </span>
        }
      >
        <div className="stack measure">
          <div className="inline small">
            <button type="button" className="btn btn--quiet mode-btn" aria-pressed={!reading} onClick={() => setReading(false)}>
              Viết
            </button>
            <button
              type="button"
              className="btn btn--quiet mode-btn"
              aria-pressed={reading}
              onClick={() => {
                autosave.flush()
                setReading(true)
              }}
            >
              Xem bản đọc
            </button>
          </div>
          {reading ? (
            body.trim() ? (
              <Markdown text={body} className="prose note-read" />
            ) : (
              <p className="muted">Chưa có nội dung. Bấm Viết để bắt đầu.</p>
            )
          ) : (
            <>
              <label className="visually-hidden" htmlFor="note-body">
                Nội dung (markdown)
              </label>
              <textarea
                id="note-body"
                className="note-editor__body"
                value={body}
                placeholder={'Viết bằng lời của mình. Markdown: # tiêu đề, - gạch đầu dòng, ``` khối mã ```.'}
                onChange={(e) => {
                  setBody(e.target.value)
                  touch()
                }}
                onBlur={autosave.flush}
                autoFocus={isNew}
              />
            </>
          )}
          <div className="inline">
            <button type="button" className="btn btn--primary" onClick={() => void persist()} disabled={save.kind === 'saving'}>
              {save.kind === 'saved' ? 'Đã lưu ghi chú' : 'Lưu ghi chú'}
            </button>
            <span className="status" role="status">
              {statusText}
            </span>
          </div>
          {save.kind === 'error' && <InlineError error={`Chưa lưu được ghi chú: ${save.msg} Nội dung vẫn còn trên máy này; bấm Lưu ghi chú khi có mạng.`} />}
        </div>
      </Row>

      <Row gap m="liên kết">
        <div className="stack measure">
          <div className="inline">
            <label className="field">
              <span>Track</span>
              <select
                className="select"
                value={trackId}
                onChange={(e) => {
                  setTrackId(e.target.value)
                  setLessonId('')
                  touch()
                }}
              >
                <option value="">Không gắn track</option>
                {(tracks.data ?? []).map((t) => (
                  <option key={t.id} value={t.id}>
                    {t.name}
                  </option>
                ))}
              </select>
            </label>
            {trackId && (
              <label className="field">
                <span>Bài học</span>
                <select
                  className="select"
                  value={lessonId}
                  onChange={(e) => {
                    setLessonId(e.target.value)
                    touch()
                  }}
                  disabled={path.loading}
                >
                  <option value="">{lessons.length ? 'Không gắn bài' : 'Track này chưa có bài'}</option>
                  {lessons.map((l) => (
                    <option key={l.id} value={l.id}>
                      {l.chapter.position}.{l.position} {l.title}
                    </option>
                  ))}
                </select>
              </label>
            )}
          </div>
          {kind === 'quick' && (
            <p className="small">
              Đây là ghi nhanh trong phiên học.{' '}
              <button
                type="button"
                className="btn btn--quiet"
                onClick={() => {
                  setKind('long')
                  touch()
                }}
              >
                Chuyển thành ghi chú dài
              </button>
            </p>
          )}
        </div>
      </Row>

      <Row gap m="thẻ ôn">
        <div className="stack measure">
          {!trackId ? (
            <p className="muted ui">Gắn ghi chú với một track để AI tạo thẻ ôn từ nội dung này.</p>
          ) : decks.length === 0 ? (
            <p className="muted ui">Track này chưa có bộ thẻ nào để thêm vào.</p>
          ) : (
            <>
              <div className="inline">
                <label className="field">
                  <span>Thêm thẻ vào bộ</span>
                  <select className="select" value={chosenDeck} onChange={(e) => setDeckId(e.target.value)}>
                    {decks.map((d) => (
                      <option key={d.id} value={d.id}>
                        {d.name}
                      </option>
                    ))}
                  </select>
                </label>
              </div>
              <div className="inline">
                <button type="button" className="btn" onClick={makeCards} disabled={ai.busy || body.trim().length < 20}>
                  {ai.busy ? 'AI đang đọc ghi chú…' : 'Tạo thẻ từ ghi chú'}
                </button>
                {body.trim().length < 20 && <span className="small muted">Viết thêm vài câu để AI có đủ ý.</span>}
              </div>
            </>
          )}
          {ai.msg && (
            <p className="tim ui" role="status">
              {ai.msg}
            </p>
          )}
          <InlineError error={ai.err} />
        </div>
      </Row>

      <Row gap>
        <button type="button" className="btn btn--danger" onClick={remove}>
          Xoá ghi chú
        </button>
      </Row>
    </Page>
  )
}
