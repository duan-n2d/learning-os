/** Keep floating controls away from study answers and note fields. */
export function studyChatRoute(pathname: string) {
  return /^\/review\/?$/.test(pathname) || pathname.startsWith('/exam/') || pathname.startsWith('/focus/')
}

/** The track the current page belongs to, so new conversations and read-aloud start with the right context. */
export function routeTrack(path: string): string | null {
  const m = path.match(/^\/(?:tracks|learn|library)\/([a-z0-9-]+)/)
  return m && m[1] !== 'questions' ? m[1] : null
}
