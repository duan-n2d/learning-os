export interface LessonChatContext {
  lesson_id: string
  /** Zero-based index in the lesson's step list. */
  step_index: number
}

export interface LessonChatCitation extends LessonChatContext {
  lesson_title: string
  step_title: string
}

export type LessonSearchTrack = 'de' | 'en' | 'fr' | 'zh'

export interface LessonStepHit extends LessonChatCitation {
  excerpt: string
}

export function isLessonSearchTrack(track: unknown): track is LessonSearchTrack {
  return track === 'de' || track === 'en' || track === 'fr' || track === 'zh'
}

export function lessonSearchCourse(lessonId: unknown): string | null {
  if (typeof lessonId !== 'string' || lessonId.length > 160) return null
  if (lessonId === 'fr/ecrire-message-delf-a2') return 'delf-a2'
  const match = /^(?:de\/(goethe-a[12])|en\/(ielts)|fr\/(delf-[ab][12])|zh\/(hsk[1-9]))-[a-z0-9]+(?:-[a-z0-9]+)*$/.exec(lessonId)
  return match ? (match[1] ?? match[2] ?? match[3] ?? match[4] ?? null) : null
}

export function supportsLessonChat(lessonId: unknown): lessonId is string {
  return lessonSearchCourse(lessonId) !== null
}

export function lessonStepHref({ lesson_id, step_index }: LessonChatContext) {
  const path = lesson_id.split('/').map(encodeURIComponent).join('/')
  return `/learn/${path}?step=${step_index + 1}`
}
