import { Parser } from 'htmlparser2'
import { type Env, HttpError } from './util'
import { publicHttpsUrl } from '../shared/public-url'
import { pageMaxBytes, formatKB, IMPORT_BODY_MAX_CHARS } from '../shared/import-limits'

export const DEFAULT_IMPORT_HOSTS = ['docs.python.org', 'developer.mozilla.org', 'developers.cloudflare.com', 'docs.ollama.com', 'en.wikipedia.org', 'vi.wikipedia.org', 'raw.githubusercontent.com', 'learn.microsoft.com', 'www.aibuilderclub.com', 'aibuilderclub.com', 'www.baeldung.com']

export function importHosts(env: Env): string[] {
  return [...new Set((env.KNOWLEDGE_IMPORT_HOSTS ?? DEFAULT_IMPORT_HOSTS.join(',')).split(',').map((h) => h.trim().toLowerCase()).filter((h) => !!h && !hostBlocked(h, env)))]
}

/** Exact operator-approved public hostnames, HTTPS/443 only. No wildcard or user-supplied bypass. */
export function importUrl(raw: string, env: Env): URL {
  let url: URL
  try { url = new URL(raw) } catch { throw new HttpError(400, 'URL không hợp lệ.') }
  try { url = publicHttpsUrl(raw) } catch { throw new HttpError(400, 'Host hoặc URL không hợp lệ. Chỉ nhận HTTPS công khai, không dùng IP, tài khoản hoặc cổng riêng.') }
  assertHostNotBlocked(url, env)
  const host = url.hostname.toLowerCase()
  // Reject literals, single-label/local/special-use names even if misconfigured in the host list.
  if (!/^[a-z0-9](?:[a-z0-9.-]*[a-z0-9])?$/.test(host) || !host.includes('.') || /^[\d.]+$/.test(host) || /\.(?:localhost|local|internal|test|invalid|example|onion)$/.test(host) || host.endsWith('.') || !importHosts(env).includes(host)) {
    throw new HttpError(400, 'Host chưa được phép tải tự động. Xem danh sách host hỗ trợ; bạn vẫn có thể dán nội dung hoặc nhập file.')
  }
  url.hash = ''
  return url
}

function hostBlocked(host: string, env: Env) {
  const blocked = (env.KNOWLEDGE_BLOCKED_HOSTS ?? '').split(',').map((s) => s.trim().toLowerCase()).filter(Boolean)
  return blocked.some((h) => host === h || host.endsWith('.' + h))
}
export function assertHostNotBlocked(url: URL, env: Env) { if (hostBlocked(url.hostname, env)) throw new HttpError(400, 'Tên miền đã bị quản trị viên chặn.') }

export const DEFAULT_IMAGE_HOSTS = ['docs.python.org', 'developer.mozilla.org', 'developers.cloudflare.com', 'docs.ollama.com', 'learn.microsoft.com', 'www.aibuilderclub.com', 'aibuilderclub.com', 'www.baeldung.com']
export function imageHosts(env: Env) { return [...new Set((env.KNOWLEDGE_IMAGE_HOSTS ?? DEFAULT_IMAGE_HOSTS.join(',')).split(',').map((x) => x.trim().toLowerCase()).filter((h) => !!h && !hostBlocked(h, env)))] }
export function imageUrl(raw: string, env: Env): URL {
  let url: URL
  try { url = publicHttpsUrl(raw) } catch { throw new HttpError(400, 'URL ảnh cần HTTPS công khai, không dùng IP, tài khoản hoặc cổng riêng.') }
  assertHostNotBlocked(url, env)
  const hosts = imageHosts(env)
  if (!hosts.includes(url.hostname)) throw new HttpError(400, 'Host ảnh chưa được quản trị viên cho phép.')
  if (url.pathname === '/_next/image') {
    const nested = url.searchParams.get('url') ?? ''
    if (!nested.startsWith('/') || nested.startsWith('//') || nested.includes('\\')) throw new HttpError(400, 'Không nhận proxy ảnh trỏ sang host khác.')
    url = publicHttpsUrl(new URL(nested, url.origin).href)
  }
  if (!/\.(?:png|jpe?g|webp)$/i.test(url.pathname)) throw new HttpError(400, 'Chỉ nhận URL ảnh PNG, JPEG hoặc WebP; chưa nhận SVG/ảnh động.')
  return url
}

