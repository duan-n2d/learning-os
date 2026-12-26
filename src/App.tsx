import { lazy, Suspense, useEffect, useState } from 'react'
import { Route, Routes, useLocation } from 'react-router'
import type { Settings } from '../shared/types'
import { api, getToken, setToken, setUnauthorizedHandler } from './lib/api'
import { applyTheme } from './lib/theme'
import { Login } from './screens/Login'
import { Palette } from './components/Palette'
import { LazyChatBubble } from './components/LazyChatBubble'
import { stopAllReading } from './lib/read-aloud'
import { SelectionBar } from './components/SelectionBar'
import { D1UsageNotice } from './components/D1UsageNotice'
import { CurrentLessonChat } from './lib/lesson-chat'
import type { LessonChatCitation } from '../shared/lesson-chat'

const TodayScreen = lazy(() => import('./screens/Today').then((m) => ({ default: m.TodayScreen })))
const FocusScreen = lazy(() => import('./screens/Focus').then((m) => ({ default: m.FocusScreen })))
const TracksScreen = lazy(() => import('./screens/Tracks').then((m) => ({ default: m.TracksScreen })))
const TrackScreen = lazy(() => import('./screens/Tracks').then((m) => ({ default: m.TrackScreen })))
const DeckScreen = lazy(() => import('./screens/Deck').then((m) => ({ default: m.DeckScreen })))
const QuestionBankScreen = lazy(() => import('./screens/QuestionBank').then((m) => ({ default: m.QuestionBankScreen })))
const NotesScreen = lazy(() => import('./screens/Notes').then((m) => ({ default: m.NotesScreen })))
const NoteEditorScreen = lazy(() => import('./screens/Notes').then((m) => ({ default: m.NoteEditorScreen })))
const ReviewScreen = lazy(() => import('./screens/Review').then((m) => ({ default: m.ReviewScreen })))
const ExamScreen = lazy(() => import('./screens/Exam').then((m) => ({ default: m.ExamScreen })))
const WeekScreen = lazy(() => import('./screens/Week').then((m) => ({ default: m.WeekScreen })))
const TestsScreen = lazy(() => import('./screens/Tests').then((m) => ({ default: m.TestsScreen })))
const ArticleScreen = lazy(() => import('./screens/Library').then((m) => ({ default: m.ArticleScreen })))
const LibraryScreen = lazy(() => import('./screens/Library').then((m) => ({ default: m.LibraryScreen })))
const ConceptScreen = lazy(() => import('./screens/Concepts').then((m) => ({ default: m.ConceptScreen })))
const ConceptsScreen = lazy(() => import('./screens/Concepts').then((m) => ({ default: m.ConceptsScreen })))
const UploadsScreen = lazy(() => import('./screens/Uploads').then((m) => ({ default: m.UploadsScreen })))
const WordsScreen = lazy(() => import('./screens/Words').then((m) => ({ default: m.WordsScreen })))
const MonthScreen = lazy(() => import('./screens/Month').then((m) => ({ default: m.MonthScreen })))
const LearnScreen = lazy(() => import('./screens/Learn').then((m) => ({ default: m.LearnScreen })))
const LessonScreen = lazy(() => import('./screens/Learn').then((m) => ({ default: m.LessonScreen })))
const ChatScreen = lazy(() => import('./screens/Chat').then((m) => ({ default: m.ChatScreen })))
const KnowledgeScreen = lazy(() => import('./screens/Knowledge').then((m) => ({ default: m.KnowledgeScreen })))
const KnowledgeSourceScreen = lazy(() => import('./screens/Knowledge').then((m) => ({ default: m.KnowledgeSourceScreen })))
const KnowledgeImportsScreen = lazy(() => import('./screens/KnowledgeImports').then((m) => ({ default: m.KnowledgeImportsScreen })))
const KnowledgeImportScreen = lazy(() => import('./screens/KnowledgeImports').then((m) => ({ default: m.KnowledgeImportScreen })))
const SettingsScreen = lazy(() => import('./screens/Settings').then((m) => ({ default: m.SettingsScreen })))
const NotFound = lazy(() => import('./screens/NotFound').then((m) => ({ default: m.NotFound })))

export function App() {
  const { pathname, search } = useLocation()
  useEffect(() => () => stopAllReading(), [pathname, search])
  const [token, setTok] = useState<string | null>(() => getToken())
  const [loginError, setLoginError] = useState<string | null>(null)
  const [lessonChatStep, setLessonChatStep] = useState<LessonChatCitation | null>(null)

  useEffect(() => {
    setUnauthorizedHandler((msg) => {
      setToken(null)
      setTok(null)
      setLoginError(msg)
    })
  }, [])

  useEffect(() => {
    if (!token) return
    api<Settings>('/settings')
      .then((s) => applyTheme(s.theme))
      .catch(() => {
        /* theme stays as cached in localStorage */
      })
  }, [token])

  useEffect(() => { if (!token) stopAllReading() }, [token])

  if (!token) {
    return (
      <Login
        error={loginError}
        onDone={(t) => {
          setToken(t)
          setLoginError(null)
          setTok(t)
        }}
      />
    )
  }

  return (
    <CurrentLessonChat.Provider value={{ step: lessonChatStep, setStep: setLessonChatStep }}>
      <Palette />
      <LazyChatBubble />
      <SelectionBar />
      <D1UsageNotice compact />
    <Suspense fallback={<p role="status">Đang tải…</p>}>
    <Routes>
      <Route path="/" element={<TodayScreen />} />
      <Route path="/focus/:id" element={<FocusScreen />} />
      <Route path="/tracks" element={<TracksScreen />} />
      <Route path="/tracks/:id" element={<TrackScreen />} />
      <Route path="/tracks/:id/month" element={<MonthScreen />} />
      <Route path="/tracks/:id/questions" element={<QuestionBankScreen />} />
      <Route path="/decks/:id" element={<DeckScreen />} />
      <Route path="/notes" element={<NotesScreen />} />
      <Route path="/notes/:id" element={<NoteEditorScreen />} />
      <Route path="/review" element={<ReviewScreen />} />
      <Route path="/exam/:id" element={<ExamScreen />} />
      <Route path="/week" element={<WeekScreen />} />
      <Route path="/tests" element={<TestsScreen />} />
      <Route path="/library" element={<LibraryScreen />} />
      <Route path="/library/:track/:slug" element={<ArticleScreen />} />
      <Route path="/concepts" element={<ConceptsScreen />} />
      <Route path="/concepts/:namespace/:slug" element={<ConceptScreen />} />
      <Route path="/uploads" element={<UploadsScreen />} />
      <Route path="/chat" element={<ChatScreen />} />
      <Route path="/knowledge" element={<KnowledgeScreen />} />
      <Route path="/knowledge/imports" element={<KnowledgeImportsScreen />} />
      <Route path="/knowledge/imports/:id" element={<KnowledgeImportScreen />} />
      <Route path="/knowledge/:id" element={<KnowledgeSourceScreen />} />
      <Route path="/words" element={<WordsScreen />} />
      <Route path="/learn" element={<LearnScreen />} />
      <Route path="/learn/:track/:slug" element={<LessonScreen />} />
      <Route
        path="/settings"
        element={
          <SettingsScreen
            onLogout={() => {
              setToken(null)
              setTok(null)
            }}
          />
        }
      />
      <Route path="*" element={<NotFound />} />
    </Routes>
    </Suspense>
    </CurrentLessonChat.Provider>
  )
}
