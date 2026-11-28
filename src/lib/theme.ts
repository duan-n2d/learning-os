import type { Theme } from '../../shared/types'
import { lsSet } from './hooks'

export function applyTheme(t: Theme) {
  const root = document.documentElement
  if (t === 'light' || t === 'dark') root.dataset.theme = t
  else delete root.dataset.theme
  lsSet('theme', t)
}
