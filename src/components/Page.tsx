import { useRef, type ReactNode } from 'react'
import { NavLink, useLocation } from 'react-router'

type IconName = 'home' | 'route' | 'notes' | 'cards' | 'test' | 'week' | 'settings' | 'library' | 'upload' | 'words' | 'steps' | 'chat' | 'more'

const ICONS: Record<IconName, string> = {
  home: 'M3 10.5 12 3l9 7.5M5 9.5V20h5v-6h4v6h5V9.5',
  route: 'M6 4a2 2 0 1 0 0 4 2 2 0 0 0 0-4Zm12 12a2 2 0 1 0 0 4 2 2 0 0 0 0-4ZM8 6h6.5a3.5 3.5 0 0 1 0 7h-5a3.5 3.5 0 0 0 0 7H16',
  notes: 'M6 3h9l4 4v14H6V3Zm8 0v5h5M9 13h7M9 17h5',
  cards: 'M4 8h13v11H4V8Zm3-3h13v11M7 12h6',
  test: 'M9 3h6l1 2h3v16H5V5h3l1-2Zm-1 11 2.5 2.5L16 11',
  week: 'M4 5h16v15H4V5Zm0 5h16M8 3v4m8-4v4M8 14h2m4 0h2M8 17h2',
  library: 'M4 5a2 2 0 0 1 2-2h13v15H6a2 2 0 0 0-2 2V5Zm2 13h13v3H6M9 7h6',
  steps: 'M5 5h5v5H5V5Zm9 9h5v5h-5v-5ZM10 7.5h4a2 2 0 0 1 2 2V14',
  words: 'M4 6h16M4 12h10M4 18h7m6-3 2 2 3-4',
  chat: 'M21 12a8 8 0 0 1-11.6 7.1L4 20l1-4.6A8 8 0 1 1 21 12Z',
  more: 'M5 12h.01M12 12h.01M19 12h.01',
  upload: 'M12 16V4m0 0L7 9m5-5 5 5M5 20h14',
  settings:
    'M12 15.5a3.5 3.5 0 1 0 0-7 3.5 3.5 0 0 0 0 7Zm7.4-3.5-.1-1.4 1.8-1.4-1.8-3.1-2.1.8a7 7 0 0 0-1.2-.7L15.6 4h-3.6l-.4 2.2a7 7 0 0 0-1.2.7l-2.1-.8L6.5 9.2l1.8 1.4a7 7 0 0 0 0 2.8l-1.8 1.4 1.8 3.1 2.1-.8a7 7 0 0 0 1.2.7l.4 2.2h3.6l.4-2.2a7 7 0 0 0 1.2-.7l2.1.8 1.8-3.1-1.8-1.4c.1-.5.1-.9.1-1.4Z',
}

export function Icon({ name }: { name: IconName }) {
  return (
    <svg
      className="icon"
      viewBox="0 0 24 24"
      width="18"
      height="18"
      fill="none"
      stroke="currentColor"
      strokeWidth="1.7"
      strokeLinecap="round"
      strokeLinejoin="round"
      aria-hidden="true"
    >
      <path d={ICONS[name]} />
    </svg>
  )
}

interface NavItem {
  to: string
  label: string
  icon: IconName
}

const GROUPS: { title: string; items: NavItem[] }[] = [
  {
    title: 'Học',
    items: [
      { to: '/', label: 'Hôm nay', icon: 'home' },
      { to: '/tracks', label: 'Lộ trình', icon: 'route' },
      { to: '/learn', label: 'Bài học', icon: 'steps' },
      { to: '/library', label: 'Thư viện', icon: 'library' },
      { to: '/knowledge', label: 'Kho kiến thức', icon: 'notes' },
      { to: '/words', label: '5 từ mới', icon: 'words' },
      { to: '/chat', label: 'Hỏi AI', icon: 'chat' },
      { to: '/notes', label: 'Ghi chú', icon: 'notes' },
      { to: '/review', label: 'Ôn tập', icon: 'cards' },
    ],
  },
  { title: 'Kiểm tra', items: [{ to: '/tests', label: 'Bài ngắn và thi thử', icon: 'test' }] },
  { title: 'Tổng kết', items: [{ to: '/week', label: 'Nhìn lại', icon: 'week' }] },
  { title: 'Bản đồ', items: [{ to: '/concepts', label: 'Khái niệm', icon: 'steps' }, { to: '/uploads', label: 'Nhập nội dung', icon: 'upload' }] },
]

const SETTINGS: NavItem = { to: '/settings', label: 'Cài đặt', icon: 'settings' }
const NAV_ITEMS = GROUPS.flatMap((group) => group.items)
const TAB_ROUTES = ['/', '/tracks', '/review', '/tests']
const TABS = TAB_ROUTES.flatMap((to) => NAV_ITEMS.filter((item) => item.to === to))
const MORE_ITEMS = NAV_ITEMS.filter((item) => !TAB_ROUTES.includes(item.to))

