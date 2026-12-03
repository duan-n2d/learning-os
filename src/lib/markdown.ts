import { marked } from 'marked'
import DOMPurify from 'dompurify'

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
export function renderMarkdown(text: string, breaks = true): { html: string; headings: Heading[] } {
  const raw = marked.parse(text, { async: false, breaks }) as string
  const clean = DOMPurify.sanitize(raw)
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
