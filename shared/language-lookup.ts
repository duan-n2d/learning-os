export type LookupContext = 'daily' | 'speaking' | 'writing' | 'exam' | 'writing1' | 'writing2'

export interface LookupContextOption {
  id: LookupContext
  label: string
  prompt: string
}

/** IELTS-specific tasks only belong to English; other language tracks use their own goals. */
export function lookupContexts(lang: string): LookupContextOption[] {
  const code = lang.toLowerCase().slice(0, 2)
  const common: LookupContextOption[] = [
    { id: 'daily', label: 'Giao tiếp hằng ngày', prompt: 'natural everyday conversation at the learner’s current level' },
    { id: 'speaking', label: code === 'en' ? 'IELTS Speaking' : 'Nói và hội thoại', prompt: code === 'en' ? 'IELTS Speaking with natural spoken usage' : 'spoken conversation with natural, level-appropriate wording' },
  ]
  if (code === 'en') return [
    ...common,
    { id: 'writing1', label: 'IELTS Writing Task 1', prompt: 'IELTS Writing Task 1: describe visual data precisely without inventing figures' },
    { id: 'writing2', label: 'IELTS Writing Task 2', prompt: 'IELTS Writing Task 2: argue a position clearly' },
  ]
  const writing = code === 'de' ? 'a short German message or letter at Goethe A1–A2 level'
    : code === 'fr' ? 'French written expression at the learner’s A1–B2 level'
      : code === 'zh' ? 'a short Mandarin sentence using simplified characters at HSK 1–2 level'
        : 'level-appropriate writing in the target language'
  const exam = code === 'de' ? 'Goethe A1–A2 exam practice'
    : code === 'zh' ? 'HSK 1–2 exam practice'
      : code === 'fr' ? 'French A1–B2 proficiency practice'
        : 'the course’s language exam practice'
  return [...common, { id: 'writing', label: 'Viết', prompt: writing }, { id: 'exam', label: 'Luyện thi', prompt: exam }]
}

export function targetLanguage(lang: string): string {
  const code = lang.toLowerCase().slice(0, 2)
  return ({ en: 'English', de: 'German', fr: 'French', zh: 'Mandarin Chinese (simplified characters)' } as Record<string, string>)[code] ?? lang
}
