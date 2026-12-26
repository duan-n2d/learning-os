import { useCallback, useEffect, useMemo, useRef, useState } from 'react'
import { Link } from 'react-router'
import type { WordBatch, WordCard, WordExtra, WordLookupResult } from '../../shared/types'
import { lookupContexts } from '../../shared/language-lookup'
import { Card, Page, PageHeader } from '../components/Page'
import { Failure, InlineError, Loading, Markdown, speak } from '../components/bits'
import { api, errMsg } from '../lib/api'
import { useTitle } from '../lib/hooks'

type Step = 'study' | 'test' | 'quiz' | 'done'
type Mark = 'ok' | 'again'

interface QuizItem {
  id: string
  kind: 'meaning' | 'cloze'
  prompt: string
  hint?: string
  options: string[]
  answer: number
}

const TRACK_KEY = 'words.track'
const readTrack = () => {
  try {
    return localStorage.getItem(TRACK_KEY) ?? ''
  } catch {
    return ''
  }
}

const shuffle = <T,>(a: T[]): T[] => {
  const r = a.slice()
  for (let i = r.length - 1; i > 0; i--) {
    const j = Math.floor(Math.random() * (i + 1))
    ;[r[i], r[j]] = [r[j], r[i]]
  }
  return r
}

/** The target-language part of "sentence (bản dịch)", for the speech engine. */
const spoken = (s: string) => s.split(/\s*[(（]/)[0].trim()

function ipaLang(lang: string) {
  return lang.startsWith('zh') ? 'zh-Latn-pinyin' : `${lang.slice(0, 2)}-fonipa`
}

function buildQuiz(words: WordCard[]): QuizItem[] {
  const items: QuizItem[] = []
  if (words.length >= 2) {
    for (const w of words) {
      const others = shuffle(words.filter((x) => x.id !== w.id && x.back !== w.back)).slice(0, 3)
      const options = shuffle([w.back, ...others.map((o) => o.back)])
      items.push({ id: w.id + ':m', kind: 'meaning', prompt: w.front, hint: w.reading ?? undefined, options, answer: options.indexOf(w.back) })
    }
  }
  if (words.length >= 3) {
    for (const w of words) {
      const ex = w.example ? spoken(w.example) : ''
      const at = ex.toLowerCase().indexOf(w.front.toLowerCase())
      if (!ex || at < 0) continue
      const blanked = ex.slice(0, at) + '_____' + ex.slice(at + w.front.length)
      const others = shuffle(words.filter((x) => x.id !== w.id)).slice(0, 3)
      const options = shuffle([w.front, ...others.map((o) => o.front)])
      items.push({ id: w.id + ':c', kind: 'cloze', prompt: blanked, hint: w.back, options, answer: options.indexOf(w.front) })
    }
  }
  return shuffle(items)
}

function Chips({ label, items }: { label: string; items?: string[] }) {
  if (!items?.length) return null
  return (
    <div className="word__line">
      <span className="word__label">{label}</span>
      <span className="word__chips">
        {items.map((s) => (
          <span className="word__chip" key={s}>
            {s}
          </span>
        ))}
      </span>
    </div>
  )
}

function Extra({ x }: { x: WordExtra }) {
  return (
    <div className="word__extra">
      {x.def_en && (
        <p className="word__def">
          {x.pos && <span className="word__pos">{x.pos}</span>} {x.def_en}
        </p>
      )}
      {!x.def_en && x.pos && (
        <p className="word__def">
          <span className="word__pos">{x.pos}</span>
        </p>
      )}
      <Chips label="Hay đi cùng" items={x.collocations} />
      <Chips label="Đồng nghĩa" items={x.synonyms} />
      <Chips label="Trái nghĩa" items={x.antonyms} />
      <Chips label="Cùng họ từ" items={x.family} />
      {x.examples?.map((e) => (
        <p className="example" key={e}>
          {e}
        </p>
      ))}
      {x.tip && <p className="word__tip">Mẹo nhớ: {x.tip}</p>}
    </div>
  )
}

function SpeakBtn({ text, lang, label = 'Nghe' }: { text: string; lang: string; label?: string }) {
  const [missing, setMissing] = useState(false)
  return (
    <>
    <button
      type="button"
      className="btn btn--quiet word__speak"
      aria-label={`${label}: ${text}`}
      onClick={() => {
        setMissing(!speak(text, lang))
      }}
    >
      {label}
    </button>
    {missing && <span className="small muted" role="status">Chưa có giọng đọc cục bộ.</span>}
    </>
  )
}

export function WordsScreen() {
  useTitle('5 từ mới')
  const [track, setTrack] = useState(readTrack)
  const [batch, setBatch] = useState<WordBatch | null>(null)
  const [words, setWords] = useState<WordCard[]>([])
  const [error, setError] = useState<string | null>(null)
  const [loading, setLoading] = useState(true)
  const [step, setStep] = useState<Step>('study')
  const [idx, setIdx] = useState(0)
  const [flipped, setFlipped] = useState(false)
  const [marks, setMarks] = useState<Record<string, Mark>>({})
  const [quiz, setQuiz] = useState<QuizItem[]>([])
  const [qi, setQi] = useState(0)
  const [picked, setPicked] = useState<number | null>(null)
  const [score, setScore] = useState(0)
  const [busy, setBusy] = useState<string | null>(null)
  const [actionErr, setActionErr] = useState<string | null>(null)
  const shownAt = useRef(Date.now())

  const load = useCallback(async () => {
    setLoading(true)
    setError(null)
    try {
      const b = await api<WordBatch>(`/words?n=5${track ? `&track=${encodeURIComponent(track)}` : ''}`)
      setBatch(b)
      setWords(b.words)
      setStep('study')
      setIdx(0)
      setFlipped(false)
      setMarks({})
      setQuiz([])
      setQi(0)
      setPicked(null)
      setScore(0)
      setActionErr(null)
    } catch (e) {
      setError(errMsg(e))
    } finally {
      setLoading(false)
    }
  }, [track])

  useEffect(() => {
    void load()
  }, [load])

  function chooseTrack(id: string) {
    try {
      localStorage.setItem(TRACK_KEY, id)
    } catch {
      /* the choice just is not remembered */
    }
    setTrack(id)
  }

  async function enrichAll() {
    const need = words.filter((w) => !w.extra).map((w) => w.id)
    if (!need.length) return
    setBusy('enrich')
    setActionErr(null)
    try {
      const res = await api<{ extras: Record<string, WordExtra> }>('/words/enrich', { method: 'POST', body: { ids: need } })
      setWords((ws) => ws.map((w) => (res.extras[w.id] ? { ...w, extra: res.extras[w.id] } : w)))
    } catch (e) {
      setActionErr(errMsg(e))
    } finally {
      setBusy(null)
    }
  }

  async function mark(w: WordCard, m: Mark) {
    setBusy('mark')
    setActionErr(null)
    try {
      await api(`/review/${w.id}`, { method: 'POST', body: { rating: m === 'ok' ? 3 : 1, duration_ms: Date.now() - shownAt.current } })
      setMarks((x) => ({ ...x, [w.id]: m }))
      if (idx + 1 < words.length) {
        setIdx(idx + 1)
        setFlipped(false)
        shownAt.current = Date.now()
      } else {
        const q = buildQuiz(words)
        setQuiz(q)
        setStep(q.length ? 'quiz' : 'done')
        setBatch((b) => (b ? { ...b, reviewed_today: b.reviewed_today + words.length } : b))
      }
    } catch (e) {
      setActionErr(errMsg(e))
    } finally {
      setBusy(null)
    }
  }

  function answer(i: number) {
    if (picked !== null) return
    setPicked(i)
    if (i === quiz[qi].answer) setScore((s) => s + 1)
  }

  function nextQuiz() {
    setPicked(null)
    if (qi + 1 < quiz.length) setQi(qi + 1)
    else setStep('done')
  }

  const remembered = useMemo(() => Object.values(marks).filter((m) => m === 'ok').length, [marks])
  const missing = words.filter((w) => !w.extra).length
  const cur = words[idx]

  const rail = (
    <>
      <Card>
        <h2 className="rail__h">Khoá học</h2>
        {!track && batch?.track && (
          <p className="small muted">Lượt này: {batch.tracks.find((t) => t.id === batch.track)?.name}. Mỗi lượt cùng một ngôn ngữ.</p>
        )}
        <div className="chips">
          <button type="button" className={'chip-btn' + (!track ? ' chip-btn--on' : '')} onClick={() => chooseTrack('')}>
            Ngẫu nhiên
          </button>
          {(batch?.tracks ?? []).map((t) => (
            <button key={t.id} type="button" className={'chip-btn' + (track === t.id ? ' chip-btn--on' : '')} onClick={() => chooseTrack(t.id)}>
              {t.name}
            </button>
          ))}
        </div>
      </Card>
      {batch && (
        <Card>
          <div className="stat">
            <span className="stat__n">{batch.reviewed_today}</span>
            <span className="stat__label">lượt học hôm nay</span>
          </div>
          <dl className="facts">
            <dt>Từ đến hạn ôn</dt>
            <dd>{batch.due_total}</dd>
            <dt>Từ mới còn lại</dt>
            <dd>{batch.new_total}</dd>
          </dl>
        </Card>
      )}
      <AddWord tracks={batch?.tracks ?? []} defaultTrack={track} onAdded={() => void load()} />
    </>
  )

  return (
    <Page rail={rail}>
      <PageHeader
        title="5 từ mỗi lần"
        sub="Xem, tự kiểm tra, rồi làm quiz nhỏ. Từ đến hạn ôn được ưu tiên, sau đó mới tới từ mới."
        actions={
          <button type="button" className="btn" onClick={() => void load()} disabled={loading}>
            Lấy 5 từ khác
          </button>
        }
      />
      <LookupWord tracks={batch?.tracks ?? []} defaultTrack={track || batch?.track || ''} onAdded={() => void load()} />
      {loading && <Loading>Đang chọn 5 từ cho bạn…</Loading>}
      {error && <Failure error={error} retry={() => void load()} />}

      {!loading && !error && words.length === 0 && (
        <Card>
          <p>Không còn từ nào để học ở khoá này. Chọn khoá khác hoặc thêm từ mới ở cột bên phải.</p>
        </Card>
      )}

      {!loading && !error && words.length > 0 && (
        <>
          <ol className="steps" aria-label="Các bước">
            {(['study', 'test', 'quiz', 'done'] as Step[]).map((s, i) => (
              <li key={s} className={step === s ? 'steps__on' : ''} aria-current={step === s ? 'step' : undefined}>
                {i + 1}. {{ study: 'Xem', test: 'Tự kiểm tra', quiz: 'Quiz', done: 'Kết quả' }[s]}
              </li>
            ))}
          </ol>

          {step === 'study' && (
            <>
              <div className="word-list">
                {words.map((w) => (
                  <article className="word" key={w.id} lang={w.lang}>
                    <header className="word__head">
                      <h2 className="word__front">{w.front}</h2>
                      <SpeakBtn text={w.front} lang={w.lang} />
                      <span className="word__meta">{w.kind === 'due' ? 'Đến hạn ôn' : 'Từ mới'}</span>
                    </header>
                    {w.reading && (
                      <p className="word__ipa" lang={ipaLang(w.lang)}>
                        {w.reading}
                      </p>
                    )}
                    <div className="word__meaning">
                      <Markdown text={w.back} className="prose" />
                    </div>
                    {w.han_viet && <p className="ui">Âm Hán Việt: {w.han_viet}</p>}
                    {w.example && (
                      <p className="example">
                        {w.example} <SpeakBtn text={spoken(w.example)} lang={w.lang} label="Nghe câu" />
                      </p>
                    )}
                    {w.extra && <Extra x={w.extra} />}
                  </article>
                ))}
              </div>
              <InlineError error={actionErr} />
              <div className="inline">
                <button
                  type="button"
                  className="btn btn--primary"
                  onClick={() => {
                    setStep('test')
                    shownAt.current = Date.now()
                  }}
                >
                  Tự kiểm tra
                </button>
                {missing > 0 && (
                  <button type="button" className="btn" onClick={() => void enrichAll()} disabled={busy === 'enrich'}>
                    {busy === 'enrich' ? 'Đang hỏi AI…' : `Bổ sung cụm hay đi cùng, đồng nghĩa, họ từ (AI, ${missing} từ)`}
                  </button>
                )}
              </div>
            </>
          )}

          {step === 'test' && cur && (
            <section className="word word--test" lang={cur.lang} aria-live="polite">
              <p className="small muted">
                Từ {idx + 1}/{words.length}. Nhớ nghĩa trước rồi mới lật.
              </p>
              <header className="word__head">
                <h2 className="word__front">{cur.front}</h2>
                <SpeakBtn text={cur.front} lang={cur.lang} />
              </header>
              {cur.reading && (
                <p className="word__ipa" lang={ipaLang(cur.lang)}>
                  {cur.reading}
                </p>
              )}
              {!flipped ? (
                <button type="button" className="btn btn--primary btn--wide" onClick={() => setFlipped(true)}>
                  Lật xem nghĩa
                </button>
              ) : (
                <>
                  <div className="word__meaning">
                    <Markdown text={cur.back} className="prose" />
                  </div>
                  {cur.example && <p className="example">{cur.example}</p>}
                  <InlineError error={actionErr} />
                  <div className="inline">
                    <button type="button" className="btn btn--danger" disabled={busy === 'mark'} onClick={() => void mark(cur, 'again')}>
                      Chưa nhớ
                    </button>
                    <button type="button" className="btn btn--primary" disabled={busy === 'mark'} onClick={() => void mark(cur, 'ok')}>
                      Đã nhớ
                    </button>
                  </div>
                  <p className="small muted">Từ chưa nhớ sẽ quay lại sớm; từ đã nhớ giãn dần lịch ôn.</p>
                </>
              )}
            </section>
          )}

          {step === 'quiz' && quiz[qi] && (
            <section className="word word--test" aria-live="polite">
              <p className="small muted">
                Câu {qi + 1}/{quiz.length}. {quiz[qi].kind === 'meaning' ? 'Chọn nghĩa đúng.' : 'Điền từ vào chỗ trống.'}
              </p>
              <h2 className="word__front" lang={quiz[qi].kind === 'meaning' ? words[0]?.lang : words[0]?.lang}>
                {quiz[qi].prompt}
              </h2>
              {quiz[qi].hint && <p className="muted">{quiz[qi].kind === 'cloze' ? `Nghĩa: ${quiz[qi].hint}` : quiz[qi].hint}</p>}
              <div className="quiz-options">
                {quiz[qi].options.map((o, i) => {
                  const done = picked !== null
                  const cls = done ? (i === quiz[qi].answer ? ' quiz-opt--ok' : i === picked ? ' quiz-opt--bad' : '') : ''
                  return (
                    <button key={o} type="button" className={'quiz-opt' + cls} disabled={done} onClick={() => answer(i)}>
                      {o}
                    </button>
                  )
                })}
              </div>
              {picked !== null && (
                <button type="button" className="btn btn--primary" onClick={nextQuiz}>
                  {qi + 1 < quiz.length ? 'Câu tiếp' : 'Xem kết quả'}
                </button>
              )}
            </section>
          )}

          {step === 'done' && (
            <Card>
              <h2>Xong 5 từ</h2>
              <p>
                Đã nhớ <strong>{remembered}</strong>/{words.length} từ.
                {quiz.length > 0 && (
                  <>
                    {' '}
                    Quiz đúng <strong>{score}</strong>/{quiz.length}.
                  </>
                )}
              </p>
              <ul className="word-recap">
                {words.map((w) => (
                  <li key={w.id}>
                    <span className={marks[w.id] === 'ok' ? 'word-recap__ok' : 'word-recap__again'}>{marks[w.id] === 'ok' ? 'Đã nhớ' : 'Chưa nhớ'}</span> {w.front}
                  </li>
                ))}
              </ul>
              <div className="inline">
                <button type="button" className="btn btn--primary" onClick={() => void load()}>
                  5 từ tiếp theo
                </button>
                <Link className="btn" to="/review">
                  Ôn thẻ đến hạn
                </Link>
              </div>
            </Card>
          )}
        </>
      )}
    </Page>
  )
}

function LookupWord({ tracks, defaultTrack, onAdded }: { tracks: { id: string; name: string; lang: string }[]; defaultTrack: string; onAdded: () => void }) {
  const [term, setTerm] = useState('')
  const [context, setContext] = useState('daily')
  const [trackId, setTrackId] = useState('')
  const [result, setResult] = useState<WordLookupResult | null>(null)
  const [busy, setBusy] = useState(false)
  const [saving, setSaving] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [saved, setSaved] = useState(false)
  const lookupSeq = useRef(0)
  const selectedTrack = trackId || (tracks.some((t) => t.id === defaultTrack) ? defaultTrack : tracks[0]?.id) || ''
  const selectedLanguage = tracks.find((t) => t.id === selectedTrack)?.lang ?? ''
  const contexts = selectedLanguage ? lookupContexts(selectedLanguage) : []
  const selectedContext = contexts.some((option) => option.id === context) ? context : contexts[0]?.id ?? 'daily'

  async function lookup(e: React.FormEvent) {
    e.preventDefault()
    if (!selectedTrack || term.trim().length < 2) return
    const requestId = ++lookupSeq.current
    setBusy(true)
    setResult(null)
    setSaved(false)
    setError(null)
    try {
      const draft = await api<WordLookupResult>('/words/lookup', { method: 'POST', body: { track_id: selectedTrack, term: term.trim(), context: selectedContext } })
      if (lookupSeq.current === requestId) setResult(draft)
    } catch (e2) { if (lookupSeq.current === requestId) setError(errMsg(e2)) }
    finally { if (lookupSeq.current === requestId) setBusy(false) }
  }

  function invalidateLookup() {
    lookupSeq.current++
    setResult(null)
    setBusy(false)
    setError(null)
    setSaved(false)
  }

  async function save() {
    if (!result || result.existing) return
    setSaving(true)
    setError(null)
    try {
      await api('/words', { method: 'POST', body: { track_id: selectedTrack, front: result.front, back: result.back, reading: result.reading, han_viet: result.han_viet, example: result.example, extra: result.extra } })
      setSaved(true)
      onAdded()
    } catch (e) { setError(errMsg(e)) }
    finally { setSaving(false) }
  }

  return <Card>
    <h2 className="section-title">Tra từ theo ngữ cảnh</h2>
    {tracks.length === 0 && <p className="small muted">Thêm một khóa ngoại ngữ để tra từ theo ngữ cảnh.</p>}
    <form className="stack measure" onSubmit={(e) => void lookup(e)}>
      <label className="field"><span>Từ hoặc cụm từ</span><input className="input" value={term} onChange={(e) => { setTerm(e.target.value); invalidateLookup() }} placeholder={selectedLanguage.startsWith('zh') ? 'Ví dụ: 学习' : selectedLanguage.startsWith('de') ? 'Ví dụ: die Erfahrung' : selectedLanguage.startsWith('fr') ? 'Ví dụ: apprendre' : 'Ví dụ: significant increase'} maxLength={100} /></label>
      <label className="field"><span>Khóa ngoại ngữ</span><select className="select" value={selectedTrack} onChange={(e) => { setTrackId(e.target.value); setContext('daily'); invalidateLookup() }}>{tracks.map((t) => <option key={t.id} value={t.id}>{t.name}</option>)}</select></label>
      <label className="field"><span>Dùng trong</span><select className="select" value={selectedContext} onChange={(e) => { setContext(e.target.value); invalidateLookup() }}>{contexts.map((option) => <option key={option.id} value={option.id}>{option.label}</option>)}</select></label>
      <button type="submit" className="btn" disabled={busy || !selectedTrack || term.trim().length < 2}>{busy ? 'Đang tra bằng AI…' : 'Tra cách dùng'}</button>
    </form>
    <InlineError error={error} />
    {result && <div className="stack measure" aria-live="polite">
      <p><strong lang={selectedLanguage}>{result.front}</strong> <SpeakBtn text={result.front} lang={selectedLanguage} />{result.reading ? <span lang={ipaLang(selectedLanguage)}> · {result.reading}</span> : null} — {result.back}</p>
      {result.han_viet && <p>Âm Hán Việt: {result.han_viet}</p>}
      <p><strong>Ví dụ:</strong> {result.example}</p>
      <p><strong>Cách dùng:</strong> {result.context_note}</p>
      <p><strong>Lỗi hay gặp:</strong> {result.common_mistake}</p>
      {result.extra?.collocations?.length ? <p><strong>Cụm thường gặp:</strong> {result.extra.collocations.join(', ')}</p> : null}
      <p className="small muted">Gợi ý do AI tạo để luyện tập; kiểm tra nghĩa và ví dụ trước khi lưu.</p>
      {result.existing ? <Link className="btn" to={`/decks/${result.existing.deck_id}`}>Từ này đã có · mở bộ thẻ</Link> :
        <button type="button" className="btn btn--primary" onClick={() => void save()} disabled={saving || saved}>{saved ? 'Đã lưu vào Từ của tôi' : saving ? 'Đang lưu…' : 'Lưu vào Từ của tôi'}</button>}
    </div>}
  </Card>
}

function AddWord({ tracks, defaultTrack, onAdded }: { tracks: { id: string; name: string }[]; defaultTrack: string; onAdded: () => void }) {
  const [front, setFront] = useState('')
  const [back, setBack] = useState('')
  const [trackId, setTrackId] = useState(defaultTrack)
  const [busy, setBusy] = useState(false)
  const [err, setErr] = useState<string | null>(null)
  const [ok, setOk] = useState<string | null>(null)
  const tid = trackId || tracks[0]?.id || ''

  async function submit(e: React.FormEvent) {
    e.preventDefault()
    if (!front.trim() || !tid) return
    setBusy(true)
    setErr(null)
    setOk(null)
    try {
      await api('/words', { method: 'POST', body: { track_id: tid, front: front.trim(), back: back.trim() } })
      setOk(`Đã thêm "${front.trim()}".`)
      setFront('')
      setBack('')
      onAdded()
    } catch (e2) {
      setErr(errMsg(e2))
    } finally {
      setBusy(false)
    }
  }

  return (
    <Card>
      <h2 className="rail__h">Thêm từ bạn gặp</h2>
      <form className="stack" onSubmit={submit}>
        <label className="field">
          <span>Khoá</span>
          <select value={tid} onChange={(e) => setTrackId(e.target.value)}>
            {tracks.map((t) => (
              <option key={t.id} value={t.id}>
                {t.name}
              </option>
            ))}
          </select>
        </label>
        <label className="field">
          <span>Từ hoặc cụm từ</span>
          <input value={front} onChange={(e) => setFront(e.target.value)} maxLength={200} />
        </label>
        <label className="field">
          <span>Nghĩa (bỏ trống để AI điền)</span>
          <input value={back} onChange={(e) => setBack(e.target.value)} maxLength={500} />
        </label>
        <InlineError error={err} />
        {ok && <p className="ui">{ok}</p>}
        <button className="btn" type="submit" disabled={busy || !front.trim()}>
          {busy ? 'Đang thêm…' : 'Thêm vào Từ của tôi'}
        </button>
      </form>
    </Card>
  )
}
