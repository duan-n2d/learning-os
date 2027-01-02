import { useCallback, useContext, useEffect, useMemo, useState } from 'react'
import { Link, useLocation, useParams, useSearchParams } from 'react-router'
import { isLessonSearchTrack, lessonSearchCourse, lessonStepHref, supportsLessonChat, type LessonSearchTrack, type LessonStepHit } from '../../shared/lesson-chat'
import { CurrentLessonChat } from '../lib/lesson-chat'
import type { LearnLesson, LearnStep, LearnSummary } from '../../shared/types'
import { PracticeEvidence } from '../components/PracticeEvidence'
import { Card, Page, PageHeader } from '../components/Page'
import { Diagram, visibleAt } from '../components/Diagram'
import { Failure, Loading, Markdown, SpeakBtn } from '../components/bits'
import { api, errMsg } from '../lib/api'
import { useApi, useTitle } from '../lib/hooks'
import { ContentConnections } from '../components/LearningLinks'

const LEVEL: Record<string, string> = { beginner: 'Cơ bản', intermediate: 'Trung cấp', advanced: 'Nâng cao' }
const TAG: Record<string, string> = { problem: 'Vấn đề', idea: 'Ý tưởng', how: 'Cách làm', tradeoff: 'Đánh đổi', recap: 'Tóm lại' }
const SEARCH_TRACK: Record<LessonSearchTrack, string> = { de: 'Goethe A1/A2', en: 'IELTS', fr: 'DELF', zh: 'HSK' }

function byChapter(list: LearnSummary[]) {
  const m = new Map<string, LearnSummary[]>()
  for (const l of list) m.set(l.chapter, [...(m.get(l.chapter) ?? []), l])
  return [...m.entries()]
}

// A course with this many step lessons opens only the chapter to continue with, so its chapter list fits on screen.
const LONG_COURSE = 60

function openChapters(chapters: [string, LearnSummary[]][], total: number) {
  if (total <= LONG_COURSE) return new Set(chapters.map(([name]) => name))
  const active = chapters.filter(([, items]) => items.some((l) => l.started && !l.done))
  const next = chapters.find(([, items]) => items.some((l) => !l.done))
  return new Set((active.length ? active : next ? [next] : []).map(([name]) => name))
}

function progressText(l: LearnSummary) {
  if (l.done && l.quiz_score != null && l.quiz_score < 70) return `Đã học · cần luyện thêm (quiz ${l.quiz_score}%)`
  if (l.done) return l.quiz_score == null ? 'Đã học · chưa kiểm tra' : `Đã học · quiz ${l.quiz_score}%`
  if (l.started && l.step > 0) return `Bước ${l.step + 1}/${l.steps}`
  return `${l.steps} bước`
}

// ---------------------------------------------------------------- course list

function lessonSearchCourseLabel(id: string) {
  const course = lessonSearchCourse(id)
  if (!course) return ''
  if (course.startsWith('goethe-')) return `Goethe ${course.slice(7).toUpperCase()} · `
  return `${course.toUpperCase().replace('-', ' ').replace(/^HSK(\d)/, 'HSK $1')} · `
}

function LessonSearchResults({ query, track }: { query: string; track: LessonSearchTrack | null }) {
  const params = new URLSearchParams({ q: query })
  if (track) params.set('track', track)
  const { data, error, loading, reload } = useApi<LessonStepHit[]>(`/learn/search?${params}`)
  if (loading) return <Loading>Đang tìm theo bước…</Loading>
  if (error) return <Failure error={error} retry={reload} />
  if (!data?.length) return (
    <Card>
      <p role="status">Không tìm thấy bước phù hợp. Thử tên dạng đề hoặc từ khóa trong bài.</p>
    </Card>
  )

  return (
    <Card>
      <p className="small muted" role="status">Đang hiển thị {data.length} bước phù hợp.</p>
      <ul className="tree__list lesson-search__results" aria-label="Kết quả tìm theo bước">
        {data.map((hit) => (
          <li key={lessonStepHref(hit)}>
            <Link className="tree__lesson" to={lessonStepHref(hit)}>
              <span className="tree__text">
                <strong>Bước {hit.step_index + 1}. {hit.step_title}</strong>
                <span className="small muted">
                  {lessonSearchCourseLabel(hit.lesson_id)}
                  {hit.lesson_title}
                </span>
                {hit.excerpt && <span className="small">{hit.excerpt}</span>}
              </span>
            </Link>
          </li>
        ))}
      </ul>
    </Card>
  )
}

