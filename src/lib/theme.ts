import type { Theme } from '../../shared/types'
import { lsSet } from './hooks'

export function applyTheme(t: Theme) {
  const root = document.documentElement
  if (t === 'light' || t === 'dark') root.dataset.theme = t
  else delete root.dataset.theme
  lsSet('theme', t)
}

export type TextSize = 'normal' | 'large' | 'extra-large'

export function applyTextSize(size: TextSize) {
  const root = document.documentElement
  if (size === 'normal') delete root.dataset.textSize
  else root.dataset.textSize = size
  lsSet('text-size', size)
}
