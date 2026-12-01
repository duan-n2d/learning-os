#!/usr/bin/env node
// Inventory and overlap report for the repository content.
//   node scripts/content-report.mjs
//   node scripts/content-report.mjs --check
import { createHash } from 'node:crypto'
import { existsSync, readdirSync, readFileSync } from 'node:fs'
import { join, relative } from 'node:path'
import { parse } from 'yaml'

const ROOT = join(import.meta.dirname, '..')
const TRACKS = join(ROOT, 'content', 'tracks')
const CONCEPTS = join(ROOT, 'content', 'concepts')
const check = process.argv.includes('--check')
const errors = []
const fail = (where, message) => errors.push(`${relative(ROOT, where)}: ${message}`)
const dirs = (dir) => existsSync(dir) ? readdirSync(dir, { withFileTypes: true }).filter((x) => x.isDirectory()) : []
const files = (dir, ext) => existsSync(dir) ? readdirSync(dir).filter((x) => x.endsWith(ext)).sort() : []
const read = (file) => readFileSync(file, 'utf8').replace(/^\uFEFF/, '').replace(/\r\n/g, '\n')
const hash = (text) => createHash('sha256').update(text).digest('hex')
const slug = (name) => name.replace(/\.(md|yaml|yml)$/, '').toLowerCase()

const conceptFiles = dirs(CONCEPTS).flatMap((group) => {
  const base = join(CONCEPTS, group.name)
  return files(base, '.yaml').map((name) => join(base, name))
})
const concepts = new Map()
const refsByConcept = new Map()
const unannotated = []
for (const file of conceptFiles) {
  let doc
  try { doc = parse(read(file)) } catch (e) { fail(file, `invalid YAML: ${e.message}`); continue }
  if (!doc?.id || !/^[a-z0-9-]+\/[a-z0-9-]+$/.test(doc.id)) fail(file, 'id must use namespace/slug')
  if (concepts.has(doc?.id)) fail(file, `duplicate concept id: ${doc.id}`)
  concepts.set(doc?.id, { ...doc, file })
  for (const field of ['prerequisites', 'related']) {
    if (doc?.[field] != null && !Array.isArray(doc[field])) fail(file, `${field} must be a list`)
    for (const target of doc?.[field] ?? []) {
      if (!concepts.has(target) && !conceptFiles.some((f) => {
        try { return parse(read(f))?.id === target } catch { return false }
      })) fail(file, `${field} points to unknown concept: ${target}`)
    }
  }
}

const tracks = new Map()
for (const dir of dirs(TRACKS)) {
  const id = dir.name
  const base = join(TRACKS, dir.name)
  const library = files(join(base, 'library'), '.md')
  const decks = files(join(base, 'decks'), '.yaml')
  const questions = files(join(base, 'questions'), '.yaml')
  const learn = files(join(base, 'learn'), '.yaml')
  const pathFile = join(base, 'path.yaml')
  let track
  try { track = parse(read(join(base, 'track.yaml'))) } catch (e) { fail(join(base, 'track.yaml'), `invalid YAML: ${e.message}`) }
  tracks.set(id, { id, track, library, decks, questions, learn, pathFile })
}

const checkConceptRefs = (file, refs, label) => {
  if (refs == null) return
  if (!Array.isArray(refs)) return fail(file, `${label} concepts must be a list`)
  for (const ref of refs) {
    const id = typeof ref === 'string' ? ref : ref?.id
    if (!concepts.has(id)) fail(file, `unknown ${label} concept: ${id}`)
    else refsByConcept.set(id, [...(refsByConcept.get(id) ?? []), { file, label }])
  }
}

for (const t of tracks.values()) {
  for (const [folder, label] of [['decks', 'deck'], ['learn', 'learn']] ) {
    for (const name of t[folder]) {
      const file = join(TRACKS, t.id, folder, name)
      try {
        const doc = parse(read(file)) ?? {}
        checkConceptRefs(file, doc.concepts, label)
        if (!Array.isArray(doc.concepts) || doc.concepts.length === 0) unannotated.push({ file, label })
      } catch (e) { fail(file, `invalid YAML: ${e.message}`) }
    }
  }
  for (const name of t.questions) {
    const file = join(TRACKS, t.id, 'questions', name)
    try {
      const doc = parse(read(file)) ?? {}
      checkConceptRefs(file, doc.concepts, 'question')
      for (const question of doc.questions ?? []) checkConceptRefs(file, question.concepts, 'question')
      if (!(Array.isArray(doc.concepts) && doc.concepts.length) && !(doc.questions ?? []).some((question) => Array.isArray(question.concepts) && question.concepts.length)) {
        unannotated.push({ file, label: 'question' })
      }
    } catch (e) { fail(file, `invalid YAML: ${e.message}`) }
  }
  if (existsSync(t.pathFile)) {
    const file = t.pathFile
    try {
      const doc = parse(read(file)) ?? {}
      for (const chapter of doc.chapters ?? []) for (const lesson of chapter.lessons ?? []) {
        checkConceptRefs(file, lesson.concepts, 'lesson')
        if (!Array.isArray(lesson.concepts) || lesson.concepts.length === 0) unannotated.push({ file: `${file}#${lesson.id}`, label: 'lesson' })
      }
    } catch (e) { fail(file, `invalid YAML: ${e.message}`) }
  }
}

