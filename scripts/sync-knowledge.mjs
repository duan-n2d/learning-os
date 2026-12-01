#!/usr/bin/env node
// Copy the Vietnamese articles of github.com/duan-n2d/learning-data-platform into
// content/tracks/data-eng/library/ so they show up in the app's reading library.
//   node scripts/sync-knowledge.mjs            # needs network, overwrites the synced files
// Re-run it whenever the source repository changes, then commit the result.
import { mkdirSync, readdirSync, rmSync, writeFileSync } from 'node:fs'
import { join } from 'node:path'

const REPO = 'duan-n2d/learning-data-platform'
const OUT = join(import.meta.dirname, '..', 'content', 'tracks', 'data-eng', 'library')
const MARK = 'synced: learning-data-platform' // written into every synced file so we only ever delete our own

const CATEGORY = {
  'skills/data-engineering': 'Kỹ thuật dữ liệu',
  'skills/sql': 'SQL',
  'skills/python': 'Python',
  'skills/ai': 'AI cho dữ liệu',
  'skills/field-guide': 'Cẩm nang chuyên đề',
  'skills/references': 'Tài liệu tham khảo',
  projects: 'Dự án thực hành',
  roadmap: 'Lộ trình 24 tuần',
  '': 'Tổng quan',
}

// Shared concept IDs are emitted into synced front matter so a later sync does
// not discard graph annotations maintained by this repository.
const CONCEPTS = {
  'storage-warehousing-and-formats': ['data/object-storage', 'data/parquet', 'data/lakehouse'],
  'ingestion-cdc-and-streaming': ['data/cdc', 'data/streaming', 'data/kafka'],
  'semantic-layer': ['data/semantic-layer', 'ai/text-to-sql'],
  'access-control-rbac-rls-cls': ['security/access-control'],
}

const get = async (url) => {
  const res = await fetch(url, { headers: { 'user-agent': 'learning-os-sync' } })
  if (!res.ok) throw new Error(`${url}: HTTP ${res.status}`)
  return res
}

const tree = await (await get(`https://api.github.com/repos/${REPO}/git/trees/HEAD?recursive=1`)).json()
const files = tree.tree.filter((n) => n.type === 'blob' && /^content\/vi\/.*\.md$/.test(n.path)).map((n) => n.path)
console.log(`${files.length} articles found in ${REPO}`)

// slug per source file; fall back to a folder prefix on a name clash
const slugs = new Map()
const used = new Set()
for (const path of files) {
  const rel = path.replace(/^content\/vi\//, '')
  const parts = rel.replace(/\.md$/, '').split('/')
  let slug = parts.at(-1) === 'index' ? 'tong-quan' : parts.at(-1)
  slug = slug.toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-+|-+$/g, '')
  if (used.has(slug)) slug = `${parts.at(-2)}-${slug}`
  used.add(slug)
  slugs.set(rel.replace(/\.md$/, ''), slug)
}
const bySlugTail = new Map([...slugs].map(([k, v]) => [k.split('/').at(-1), v]))

for (const f of readdirSync(OUT, { withFileTypes: true }).filter((d) => d.isFile() && d.name.endsWith('.md')).map((d) => d.name)) {
  // only remove files this script wrote earlier
  const text = (await import('node:fs')).readFileSync(join(OUT, f), 'utf8')
  if (text.includes(MARK)) rmSync(join(OUT, f))
}
mkdirSync(OUT, { recursive: true })

let written = 0
for (const path of files) {
  const rel = path.replace(/^content\/vi\//, '').replace(/\.md$/, '')
  const raw = (await (await get(`https://raw.githubusercontent.com/${REPO}/HEAD/${path}`)).text()).replace(/\r\n/g, '\n')
  const m = raw.match(/^---\n([\s\S]*?)\n---\n?/)
  const fm = {}
  if (m) {
    for (const line of m[1].split('\n')) {
      const kv = line.match(/^([a-z_]+):\s*(.*)$/)
      if (kv) fm[kv[1]] = kv[2].trim()
    }
  }
  let body = (m ? raw.slice(m[0].length) : raw).trim()
  // The source site uses HTML card grids on its home page; keep only the prose.
  body = body.replace(/<div class="card-grid">[\s\S]*?<\/div>\s*<\/div>\s*(?=\n)/g, '')
  body = body.replace(/<\/?div[^>]*>/g, '')
  // Site links (…/x.html) become in-app links; links to pages we did not copy lose the link but keep the text.
  body = body.replace(/\[([^\]]+)\]\(([^)\s]+?)\.html(#[^)]*)?\)/g, (_, text, target, hash) => {
    const slug = bySlugTail.get(target.split('/').at(-1))
    return slug ? `[${text}](/library/data-eng/${slug}${hash ?? ''})` : text
  })
  const folder = rel.includes('/') ? rel.split('/').slice(0, -1).join('/') : ''
  const category = CATEGORY[folder] ?? 'Khác'
  const tags = (fm.tags ?? '').replace(/^\[|\]$/g, '').split(',').map((t) => t.trim()).filter(Boolean)
  const q = (s) => `"${String(s).replace(/\\/g, '\\\\').replace(/"/g, '\\"')}"`
  const head = [
    '---',
    `title: ${q(fm.title ?? slugs.get(rel))}`,
    `summary: ${q(fm.description ?? '')}`,
    `category: ${q(category)}`,
    `order: ${Number(fm.order) || 0}`,
    tags.length ? `tags: [${tags.map(q).join(', ')}]` : null,
    CONCEPTS[slugs.get(rel)]?.length ? `concepts: [${CONCEPTS[slugs.get(rel)].join(', ')}]` : null,
    `source_repo: ${q(`https://github.com/${REPO}/blob/main/${path}`)}`,
    `# ${MARK}`,
    '---',
    '',
  ].filter((l) => l !== null)
  writeFileSync(join(OUT, `${slugs.get(rel)}.md`), head.join('\n') + body + '\n')
  written++
}
console.log(`${written} files written to ${OUT}`)
