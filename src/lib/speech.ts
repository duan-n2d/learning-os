/** Decide which language each part of a text is in, and which device voice may read it. No DOM here, so tests can import it. */

export type SpeechLang = 'vi-VN' | 'en-US' | 'fr-FR' | 'de-DE' | 'zh-CN'
/** `marked`: emphasised or quoted in the page, which is how lessons set off foreign words inside Vietnamese prose. */
export type SpeechPiece = { text: string; marked?: boolean }
export type SpeechSegment = { text: string; lang: SpeechLang }
type Voice = Pick<SpeechSynthesisVoice, 'lang' | 'name' | 'default' | 'localService'>

const LANGS: Record<string, SpeechLang> = { vi: 'vi-VN', en: 'en-US', fr: 'fr-FR', de: 'de-DE', zh: 'zh-CN' }
export const SPEECH_LANG_NAME: Record<SpeechLang, string> = { 'vi-VN': 'Việt', 'en-US': 'Anh', 'fr-FR': 'Pháp', 'de-DE': 'Đức', 'zh-CN': 'Trung' }

/** Track id ("de") or BCP 47 tag ("zh-Hans", "de_DE") to a language this app reads. */
export function speechLang(tag: string | null | undefined): SpeechLang | null {
  return LANGS[(tag ?? '').toLowerCase().split(/[-_]/)[0]] ?? null
}