function MobileNav() {
  const more = useRef<HTMLDetailsElement>(null)
  const trigger = useRef<HTMLElement>(null)
  return (
    <nav className="tabbar" aria-label="Điều hướng chính (di động)">
      {TABS.map((it) => (
        <NavLink key={it.to} to={it.to} end={it.to === '/'}>
          <Icon name={it.icon} />
          {it.to === '/tests' ? 'Kiểm tra' : it.label}
        </NavLink>
      ))}
      <details
        className="tabbar__more"
        ref={more}
        onKeyDown={(event) => {
          if (event.key !== 'Escape' || !more.current?.open) return
          event.preventDefault()
          more.current.open = false
          trigger.current?.focus()
        }}
        onBlur={(event) => {
          if (!event.currentTarget.contains(event.relatedTarget)) event.currentTarget.open = false
        }}
      >
        <summary ref={trigger}><Icon name="more" />Thêm</summary>
        <ul className="tabbar__menu">
          {MORE_ITEMS.map((it) => (
            <li key={it.to}>
              <NavLink to={it.to} onClick={() => { if (more.current) more.current.open = false }}>
                <Icon name={it.icon} />{it.label}
              </NavLink>
            </li>
          ))}
        </ul>
      </details>
      <NavLink to={SETTINGS.to}><Icon name={SETTINGS.icon} />{SETTINGS.label}</NavLink>
    </nav>
  )
}

interface PageProps {
  children: ReactNode
  /** Focus mode (study session, exam, flashcards): no sidebar, no rail. */
  bare?: boolean
  /** 0..1: elapsed share of the session or exam clock, drawn as a thin bar at the top. */
  ink?: number | null
  /** Right-aligned control in the top bar (bare pages). */
  topEnd?: ReactNode
  /** Secondary column on wide screens (stats, notes). Stacks under the main column on small ones. */
  rail?: ReactNode
  /** Accepted for old call sites; the shell no longer draws a ruled line. */
  ruling?: boolean
  topMargin?: ReactNode
}

export function Page({ children, bare, ink, topEnd, rail }: PageProps) {
  const { pathname } = useLocation()
  const studyChat = pathname.startsWith('/exam/') || pathname.startsWith('/focus/')
  return (
    <div className={'shell' + (bare ? ' shell--bare' : '') + (pathname === '/knowledge' ? ' knowledge-workspace' : '') + (pathname === '/library' ? ' library-workspace' : '')}>
      <a className="skip-link" href="#main">
        Bỏ qua điều hướng
      </a>
      {!bare && (
        <aside className="sidebar">
          <div className="sidebar__brand">
            <span>learning-os</span>
            <small>PERSONAL KNOWLEDGE WORKSPACE</small>
          </div>
          <button type="button" className="sidebar__search" onClick={() => window.dispatchEvent(new Event('open-palette'))}>
            <span>Tìm nhanh…</span>
            <kbd>Ctrl K</kbd>
          </button>
          <nav className="sidebar__nav" aria-label="Điều hướng chính">
            {GROUPS.map((g) => (
              <div className="sidebar__group" key={g.title}>
                <div className="sidebar__title">{g.title}</div>
                {g.items.map((it) => (
                  <NavLink key={it.to} to={it.to} end={it.to === '/'} className="sidebar__link">
                    <Icon name={it.icon} />
                    {it.label}
                  </NavLink>
                ))}
              </div>
            ))}
            <NavLink to={SETTINGS.to} className="sidebar__link">
              <Icon name={SETTINGS.icon} />
              {SETTINGS.label}
            </NavLink>
          </nav>
        </aside>
      )}
      <div className="shell__main">
        {(bare || studyChat) && (
          <header className="barebar">
            {ink != null && (
              <div className="barebar__track" aria-hidden="true">
                <div className="barebar__fill" style={{ width: `${Math.min(1, Math.max(0, ink)) * 100}%` }} />
              </div>
            )}
            <div className="barebar__row">
              {(topEnd || studyChat) && <span className="barebar__end inline">
                {studyChat && <button type="button" className="btn btn--quiet" aria-label="Mở khung chat hỏi AI" onClick={() => window.dispatchEvent(new Event('open-chat'))}>Hỏi AI</button>}
                {topEnd}
              </span>}
            </div>
          </header>
        )}
        <div className={'content' + (rail ? ' content--rail' : '') + (bare ? ' content--bare' : '')}>
          <main id="main" className="content__main">
            {children}
          </main>
          {rail && <aside className="rail">{rail}</aside>}
        </div>
      </div>
      {!bare && <MobileNav />}
    </div>
  )
}

/** Page title block: title on the left, actions on the right. */
export function PageHeader({ title, sub, actions }: { title: ReactNode; sub?: ReactNode; actions?: ReactNode }) {
  return (
    <div className="page-head">
      <div>
        {sub && <p className="page-head__sub">{sub}</p>}
        <h1>{title}</h1>
      </div>
      {actions && <div className="page-head__actions">{actions}</div>}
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

/** A block of content with an optional small caption above it (kept from the earlier layout so screens did not need rewriting). */
export function Row({ m, children, className, mClass, gap, as = 'div', id, label }: RowProps) {
  const Tag = as
  return (
    <Tag className={'row' + (gap ? ' row--gap' : '') + (className ? ' ' + className : '')} id={id} aria-label={label}>
      {m ? <div className={'m' + (mClass ? ' ' + mClass : '')}>{m}</div> : null}
      <div className="b">{children}</div>
    </Tag>
  )
}

/** A bordered panel for the main column or the rail. */
export function Card({ children, className, as = 'div' }: { children: ReactNode; className?: string; as?: 'div' | 'section' | 'li' | 'article' }) {
  const Tag = as
  return <Tag className={'card' + (className ? ' ' + className : '')}>{children}</Tag>
}