export function LearnScreen() {
  useTitle('Bài học từng bước')
  const [params, setParams] = useSearchParams()
  const track = params.get('track') ?? ''
  const searchTrack = isLessonSearchTrack(track) ? track : null
  const canSearch = !track || searchTrack !== null
  const searchLabel = `Tìm theo bước trong ${searchTrack ? SEARCH_TRACK[searchTrack] : 'Goethe A1/A2, IELTS, DELF và HSK'}`
  const query = canSearch ? (params.get('q') ?? '').trim().slice(0, 400) : ''
  const [searchInput, setSearchInput] = useState(query)
  const { data, error, loading, reload } = useApi<LearnSummary[]>('/learn')

  useEffect(() => setSearchInput(query), [query])

  function setLessonFilters(nextTrack: string, nextQuery: string) {
    const next = new URLSearchParams()
    if (nextTrack) next.set('track', nextTrack)
    if (nextQuery && (!nextTrack || isLessonSearchTrack(nextTrack))) next.set('q', nextQuery)
    setParams(next)
  }

  const tracks = useMemo(() => {
    const m = new Map<string, { id: string; name: string; n: number; done: number }>()
    for (const l of data ?? []) {
      const t = m.get(l.track_id) ?? { id: l.track_id, name: l.track_name, n: 0, done: 0 }
      t.n++
      if (l.done) t.done++
      m.set(l.track_id, t)
    }
    return [...m.values()]
  }, [data])

  const shown = (data ?? []).filter((l) => !track || l.track_id === track)
  const done = shown.filter((l) => l.done).length
  const resume = (data ?? []).filter((l) => l.started && !l.done).sort((a, b) => b.step - a.step)[0]

  const rail = (
    <>
      <Card>
        <div className="stat">
          <span className="stat__n">
            {done}/{shown.length}
          </span>
          <span className="stat__label">bài đã học{track ? ' trong khoá này' : ''}</span>
        </div>
        <div className="pbar" aria-hidden="true">
          <div className="pbar__fill" style={{ width: `${shown.length ? (done / shown.length) * 100 : 0}%` }} />
        </div>
      </Card>
      {resume && (
        <Card>
          <h2 className="rail__h">Học tiếp</h2>
          <p>
            <Link to={`/learn/${resume.id}`}>{resume.title}</Link>
          </p>
          <p className="small muted">
            {resume.track_name}. {progressText(resume)}.
          </p>
        </Card>
      )}
      <Card>
        <h2 className="rail__h">Phím tắt</h2>
        <p className="small muted">Trong bài: phím mũi tên trái/phải để đổi bước, R để chạy lại. Ctrl K để tìm bài ở mọi nơi.</p>
      </Card>
    </>
  )

  return (
    <Page rail={rail}>
      <PageHeader title="Bài học từng bước" sub="Mỗi ý là một sơ đồ chạy từng bước, kèm lời giải thích ngắn." />
      {loading && <Loading>Đang tải bài học…</Loading>}
      {error && <Failure error={error} retry={reload} />}
      {data && data.length === 0 && (
        <Card>
          <p>Chưa có bài học từng bước nào.</p>
        </Card>
      )}
      {data && data.length > 0 && (
        <>
          <div className="chips">
            <button type="button" className={'chip-btn' + (!track ? ' chip-btn--on' : '')} aria-pressed={!track} onClick={() => setLessonFilters('', query)}>
              Tất cả ({data.length})
            </button>
            {tracks.map((t) => (
              <button key={t.id} type="button" className={'chip-btn' + (track === t.id ? ' chip-btn--on' : '')} aria-pressed={track === t.id} onClick={() => setLessonFilters(t.id, query)}>
                {t.name} ({t.done}/{t.n})
              </button>
            ))}
          </div>
          {canSearch && (
            <form className="lesson-search" role="search" aria-label="Tìm bước học" onSubmit={(event) => {
              event.preventDefault()
              const nextQuery = searchInput.trim()
              setSearchInput(nextQuery)
              setLessonFilters(track, nextQuery)
            }}>
              <input type="search" name="q" aria-label={searchLabel}
                placeholder={searchLabel} value={searchInput} maxLength={400}
                onChange={(event) => setSearchInput(event.target.value)} />
              <button type="submit" className="btn">Tìm theo bước</button>
              {query && <Link className="btn btn--quiet" to={track ? `/learn?track=${encodeURIComponent(track)}` : '/learn'}>Xóa tìm kiếm</Link>}
            </form>
          )}
          {query ? <LessonSearchResults key={`${track}:${query}`} query={query} track={searchTrack} />
          : (track ? [[tracks.find((t) => t.id === track)?.name ?? track, shown] as const] : tracks.map((t) => [t.name, shown.filter((l) => l.track_id === t.id)] as const)).map(([name, list]) => {
            const chapters = byChapter(list)
            const open = openChapters(chapters, list.length)
            return (
            <section key={name} className="lib-cat">
              {!track && <h2 className="lib-cat__title">{name}</h2>}
              {chapters.map(([chapter, items]) => (
                <details className="tree" key={chapter} open={open.has(chapter)}>
                  <summary>
                    <span>{chapter}</span>
                    <span className="small muted">
                      {items.filter((l) => l.done).length}/{items.length}
                    </span>
                  </summary>
                  <ul className="tree__list">
                    {items.map((l) => (
                      <li key={l.id}>
                        <Link className="tree__lesson" to={`/learn/${l.id}`}>
                          <span className={'tree__mark' + (l.done ? ' tree__mark--done' : '')} aria-hidden="true">
                            {l.done ? '✓' : ''}
                          </span>
                          <span className="tree__text">
                            <strong>{l.title}</strong>
                            <span className="small muted">{l.summary}</span>
                          </span>
                          <span className="tree__meta small muted">
                            {l.level ? `${LEVEL[l.level] ?? l.level} · ` : ''}
                            {l.minutes} phút · {progressText(l)}
                          </span>
                        </Link>
                      </li>
                    ))}
                  </ul>
                </details>
              ))}
            </section>
            )
          })}
        </>
      )}
    </Page>
  )
}