function escapeText(text: string) { return text.replace(/[\\`*_[\]<>#|~]/g, '\\$&') }

/** Static parsing: never executes scripts, loads images/styles, or follows document links. */
export function extractHtml(html: string, baseUrl?: string, env: Env = {} as Env): { title: string; body: string } {
  const ignored = new Set(['head', 'script', 'style', 'noscript', 'nav', 'header', 'footer', 'form', 'button', 'svg', 'iframe', 'template', 'canvas', 'select'])
  const blocks = new Set(['p', 'div', 'section', 'article', 'main', 'blockquote', 'ul', 'ol', 'li', 'table', 'tr', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'dl', 'dt', 'dd'])
  const stack: { name: string; hidden: boolean; primary: boolean }[] = []
  let whole = '', primary = '', title = '', titleDepth = 0, pre: { text: string; primary: boolean } | null = null
  let images = 0, primaryImages = 0
  const add = (target: string, text: string) => text === '\n\n' && (target.endsWith('\n\n') || /(?:^|\n)[ \t]*- $/.test(target)) ? target : target + text
  const append = (text: string) => {
    whole = add(whole, text)
    if (stack.some((s) => s.primary)) primary = add(primary, text)
  }
  const parser = new Parser({
    onopentag(name, attrs) {
      if (name === 'title') titleDepth++
      const hidden = !!stack.at(-1)?.hidden || ignored.has(name) || 'hidden' in attrs || attrs['aria-hidden'] === 'true' || (name === 'a' && /(?:^|\s)headerlink(?:\s|$)/.test(attrs.class ?? '')) || /display\s*:\s*none|visibility\s*:\s*hidden/i.test(attrs.style ?? '')
      stack.push({ name, hidden, primary: !hidden && (name === 'main' || name === 'article' || attrs.role === 'main') })
      if (hidden) return
      if (name === 'pre') { pre = { text: '', primary: stack.some((s) => s.primary) }; return }
      if (pre) return
      if (name === 'img') {
        const w = Number(attrs.width), h = Number(attrs.height)
        if ((w && w <= 1) || (h && h <= 1) || (w && h && w <= 48 && h <= 48)) return
        const count = stack.some((s) => s.primary) ? ++primaryImages : ++images
        if (count > 24) { if (count === 25) append('\n\n[Đã bỏ ảnh vượt giới hạn 24 ảnh.]\n\n'); return }
        const alt = (attrs.alt || attrs.title || 'Ảnh minh họa').replace(/\s+/g, ' ').slice(0, 300)
        let source: URL | null = null
        for (const candidate of [attrs.src, attrs['data-src'], attrs['data-original'], attrs['data-lazy-src']]) {
          if (!candidate) continue
          try { source = imageUrl(new URL(candidate, baseUrl).href, env); break } catch { /* Keep a descriptive placeholder, never broaden the host list. */ }
        }
        append(source ? `\n\n![${escapeText(alt)}](<${source.href}>)\n\n` : `\n\n[Ảnh: ${escapeText(alt)} — URL hoặc định dạng chưa được hỗ trợ]\n\n`)
        return
      }
      if (blocks.has(name) || name === 'br') append('\n\n')
      if (/^h[1-6]$/.test(name)) append('#'.repeat(Number(name[1])) + ' ')
      if (name === 'li') append('  '.repeat(Math.max(0, stack.filter((s) => s.name === 'ul' || s.name === 'ol').length - 1)) + '- ')
      if (name === 'td' || name === 'th') append(' · ')
    },
    ontext(text) {
      if (titleDepth) title += text
      if (stack.at(-1)?.hidden) return
      if (pre) pre.text += text
      else append(escapeText(text.replace(/\s+/g, ' ')))
    },
    onclosetag(name) {
      const entry = stack.at(-1)
      if (name === 'title') titleDepth = Math.max(0, titleDepth - 1)
      if (entry && !entry.hidden) {
        if (name === 'pre' && pre) {
          const fence = '`'.repeat(Math.max(3, ...((pre.text.match(/`+/g) ?? []).map((s) => s.length + 1))))
          const block = `\n\n${fence}\n${pre.text}\n${fence}\n\n`
          whole += block; if (pre.primary) primary += block; pre = null
        } else if (!pre && blocks.has(name)) append('\n\n')
      }
      stack.pop()
    },
  }, { decodeEntities: true })
  parser.end(html)
  return { title: title.replace(/\s+/g, ' ').trim().slice(0, 200), body: primary.trim() || whole.trim() }
}

export class ImportFailure extends Error {
  constructor(message: string, readonly transient = false) { super(message) }
}

