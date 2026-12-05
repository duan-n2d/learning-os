import { marked } from 'marked'
import DOMPurify from 'dompurify'
import { publicHttpsUrl } from '../../shared/public-url'

export interface Heading {
  id: string
  text: string
  level: number
}

marked.setOptions({ gfm: true, breaks: false })

const slugify = (s: string) =>
  s
    .normalize('NFKD')
    .replace(/[̀-ͯ]/g, '')
    .replace(/đ/gi, 'd')
    .toLowerCase()
    .replace(/[^a-z0-9]+/g, '-')
    .replace(/^-+|-+$/g, '')
    .slice(0, 60) || 'muc'

/** Markdown to sanitized HTML, with ids on headings (for the table of contents) and safe external links. */
export function renderMarkdown(text: string, breaks = true, loadedImages: Record<string, string> = {}): { html: string; headings: Heading[] } {
  const escape = (s: string) => s.replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]!)
  let imageCount = 0
  const renderer = new marked.Renderer()
  // Raw HTML must not fetch resources or mutate UI before/after sanitization.
  renderer.html = ({ text }) => {
    const local = /^<img\s+src="(\/content\/[a-z0-9_./-]+\.(?:svg|png|jpe?g|webp))"\s+alt="([^"]*)"(?:\s+style="max-width:100%;\s*height:\s*auto")?\s*\/?>\s*$/i.exec(text)
    if (local && !local[1].includes('..') && ++imageCount <= 24) return `<img src="${escape(local[1])}" alt="${escape(local[2])}" style="max-width:100%;height:auto" loading="lazy">`
    return /^<\/?(?:br|sub|sup|kbd|mark)\s*\/?>(?:\r?\n)?$/i.test(text) ? text : escape(text)
  }
  renderer.image = ({ href, text }) => {
    if (++imageCount > 24) return '<span>[Ảnh vượt giới hạn hiển thị]</span>'
    const alt = escape(text || 'Ảnh minh họa')
    if (href.startsWith('/content/') && /^\/content\/[a-z0-9_./-]+\.(svg|png|jpe?g|webp)$/i.test(href) && !href.includes('..')) return `<img src="${escape(href)}" alt="${alt}" loading="lazy" style="max-width:100%;height:auto">`
    let url: URL
    try { url = publicHttpsUrl(href) } catch { return `<span>[Ảnh không hỗ trợ URL này: ${alt}]</span>` }
    const loaded = loadedImages[url.href]
    if (loaded?.startsWith('blob:')) return `<span><img src="${escape(loaded)}" alt="${alt}" style="max-width:100%;height:auto" referrerpolicy="no-referrer"><button type="button" class="btn btn--quiet" data-image-unload="${escape(url.href)}">Ẩn ảnh</button></span>`
    return `<span class="remote-image"><button type="button" class="btn" data-image-url="${escape(url.href)}">Tải ảnh: ${alt}</button><small class="muted"> ${escape(url.hostname)} · chỉ tải khi bạn bấm; ảnh chưa được AI đọc/kiểm duyệt.</small></span>`
  }
  const raw = marked.parse(text, { async: false, breaks, renderer }) as string
  const clean = DOMPurify.sanitize(raw, { ALLOWED_URI_REGEXP: /^(?:(?:https?|blob):|[^a-z]|[a-z+.-]+(?:[^a-z+.-:]|$))/i })
  const doc = new DOMParser().parseFromString(`<div>${clean}</div>`, 'text/html')
  const used = new Set<string>()
  const headings: Heading[] = []
  doc.querySelectorAll('h1, h2, h3, h4').forEach((h) => {
    const base = 'h-' + slugify(h.textContent ?? '')
    let id = base
    for (let n = 2; used.has(id); n++) id = `${base}-${n}`
    used.add(id)
    h.id = id
    const level = Number(h.tagName[1])
    if (level === 2 || level === 3) headings.push({ id, text: (h.textContent ?? '').trim(), level })
  })
  doc.querySelectorAll('a[href]').forEach((a) => {
    const href = a.getAttribute('href') ?? ''
    if (href.startsWith('//') || href.includes('\\') || (!href.startsWith('/') && !href.startsWith('#') && !href.startsWith('https://'))) { a.removeAttribute('href'); return }
    if (href.startsWith('https://')) { try { publicHttpsUrl(href) } catch { a.removeAttribute('href'); return } }
    if (/^https?:\/\//.test(href)) {
      a.setAttribute('target', '_blank')
      a.setAttribute('rel', 'noreferrer noopener')
      a.setAttribute('data-external', 'true')
      a.setAttribute('title', 'Mở liên kết bên ngoài — hãy kiểm tra địa chỉ trước khi truy cập')
      a.setAttribute('aria-label', `${a.textContent ?? 'Liên kết'} (liên kết bên ngoài)`)
    }
  })
  return { html: doc.body.firstElementChild?.innerHTML ?? clean, headings }
}