const HAN = /\p{Script=Han}/u
const HAN_RUN = /[\p{Script=Han}][\p{Script=Han}\d\s，。！？、；：（）“”《》…]*/gu
// Letters no other language here uses. â ê ô é è à are shared with French, so they do not count.
const VI_ONLY = /[ăđơưãĩõũỹảẻỉỏủỷạẹịọụỵấầẩẫậắằẳẵặếềểễệốồổỗộớờởỡợứừửữự]/iu
const PINYIN_MARK = /[āēīōūǖǎěǐǒǔǚǘǜ]/iu
const PINYIN_WORD = /^(?:(?:zh|ch|sh|[bpmfdtnlgkhjqxrzcsyw])?[aeiouüàáèéìíòóùúāēīōūǖǎěǐǒǔǚǘǜ]+(?:ng|n|r)?)+$/iu
const VI_SYLLABLE = /^(ngh?|nh|ph|th|tr|ch|gi|gh|kh|qu|[bcdghklmnprstvx])?[aeiouyàáèéìíòóùúýâêô]{1,3}(ng|nh|ch|[cmnpt])?$/iu
const OWN_LETTERS: Partial<Record<SpeechLang, RegExp>> = { 'de-DE': /[äöüß]/iu, 'fr-FR': /[çœëîïû]|(?<!\p{L})(?:[cdjlmnst]|qu)['’]\p{L}/iu }
const words = (s: string) => new Set(s.split(' '))
const COMMON: Partial<Record<SpeechLang, Set<string>>> = {
  'vi-VN': words('và là có không thì khi cho trong hai ba anh em câu bài này nào sao rồi tôi bên nghe theo thêm hay cô ông bà con nhà làm ngày vào lên tranh nghe sang sai'),
  'en-US': words('the a an and is are of to in for with on at you i he she it we they this that not do does have has what when where how was were be or but can hello please'),
  'fr-FR': words('le la les un une des et est ne pas je tu il elle nous vous on du de au aux à avec pour dans qui que où quand bonjour merci sont suis très mon ma mes ton ta son sa ce cette ça ou mais salut là'),
  'de-DE': words('der die das und ist nicht ein eine einen ich du er sie es wir ihr mit für auf zu von im am um bitte hallo danke wann wo was wie haben hast habe hat bin bist sind kann kannst dem den mein meine dein deine sehr gut uhr nach bei aber oder kein keine'),
}

function classify(text: string, hint: SpeechLang | null, marked: boolean): SpeechLang {
  if (VI_ONLY.test(text)) return 'vi-VN'
  if (PINYIN_MARK.test(text)) return 'zh-CN'
  const tokens = text.toLowerCase().match(/\p{L}+/gu) ?? []
  const score = (lang: SpeechLang) => tokens.filter((w) => COMMON[lang]?.has(w)).length + (OWN_LETTERS[lang]?.test(text) ? 2 : 0)
  const vi = score('vi-VN')
  const own = hint && hint !== 'vi-VN' ? score(hint) : 0
  // Another language needs clear evidence before it overrides the course language.
  const [other, otherScore] = (['en-US', 'fr-FR', 'de-DE'] as const)
    .filter((lang) => lang !== hint)
    .map((lang) => [lang, score(lang)] as const)
    .sort((a, b) => b[1] - a[1])[0]
  if (otherScore >= 2 && otherScore > own + 1 && otherScore > vi) return other
  if (vi !== own) return vi > own ? 'vi-VN' : hint!
  if (marked && hint) return hint
  if (tokens.every((w) => VI_SYLLABLE.test(w))) return 'vi-VN'
  return hint ?? (otherScore > 0 ? other : 'en-US')
}

/** Break a line where the language is likely to change: brackets, quotes and sentence ends. */
function chunks(line: string) {
  return line.match(/\([^()]*\)|[“"«][^”"»]*[”"»]|(?:[^("“«.!?…:;]|[.!?…:;](?!\s|$))+(?:[.!?…:;]+(?=\s|$))?|[^\s]/gu) ?? []
}

/** Chrome stops its online voices after about 15 seconds, so long passages go in short utterances. */
function shorten(text: string, max = 180) {
  const out: string[] = []
  let rest = text
  while (rest.length > max) {
    const head = rest.slice(0, max)
    const stop = Math.max(...['. ', '! ', '? ', '。', '！', '？', ', ', '，'].map((p) => head.lastIndexOf(p) + 1))
    const cut = stop > max / 3 ? stop : Math.max(head.lastIndexOf(' '), 0) || max
    out.push(rest.slice(0, cut).trim())
    rest = rest.slice(cut).trim()
  }
  return rest ? [...out, rest] : out
}

export function speechSegments(pieces: SpeechPiece[], hint: SpeechLang | null): SpeechSegment[] {
  const hasHan = pieces.some((p) => HAN.test(p.text))
  const out: SpeechSegment[] = []
  const add = (text: string, lang: SpeechLang | null) => {
    const last = out.at(-1)
    if (!lang || last?.lang === lang) {
      if (last) last.text += (/^\s*[.,!?…:;)\]”»]/u.test(text) ? '' : ' ') + text.trim()
    } else out.push({ text: text.trim(), lang })
  }
  for (const piece of pieces) {
    for (const line of piece.text.normalize('NFC').split(/\n+/)) {
      for (const chunk of chunks(line)) {
        let from = 0
        const latin = (text: string) => {
          if (!text.trim()) return
          if (!/\p{L}/u.test(text)) return add(text, null)
          // Pinyin next to the characters it spells would only repeat them, badly.
          const bracketed = /^\(.*\)$/su.test(text.trim()) && out.at(-1)?.lang === 'zh-CN'
          if (hasHan && !VI_ONLY.test(text) && (PINYIN_MARK.test(text) || (bracketed && (text.match(/\p{L}+/gu) ?? []).every((w) => PINYIN_WORD.test(w))))) return
          add(text, classify(text, hint, !!piece.marked))
        }
        for (const run of chunk.matchAll(HAN_RUN)) {
          latin(chunk.slice(from, run.index))
          add(run[0], 'zh-CN')
          from = run.index + run[0].length
        }
        latin(chunk.slice(from))
      }
    }
  }
  return out.flatMap((s) => shorten(s.text.replace(/\s+/g, ' ').trim()).map((text) => ({ text, lang: s.lang })))
}

/** Best explicitly on-device voice for a language, or null. Never default to an unknown or remote voice. */
export function pickVoice<V extends Voice>(voices: readonly V[], lang: string): V | null {
  const norm = (s: string) => s.toLowerCase().replace(/_/g, '-')
  const want = norm(lang)
  const base = want.split('-')[0]
  const rank = (v: V) => (norm(v.lang).startsWith(want) ? 4 : 0) + (/natural/i.test(v.name) ? 2 : 0) + (/google/i.test(v.name) ? 1 : 0) + (v.default ? 0.5 : 0)
  return voices
    .filter((v) => v.localService === true && norm(v.lang).split('-')[0] === base && !/^zh.*-(?:hk|mo)(?:-|$)/.test(norm(v.lang)) && !/cantonese/i.test(v.name)) // reject Cantonese regions/labels
    .sort((a, b) => rank(b) - rank(a))[0] ?? null
}
