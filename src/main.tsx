import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import { BrowserRouter } from 'react-router'
import 'lxgw-wenkai-screen-webfont/lxgwwenkaigbscreen.css'
import './styles/tokens.css'
import './styles/base.css'
import './styles/screens.css'
import { App } from './App'

createRoot(document.getElementById('root')!).render(
  <StrictMode>
    <BrowserRouter>
      <App />
    </BrowserRouter>
  </StrictMode>,
)
