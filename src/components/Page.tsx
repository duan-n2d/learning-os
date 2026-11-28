import type { ReactNode } from 'react'
import { NavLink } from 'react-router'

const LINKS: [string, string][] = [
  ['/', 'Hôm nay'],
  ['/tracks', 'Lộ trình'],
  ['/notes', 'Ghi chú'],
  ['/review', 'Ôn tập'],
  ['/week', 'Nhìn lại'],
]

interface PageProps {
  children: ReactNode
  /** Focus mode: no navigation. */
  bare?: boolean
  /** Staged moment: the margin line is ruled from top to bottom. */
  ruling?: boolean
  /** 0..1 — purple ink soaking down the margin line (focus timer, exam clock). */
  ink?: number | null
  /** Margin text next to the navigation row (desktop). */
  topMargin?: ReactNode
  /** Right-aligned control in the top row (bare pages). */
  topEnd?: ReactNode
}

export function Page({ children, bare, ruling, ink, topMargin, topEnd }: PageProps) {
  return (
    <div className={'page' + (ruling ? ' page--ruling' : '')}>
      <a className="skip-link" href="#main">
        Bỏ qua điều hướng
      </a>
      <div className="page__line" aria-hidden="true">
        {ink != null && <div className="page__ink" style={{ height: `${Math.min(1, Math.max(0, ink)) * 100}%` }} />}
      </div>
      <header className="row nav-row">
        <div className="m">{topMargin}</div>
        <div className="b">
          {bare ? (
            <div className="nav">{topEnd && <span className="nav__end">{topEnd}</span>}</div>
          ) : (
            <nav className="nav" aria-label="Điều hướng chính">
              {LINKS.map(([to, label]) => (
                <NavLink key={to} to={to} end={to === '/'}>
                  {label}
                </NavLink>
              ))}
              <NavLink className="nav__end" to="/settings">
                Cài đặt
              </NavLink>
            </nav>
          )}
        </div>
      </header>
      <main id="main">{children}</main>
      {!bare && (
        <nav className="tabbar" aria-label="Điều hướng chính (di động)">
          {LINKS.map(([to, label]) => (
            <NavLink key={to} to={to} end={to === '/'}>
              {label}
            </NavLink>
          ))}
        </nav>
      )}
    </div>
  )
}

interface RowProps {
  m?: ReactNode
  children?: ReactNode
  className?: string
  mClass?: string
  gap?: boolean
  as?: 'div' | 'section' | 'li' | 'article'
  id?: string
  label?: string
}

/** One line of the notebook page: margin cell ("khi nào") + body cell ("cái gì"). */
export function Row({ m, children, className, mClass, gap, as = 'div', id, label }: RowProps) {
  const Tag = as
  return (
    <Tag className={'row' + (gap ? ' row--gap' : '') + (className ? ' ' + className : '')} id={id} aria-label={label}>
      <div className={'m' + (mClass ? ' ' + mClass : '')}>{m}</div>
      <div className="b">{children}</div>
    </Tag>
  )
}