const allArticles = []
for (const t of tracks.values()) {
  for (const name of t.library) {
    const file = join(TRACKS, t.id, 'library', name)
    const text = read(file)
    allArticles.push({ track: t.id, name, file, hash: hash(text) })
    const fm = text.match(/^---\n([\s\S]*?)\n---\n?/)
    if (fm) {
      try {
        const meta = parse(fm[1]) ?? {}
        checkConceptRefs(file, meta.concepts, 'article')
        if (!Array.isArray(meta.concepts) || meta.concepts.length === 0) unannotated.push({ file, label: 'article' })
      } catch (e) { fail(file, `invalid front matter: ${e.message}`) }
    } else unannotated.push({ file, label: 'article' })
  }
}

const exact = new Map()
for (const article of allArticles) exact.set(article.hash, [...(exact.get(article.hash) ?? []), article])
const exactGroups = [...exact.values()].filter((group) => group.length > 1)
const baseNames = new Map()
for (const t of tracks.values()) for (const name of t.library) baseNames.set(slug(name), [...(baseNames.get(slug(name)) ?? []), t.id])
const basenameGroups = [...baseNames.entries()].filter(([, owners]) => new Set(owners).size > 1)

const keywords = [
  ['delta', ['delta', 'lakehouse']],
  ['streaming', ['stream', 'streaming', 'kafka', 'cdc']],
  ['semantic', ['semantic', 'star-schema', 'text-to-sql']],
  ['security', ['security', 'access', 'governance', 'rls', 'catalog']],
  ['rag-ai', ['rag', 'embedding', 'vector', 'agent', 'llm']],
]
const keywordOverlap = keywords.map(([label, words]) => {
  const owners = [...tracks.values()].filter((t) => {
    const haystack = [...t.library, ...t.decks, ...t.questions, ...t.learn].join(' ').toLowerCase()
    return words.some((word) => haystack.includes(word))
  }).map((t) => t.id)
  return { label, owners }
}).filter((x) => x.owners.length > 1)

console.log(`Concepts: ${concepts.size}`)
console.log(`Tracks: ${tracks.size}`)
console.log(`Articles: ${allArticles.length}`)
console.log(`Exact duplicate article groups: ${exactGroups.length}`)
console.log(`Same-slug article groups: ${basenameGroups.length}`)
const linkedCount = [...refsByConcept.values()].reduce((sum, refs) => sum + refs.length, 0)
console.log(`Concept links: ${linkedCount}`)
console.log(`Concepts without linked content: ${[...concepts.keys()].filter((id) => !refsByConcept.has(id)).length}`)
console.log(`Unannotated content items: ${unannotated.length}`)
console.log('\nTrack inventory:')
for (const t of tracks.values()) console.log(`- ${t.id}: library=${t.library.length}, decks=${t.decks.length}, questions=${t.questions.length}, learn=${t.learn.length}, path=${existsSync(t.pathFile)}`)
console.log('\nSame-slug articles (possible contextual reuse):')
for (const [name, owners] of basenameGroups) console.log(`- ${name}: ${[...new Set(owners)].join(', ')}`)
console.log('\nTopic overlap (name-based signal, not a duplicate verdict):')
for (const item of keywordOverlap) console.log(`- ${item.label}: ${item.owners.join(', ')}`)
console.log('\nConcept coverage:')
for (const [id, doc] of concepts) {
  const refs = refsByConcept.get(id) ?? []
  const byType = [...new Set(refs.map((ref) => ref.label))].join(', ') || 'none'
  console.log(`- ${id}: ${refs.length} link(s) [${byType}]${refs.length === 0 ? ' ORPHAN' : ''}`)
}
console.log('\nUnannotated content (first 80):')
for (const item of unannotated.slice(0, 80)) console.log(`- ${item.label}: ${relative(ROOT, item.file)}`)
if (exactGroups.length) {
  console.log('\nExact duplicate articles:')
  for (const group of exactGroups) console.log(`- ${group.map((x) => `${x.track}/${x.name}`).join(' = ')}`)
}
if (errors.length) {
  console.error(`\n${errors.length} content graph error(s):\n- ${errors.join('\n- ')}`)
  process.exitCode = 1
}
if (check && errors.length === 0) console.log('\nConcept registry check passed.')
