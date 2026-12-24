export interface LessonChatContext {
  lesson_id: string
  /** Zero-based index in the lesson's step list. */
  step_index: number
}

export interface LessonChatCitation extends LessonChatContext {
  lesson_title: string
  step_title: string
}

export type LessonSearchTrack = 'de' | 'en'

export interface LessonStepHit extends LessonChatCitation {
  excerpt: string
}

export function isLessonSearchTrack(track: unknown): track is LessonSearchTrack {
  return track === 'de' || track === 'en'
}

export function supportsLessonChat(lessonId: unknown): lessonId is string {
  return typeof lessonId === 'string'
    && lessonId.length <= 160
    && /^(?:de\/goethe-a1-|en\/ielts-)[a-z0-9]+(?:-[a-z0-9]+)*$/.test(lessonId)
}

export function lessonStepHref({ lesson_id, step_index }: LessonChatContext) {
  const path = lesson_id.split('/').map(encodeURIComponent).join('/')
  return `/learn/${path}?step=${step_index + 1}`
}
