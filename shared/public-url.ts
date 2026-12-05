/** Structural checks only, not a reputation/content verdict or DNS pinning. */
export function publicHttpsUrl(raw: string): URL {
  const url = new URL(raw)
  const host = url.hostname.toLowerCase()
  if (raw.length > 2000 || url.protocol !== 'https:' || url.username || url.password || (url.port && url.port !== '443') || !/^[a-z0-9](?:[a-z0-9.-]*[a-z0-9])?$/.test(host) || !host.includes('.') || /^[\d.]+$/.test(host) || /\.(?:localhost|local|internal|test|invalid|example|onion|lan|home)$/.test(host)) throw Error('Cần URL HTTPS công khai, không chứa tài khoản, IP hoặc cổng riêng.')
  url.hash = ''
  return url
}
