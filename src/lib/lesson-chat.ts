import { createContext } from 'react'
import type { LessonChatCitation } from '../../shared/lesson-chat'

export const CurrentLessonChat = createContext<{
  step: LessonChatCitation | null
  setStep: (step: LessonChatCitation | null) => void
}>({ step: null, setStep: () => {} })
