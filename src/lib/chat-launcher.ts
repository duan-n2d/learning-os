/** Keep floating controls away from study answers and note fields. */
export function studyChatRoute(pathname: string) {
  return /^\/review\/?$/.test(pathname) || pathname.startsWith('/exam/') || pathname.startsWith('/focus/')
}
