import { SPEECH_LANG_NAME, pickVoice, type SpeechLang, type SpeechSegment } from './speech.ts'

export const langNames = (langs: SpeechLang[]) => langs.map((l) => SPEECH_LANG_NAME[l]).join(', ')
export type SpeechOwner = symbol
type Run = { owner: SpeechOwner; synth: SpeechSynthesis; utterances: SpeechSynthesisUtterance[]; done: (error?: string) => void }

// Keep strong utterance references until completion. All app speech goes through this controller.
let current: Run | null = null
function settle(run: Run, cancel: boolean, error?: string) {
  if (current !== run) return
  current = null // synchronous or delayed canceled events must not complete a different run
  try { if (cancel) run.synth.cancel() } finally { run.done(error) }
}

export function stopAllReading() {
  if (current) settle(current, true)
}

export function stopReading(owner: SpeechOwner) {
  if (current?.owner === owner) settle(current, true)
}

export function readAloud(owner: SpeechOwner, segments: SpeechSegment[], done: (error?: string) => void = () => {}): { started: boolean; note: string } {
  const synth = window.speechSynthesis
  if (!synth || typeof SpeechSynthesisUtterance === 'undefined') return { started: false, note: 'Trình duyệt không hỗ trợ giọng đọc cục bộ.' }
  let voices: SpeechSynthesisVoice[] = []
  try { voices = synth.getVoices() } catch { /* no trusted voices; fail closed */ }
  const langs = [...new Set(segments.map((s) => s.lang))]
  const chosen = new Map(langs.map((lang) => [lang, pickVoice(voices, lang)]))
  const missing = langs.filter((l) => !chosen.get(l))
  // An empty or incomplete voice list is not permission to use the browser default.
  // Construct utterances only for explicit localService voices.
  const say = segments.filter((s) => chosen.get(s.lang))
  const note = missing.length ? `Máy chưa có giọng đọc cục bộ tiếng ${langNames(missing)}${say.length ? ', nên phần đó được bỏ qua' : ''}. Hãy cài giọng trên thiết bị và thử lại.` : ''
  if (!say.length) {
    stopReading(owner)
    return { started: false, note }
  }
  if (current) settle(current, true)
  const run: Run = { owner, synth, utterances: [], done }
  const failure = 'Không đọc được đoạn này. Hãy thử lại.'
  current = run
  try {
    run.utterances = say.map((s) => {
      const u = new SpeechSynthesisUtterance(s.text)
      u.lang = s.lang
      u.voice = chosen.get(s.lang)! // guarded by say; never null
      u.rate = 0.9
      u.onerror = (e) => settle(run, true, e.error === 'canceled' || e.error === 'interrupted' ? undefined : failure)
      return u
    })
    run.utterances[run.utterances.length - 1].onend = () => settle(run, false)
    for (const u of run.utterances) {
      if (current !== run) break
      synth.speak(u)
    }
  } catch {
    settle(run, true, failure)
    return { started: false, note: failure }
  }
  return { started: current === run, note }
}