// ---------------------------------------------------------------- lesson player

/** Letters to tap and sentences to hear, each with its meaning. */
function Hearable({ step, lang }: { step: LearnStep; lang: string }) {
  return (
    <>
      {step.sounds && (
        <div className="article-pronunciation__samples hearable">
          {step.sounds.map((s) => (
            <SpeakBtn key={s.text} className="article-pronunciation__sample" text={s.say ?? s.text} lang={lang}>
              <strong lang={lang}>{s.text}</strong>
              {s.reading && <span className="small">{s.reading}</span>}
              <span className="small muted">{s.vi}</span>
            </SpeakBtn>
          ))}
        </div>
      )}
      {step.examples && (
        <ol className="hearable hearable__list" aria-label="Ví dụ">
          {step.examples.map((x) => (
            <li key={x.text}>
              <p>
                <strong lang={lang}>{x.text}</strong> <SpeakBtn text={x.say ?? x.text} lang={lang} />
              </p>
              {x.reading && <p className="small">{x.reading}</p>}
              <p>{x.vi}</p>
              {x.literal && <p className="small muted">Từng chữ: {x.literal}</p>}
            </li>
          ))}
        </ol>
      )}
    </>
  )
}

export function LessonScreen() {
  const { track, slug } = useParams()
  const location = useLocation()
  const { setStep: setChatStep } = useContext(CurrentLessonChat)
  const id = `${track}/${slug}`
  const { data: lesson, error, loading, reload, setData } = useApi<LearnLesson>(`/learn/${id}`)
  const { data: all, reload: reloadAll } = useApi<LearnSummary[]>(track ? `/learn?track=${encodeURIComponent(track)}` : null)
  useTitle(lesson?.title ?? 'Bài học')

  const [step, setStep] = useState(0)
  const [checked, setChecked] = useState<number[]>([])
  const [picked, setPicked] = useState<Record<number, number>>({})
  const [replay, setReplay] = useState(0)
  const [saving, setSaving] = useState(false)
  const [saved, setSaved] = useState(false)
  const [saveErr, setSaveErr] = useState<string | null>(null)

  useEffect(() => {
    if (!lesson) return
    setStep(lesson.started && !lesson.done ? Math.min(lesson.step, lesson.steps - 1) : 0)
    setChecked(lesson.checked)
    setPicked({})
    setSaved(false)
    setSaveErr(null)
  }, [lesson?.id]) // eslint-disable-line react-hooks/exhaustive-deps

  const n = lesson?.stepList.length ?? 0
  const hasQuiz = (lesson?.check.length ?? 0) > 0
  const quizStage = hasQuiz && step >= n // one extra stage after the last step
  const last = hasQuiz ? n : n - 1
  const chatStepTitle = lesson?.id === id && supportsLessonChat(id) && !quizStage ? lesson.stepList[step]?.title : undefined
  const chatLessonTitle = lesson?.title

  useEffect(() => {
    const value = new URLSearchParams(location.search).get('step')
    if (lesson?.id !== id || !value || !/^[1-9]\d*$/.test(value)) return
    const target = Number(value) - 1
    if (target < n) setStep(target)
  }, [id, lesson?.id, location.key, location.search, n])

  useEffect(() => {
    if (!chatStepTitle || !chatLessonTitle) return
    setChatStep({ lesson_id: id, step_index: step, lesson_title: chatLessonTitle, step_title: chatStepTitle })
    return () => setChatStep(null)
  }, [chatLessonTitle, chatStepTitle, id, setChatStep, step])

  const save = useCallback(
    (body: Record<string, unknown>) => {
      api(`/learn/${id}/progress`, { method: 'PUT', body }).catch(() => {
        /* progress is a convenience; the lesson keeps working */
      })
    },
    [id],
  )

  const go = useCallback(
    (to: number) => {
      if (!lesson) return
      const t = Math.max(0, Math.min(last, to))
      setStep(t)
      if (t < n) save({ step: t })
    },
    [lesson, last, n, save],
  )

  const finish = useCallback(async () => {
    if (!lesson || saving) return
    const allAnswered = hasQuiz && Object.keys(picked).length === lesson.check.length
    const score = allAnswered ? Math.round((lesson.check.filter((c, i) => picked[i] === c.answer).length / lesson.check.length) * 100) : null
    setSaving(true)
    setSaved(false)
    setSaveErr(null)
    try {
      await api(`/learn/${id}/progress`, { method: 'PUT', body: { step: Math.max(0, n - 1), done: true, quiz_score: score } })
      // Update the screen from what we just saved instead of re-fetching, which could race with the write.
      setData((l) => (l ? { ...l, done: true, started: true, step: Math.max(0, n - 1), quiz_score: score ?? l.quiz_score } : l))
      setSaved(true)
      reloadAll()
    } catch (e) {
      setSaveErr(errMsg(e))
    } finally {
      setSaving(false)
    }
  }, [hasQuiz, id, lesson, n, picked, reloadAll, saving, setData])

  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if (e.target instanceof HTMLElement && /^(INPUT|TEXTAREA|SELECT)$/.test(e.target.tagName)) return
      if (e.ctrlKey || e.metaKey || e.altKey) return
      if (e.key === 'ArrowRight') go(step + 1)
      else if (e.key === 'ArrowLeft') go(step - 1)
      else if (e.key.toLowerCase() === 'r') {
        setReplay((x) => x + 1)
        go(0)
      }
    }
    window.addEventListener('keydown', onKey)
    return () => window.removeEventListener('keydown', onKey)
  }, [go, step])

  function toggle(i: number) {
    const next = checked.includes(i) ? checked.filter((x) => x !== i) : [...checked, i]
    setChecked(next)
    save({ checked: next })
  }

  if (loading && !lesson) {
    return (
      <Page>
        <Loading>Đang tải bài học…</Loading>
      </Page>
    )
  }
  if (error || !lesson) {
    return (
      <Page>
        <Failure error={error ?? 'Không tìm thấy bài học.'} retry={reload} />
        <p>
          <Link to="/learn">Về danh sách bài học</Link>
        </p>
      </Page>
    )
  }

  const idx = Math.min(step, n - 1)
  const cur = lesson.stepList[idx]
  const nodes = lesson.diagram?.nodes ?? []
  const show = visibleAt(lesson.stepList, nodes, idx)
  const score = Object.keys(picked).length === lesson.check.length ? lesson.check.filter((c, i) => picked[i] === c.answer).length : null

  // With a diagram the explanation sits beside it. Without one it leads, so a phone shows it before the examples.
  const stepCard = (
    <Card className="stepcard">
      {!quizStage ? (
        <>
          <div className="stepcard__top">
            <span className="small muted">
              Bước {idx + 1}/{n}
            </span>
            {cur.tag && <span className={`tagchip tagchip--${cur.tag}`}>{TAG[cur.tag] ?? cur.tag}</span>}
          </div>
          <h2 className="stepcard__title">{cur.title}</h2>
          <Markdown text={cur.body} className="prose stepcard__body" />
          {cur.key && (
            <aside className="keyidea">
              <span className="keyidea__label">Ý chính</span>
              <p>{cur.key}</p>
            </aside>
          )}
          {chatStepTitle && (
            <button type="button" className="btn btn--quiet" onClick={() => window.dispatchEvent(new Event('open-chat'))}>
              Hỏi AI về bước này
            </button>
          )}
        </>
      ) : (
        <>
          <div className="stepcard__top">
            <span className="small muted">Kiểm tra nhanh</span>
            {score != null && (
              <span className="tagchip tagchip--recap">
                {score}/{lesson.check.length}
              </span>
            )}
          </div>
          {lesson.check.map((c, qi) => (
            <div className="miniq" key={qi}>
              <p>
                <strong>
                  {qi + 1}. {c.q}
                </strong>
              </p>
              <div className="quiz-options">
                {c.options.map((o, oi) => {
                  const done = picked[qi] != null
                  const cls = done ? (oi === c.answer ? ' quiz-opt--ok' : oi === picked[qi] ? ' quiz-opt--bad' : '') : ''
                  return (
                    <button key={oi} type="button" className={'quiz-opt' + cls} disabled={done} onClick={() => setPicked((p) => ({ ...p, [qi]: oi }))}>
                      {o}
                    </button>
                  )
                })}
              </div>
              {picked[qi] != null && c.why && <p className="small muted">{c.why}</p>}
            </div>
          ))}
        </>
      )}
      <div className="stepcard__nav">
        <button type="button" className="btn" onClick={() => go(step - 1)} disabled={step === 0}>
          Quay lại
        </button>
        {step < last ? (
          <button type="button" className="btn btn--primary" onClick={() => go(step + 1)}>
            {step + 1 < n ? `Tiếp: ${lesson.stepList[step + 1].title}` : 'Kiểm tra nhanh'}
          </button>
        ) : (
          <button type="button" className="btn btn--primary" onClick={() => void finish()} disabled={saving || (hasQuiz && score == null)}>
            {saving ? 'Đang lưu…' : saved ? 'Đã lưu ✓' : lesson.done ? 'Lưu lại' : 'Hoàn thành bài'}
          </button>
        )}
      </div>
      {saveErr && (
        <p className="red ui" role="alert">
          Chưa lưu được: {saveErr} Bấm lại để thử lần nữa.
        </p>
      )}
      {quizStage && hasQuiz && score == null && <p className="small muted">Trả lời hết các câu để lưu kết quả kiểm tra nhanh.</p>}
      <p className="small muted kbd">← → đổi bước · R chạy lại</p>
    </Card>
  )

  const rail = (
    <>
      {lesson.diagram && stepCard}

      {lesson.learn.length > 0 && (
        <Card>
          <h2 className="rail__h">Bạn sẽ học</h2>
          <ul className="checklist">
            {lesson.learn.map((t, i) => (
              <li key={i}>
                <label>
                  <input type="checkbox" checked={checked.includes(i)} onChange={() => toggle(i)} /> <span>{t}</span>
                </label>
              </li>
            ))}
          </ul>
        </Card>
      )}

      {all && all.length > 1 && (
        <Card>
          <h2 className="rail__h">Mục lục khoá</h2>
          {byChapter(all).map(([chapter, items]) => (
            <details className="tree tree--mini" key={chapter} open={items.some((l) => l.id === lesson.id)}>
              <summary>
                <span>{chapter}</span>
                <span className="small muted">
                  {items.filter((l) => l.done).length}/{items.length}
                </span>
              </summary>
              <ul className="tree__list">
                {items.map((l) => (
                  <li key={l.id}>
                    <Link className={'tree__mini' + (l.id === lesson.id ? ' tree__mini--on' : '')} to={`/learn/${l.id}`}>
                      <span className={'tree__mark' + (l.done ? ' tree__mark--done' : '')} aria-hidden="true">
                        {l.done ? '✓' : ''}
                      </span>
                      {l.title}
                    </Link>
                  </li>
                ))}
              </ul>
            </details>
          ))}
        </Card>
      )}
    </>
  )

  return (
    <Page rail={rail}>
      <p className="small muted crumbs">
        <Link to="/learn">Bài học</Link> / <Link to={`/learn?track=${lesson.track_id}`}>{lesson.track_name}</Link> / {lesson.chapter}
      </p>
      <PageHeader title={lesson.title} sub={lesson.summary} />
      <ContentConnections key={lesson.id} type="learn" id={lesson.id} />
      <div className="pills">
        <span className="pill">{lesson.minutes} phút</span>
        {lesson.level && <span className="pill">{LEVEL[lesson.level] ?? lesson.level}</span>}
        <span className="pill">{n} bước</span>
        {lesson.done && <span className={'pill' + (lesson.quiz_score != null && lesson.quiz_score < 70 ? '' : ' pill--ok')}>{progressText(lesson)}</span>}
      </div>
      {lesson.done && lesson.quiz_score != null && lesson.quiz_score < 70 && <Card>
        <p><strong>Cần luyện thêm.</strong> Bạn đã hoàn thành bài, nhưng kiểm tra nhanh đạt {lesson.quiz_score}%. Hãy xem lại giải thích và thử lại; hoàn thành bài chưa có nghĩa là đã nắm vững.</p>
        <button type="button" className="btn" onClick={() => { setPicked({}); setStep(n) }}>Làm lại kiểm tra nhanh</button>
      </Card>}

      {!lesson.diagram && stepCard}
      {(lesson.diagram || !quizStage) && (
        <section className={'stage' + (lesson.diagram ? '' : ' stage--plain')} aria-label={lesson.diagram ? 'Sơ đồ' : 'Ví dụ'}>
          {lesson.diagram ? (
            <Diagram key={replay} nodes={nodes} edges={lesson.diagram.edges} show={show} flow={cur.flow} focus={cur.focus} label={`Sơ đồ: ${cur.title}`} />
          ) : (
            !cur.examples && !cur.sounds && <div className="stage__empty muted">Bài này không có sơ đồ.</div>
          )}
          <Hearable step={cur} lang={lesson.track_id} />
          {cur.note && <p className="stage__note small">{cur.note}</p>}
          <div className="stage__tools">
            <button
              type="button"
              className="btn btn--quiet"
              onClick={() => {
                setReplay((x) => x + 1)
                go(0)
              }}
            >
              Chạy lại từ đầu
            </button>
          </div>
        </section>
      )}

      <ol className="stepbar" aria-label="Các bước">
        {lesson.stepList.map((s, i) => (
          <li key={i}>
            <button type="button" className={'stepbar__dot' + (i === idx && !quizStage ? ' stepbar__dot--on' : i <= lesson.step || i < step ? ' stepbar__dot--seen' : '')} onClick={() => go(i)} aria-label={`Bước ${i + 1}: ${s.title}`} aria-current={i === idx && !quizStage ? 'step' : undefined}>
              {i + 1}
            </button>
            <span className="stepbar__name">{s.title}</span>
          </li>
        ))}
      </ol>

      <PracticeEvidence key={`practice:${lesson.id}`} lessonId={lesson.id} objectives={lesson.learn} />

      <div className="article-nav">
        {lesson.prev && <Link to={`/learn/${lesson.prev.id}`}>← {lesson.prev.title}</Link>}
        {lesson.next && (
          <Link className="article-nav__next" to={`/learn/${lesson.next.id}`}>
            {lesson.next.title} →
          </Link>
        )}
      </div>
    </Page>
  )
}