export async function fetchKnowledge(raw: string, env: Env): Promise<{ title: string; body: string; url: string }> {
  let url = importUrl(raw, env)
  const deadline = Date.now() + 20_000
  for (let hop = 0; hop <= 3; hop++) {
    const controller = new AbortController()
    const timer = setTimeout(() => controller.abort(), Math.max(1, deadline - Date.now()))
    try {
      // No app bearer token, cookies, local-model key, or caller headers cross this boundary.
      const response = await fetch(url.href, { method: 'GET', redirect: 'manual', headers: { Accept: 'text/html,text/markdown,text/plain;q=0.9', 'User-Agent': 'LearningOS-KnowledgeImport/1.0' }, signal: controller.signal })
      if ([301, 302, 303, 307, 308].includes(response.status)) {
        const location = response.headers.get('location'); await response.body?.cancel()
        if (!location || hop === 3) throw new ImportFailure('Trang chuyển hướng quá nhiều hoặc thiếu địa chỉ đích.')
        url = importUrl(new URL(location, url).href, env)
        continue
      }
      if (!response.ok) { await response.body?.cancel(); throw new ImportFailure(`Trang nguồn trả HTTP ${response.status}.`, response.status === 429 || response.status >= 500) }
      const type = response.headers.get('content-type')?.toLowerCase() ?? ''
      if (!/^(text\/html|application\/xhtml\+xml|text\/plain|text\/markdown)(?:;|$)/.test(type)) { await response.body?.cancel(); throw new ImportFailure('Chưa hỗ trợ loại tài liệu này. Đợt này nhận HTML, Markdown và văn bản; chưa nhận PDF.') }
      const charset = /charset\s*=\s*["']?([^;\s"']+)/.exec(type)?.[1]
      if (charset && !['utf-8', 'utf8', 'us-ascii'].includes(charset)) { await response.body?.cancel(); throw new ImportFailure('Trang chưa dùng UTF-8. Hãy dán nội dung hoặc nhập file văn bản UTF-8.') }
      const max = pageMaxBytes(url.hostname)
      const declaredSize = Number(response.headers.get('content-length'))
      if (declaredSize > max) { await response.body?.cancel(); throw new ImportFailure(`Vượt mức tải: trang khai báo ${formatKB(declaredSize)}, giới hạn ${formatKB(max)}. Đã dừng tải; hãy chia nhỏ tài liệu hoặc nhập phần cần học bằng Markdown.`) }
      const reader = response.body?.getReader()
      if (!reader) throw new ImportFailure('Trang không có nội dung.')
      let size = 0
      const parts: Uint8Array[] = []
      try {
        for (;;) {
          const { done, value } = await reader.read()
          if (done) break
          size += value.byteLength
          if (size > max) { await reader.cancel(); throw new ImportFailure(`Vượt mức tải: đã nhận ít nhất ${formatKB(size)}, giới hạn ${formatKB(max)}. Đã dừng tải, không cắt rồi lưu một phần. Hãy chia nhỏ hoặc nhập phần cần học bằng Markdown.`) }
          parts.push(value)
        }
      } finally { reader.releaseLock() }
      const bytes = new Uint8Array(size); let offset = 0
      for (const part of parts) { bytes.set(part, offset); offset += part.byteLength }
      let text: string
      try { text = new TextDecoder('utf-8', { fatal: true, ignoreBOM: false }).decode(bytes).replace(/^\uFEFF/, '') } catch { throw new ImportFailure('Nội dung không phải UTF-8 hợp lệ.') }
      const parsed = /html/.test(type) ? extractHtml(text, url.href, env) : { title: '', body: text.replace(/\r\n?/g, '\n').trim() }
      if (!parsed.body || parsed.body.includes('\0')) throw new ImportFailure('Không trích được nội dung văn bản. Trang có thể cần JavaScript hoặc đăng nhập.')
      if (parsed.body.length > IMPORT_BODY_MAX_CHARS) throw new ImportFailure(`Nội dung có ${parsed.body.length.toLocaleString('vi-VN')} ký tự, vượt giới hạn 60.000. Chưa tạo bản nháp; hãy chia nhỏ tài liệu trước khi nhập.`)
      return { title: parsed.title || url.hostname, body: parsed.body, url: url.href }
    } catch (e) {
      if (e instanceof ImportFailure || e instanceof HttpError) throw e
      throw new ImportFailure('Không tải được trang nguồn hoặc đã hết 20 giây. Có thể thử lại.', true)
    } finally { clearTimeout(timer) }
  }
  throw new ImportFailure('Không tải được trang nguồn.')
}
