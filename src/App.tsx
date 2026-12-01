import { useEffect, useState } from 'react'
import { Route, Routes } from 'react-router'
import type { Settings } from '../shared/types'
import { api, getToken, setToken, setUnauthorizedHandler } from './lib/api'
import { applyTheme } from './lib/theme'
import { Login } from './screens/Login'
import { TodayScreen } from './screens/Today'
import { FocusScreen } from './screens/Focus'
import { TracksScreen, TrackScreen } from './screens/Tracks'
import { DeckScreen } from './screens/Deck'
import { QuestionBankScreen } from './screens/QuestionBank'
import { NotesScreen, NoteEditorScreen } from './screens/Notes'
import { ReviewScreen } from './screens/Review'
import { ExamScreen } from './screens/Exam'
import { WeekScreen } from './screens/Week'
import { TestsScreen } from './screens/Tests'
import { ArticleScreen, LibraryScreen } from './screens/Library'
import { ConceptScreen, ConceptsScreen } from './screens/Concepts'
import { UploadsScreen } from './screens/Uploads'
import { WordsScreen } from './screens/Words'
import { MonthScreen } from './screens/Month'
import { LearnScreen, LessonScreen } from './screens/Learn'
import { Palette } from './components/Palette'
import { ChatBubble } from './components/ChatBubble'
import { ChatScreen } from './screens/Chat'
import { SettingsScreen } from './screens/Settings'
import { NotFound } from './screens/NotFound'

export function App() {
  const [token, setTok] = useState<string | null>(() => getToken())
  const [loginError, setLoginError] = useState<string | null>(null)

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
    <>
      <Palette />
      <ChatBubble />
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
    </>
  )
}
