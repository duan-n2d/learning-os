#!/usr/bin/env node
// Validate content/tracks/**.yaml and load it into D1.
//   node scripts/seed.mjs --check    validate only
//   node scripts/seed.mjs --local    apply to the local dev database
//   node scripts/seed.mjs --remote   apply to the Cloudflare D1 database
import { createHash } from 'node:crypto'
import { execFileSync } from 'node:child_process'
import { supportsLessonChat } from '../shared/lesson-chat.ts'
import { existsSync, readdirSync, readFileSync, writeFileSync } from 'node:fs'
import { join, basename } from 'node:path'
import { parse } from 'yaml'

const ROOT = join(import.meta.dirname, '..')
const TRACKS = join(ROOT, 'content', 'tracks')
const CONCEPTS = join(ROOT, 'content', 'concepts')
const emitAt = process.argv.indexOf('--emit-sql')
const lessonChatOnly = process.argv.includes('--lesson-chat-only')
const lessonChatSql = []
// Additive curriculum release: full source validation, but no global pruning,
// retirements, or other-track writes when publishing the System Design track.
const sysdesignOnly = process.argv.includes('--sysdesign-only')
// Same scope rules for the Data & AI Roadmap, which a full remote seed leaves out.
const ROADMAP = 'data-ai-roadmap'
const roadmapOnly = process.argv.includes('--roadmap-only')
// The same additive scope for any one track: --track-only de
const trackAt = process.argv.indexOf('--track-only')
const trackOnly = trackAt >= 0 ? String(process.argv[trackAt + 1] ?? '') : null
if (trackOnly != null && !/^[a-z0-9-]+$/.test(trackOnly.replace(/^--.*/, ''))) throw Error('--track-only requires a track id')
if ([sysdesignOnly, lessonChatOnly, roadmapOnly, trackOnly != null].filter(Boolean).length > 1) throw Error('Choose exactly one scoped seed mode')
const scopedTrack = sysdesignOnly ? 'sysdesign' : roadmapOnly ? ROADMAP : trackOnly
let currentTrack = null
const trackRanges = new Map(), scopedConcepts = new Set(), conceptUpserts = new Map()

if (emitAt >= 0 && (!process.argv[emitAt + 1] || process.argv[emitAt + 1].startsWith('--'))) throw Error('--emit-sql requires an output path')
const mode = emitAt >= 0 ? 'emit' : process.argv.includes('--remote') ? 'remote' : process.argv.includes('--local') ? 'local' : 'check'

const identityFile = join(ROOT, 'content', 'identities', 'cards.json')
const identities = existsSync(identityFile) ? JSON.parse(readFileSync(identityFile, 'utf8')) : { overrides: [], retirements: [] }
const identityKeys = new Set(), identityIds = new Set()
for (const row of identities.overrides) {
  const key = JSON.stringify([row.deck_id, row.front.trim()])
  if (!/^s_[a-f0-9]{16}$/.test(row.id) || identityKeys.has(key) || identityIds.has(row.id)) throw Error('Invalid/duplicate stable card identity')
  identityKeys.add(key); identityIds.add(row.id)
}
const seenIdentityKeys = new Set()

const errors = []
const err = (file, msg) => errors.push(`${file}: ${msg}`)
/** Text a lesson step can play aloud. Absent keys stay absent, so older lessons keep their exact stored payload. */
const hearable = (st) => Object.fromEntries(['examples', 'sounds'].filter((k) => Array.isArray(st[k])).map((k) => [k,
  st[k].map((x) => Object.fromEntries(['text', 'vi', 'literal', 'reading', 'say'].filter((f) => x?.[f] != null).map((f) => [f, String(x[f])])))]))
const hash = (...parts) => createHash('sha1').update(parts.join('\u0000')).digest('hex').slice(0, 16)
const q = (v) => (v == null ? 'NULL' : typeof v === 'number' ? String(v) : `'${String(v).replace(/'/g, "''")}'`)
const yamlFiles = (dir) => (existsSync(dir) ? readdirSync(dir).filter((f) => /\.ya?ml$/.test(f)).sort() : [])

const questionIdentityFile = join(ROOT, 'content', 'identities', 'questions.json')
const questionIdentities = existsSync(questionIdentityFile) ? JSON.parse(readFileSync(questionIdentityFile, 'utf8')) : { retirements: [] }
const questionRetirements = questionIdentities.retirements
const questionVersions = questionIdentities.versions ?? []
const masteryLineages = questionIdentities.mastery_lineages ?? []
if (!Array.isArray(questionRetirements) || !Array.isArray(questionVersions) || !Array.isArray(masteryLineages)) throw Error('Invalid question identity manifest')
const versionByBaseId = new Map(), versionIds = new Set(), seenVersions = new Set()
for (const row of questionVersions) {
  if (!/^s_[a-f0-9]{16}$/.test(row.base_id) || !/^s_[a-f0-9]{16}$/.test(row.id) ||
      !/^[a-f0-9]{64}$/.test(row.payload_sha256) || typeof row.track_id !== 'string' ||
      row.id !== `s_${hash(row.base_id, row.payload_sha256)}` || versionByBaseId.has(row.base_id) || versionIds.has(row.id) ||
      !questionRetirements.some(r => r.id === row.base_id && r.replacement_id === row.id && r.track_id === row.track_id)) {
    throw Error('Invalid question version manifest: ' + row.base_id)
  }
  versionByBaseId.set(row.base_id, row); versionIds.add(row.id)
}
// Retired historical question concept links remain visible in old exam reviews.
// The manifest is validated against the complete current source before any SQL is emitted.
const retainedQuestionLinks = questionRetirements.length
  ? ` AND NOT (content_type='question' AND content_id IN (${questionRetirements.map(r => q(r.id)).join(',')}))`
  : ''

const relations = { content_concepts: new Map(), concept_edges: new Map() }
function seedRelation(table, values) {
  if (table === 'content_concepts' && scopedTrack && currentTrack === scopedTrack) scopedConcepts.add(values[2])
  const cols = table === 'content_concepts' ? ['content_type','content_id','concept_id','role'] : ['from_id','to_id','type','position']
  const key = JSON.stringify(values.slice(0, 3)), existing = relations[table].get(key)
  if (existing) { if (JSON.stringify(existing) !== JSON.stringify(values)) throw Error(`Conflicting seed relation: ${table} ${key}`); return }
  relations[table].set(key, values)
  const field = cols[3]
  sql.push(`INSERT INTO ${table} (${cols.join(',')},source) VALUES (${values.map(q).join(',')},'seed') ON CONFLICT(${cols.slice(0,3).join(',')}) DO UPDATE SET ${field}=excluded.${field} WHERE ${table}.source='seed' AND ${table}.${field} IS NOT excluded.${field};`)
}
function pruneRelations(table) {
  const cols = table === 'content_concepts' ? ['content_type','content_id','concept_id','role'] : ['from_id','to_id','type','position']
  const rows = [...relations[table].values()]
  const keepHistorical = table === 'content_concepts' ? retainedQuestionLinks : ''
  if (!rows.length) return `DELETE FROM ${table} WHERE source='seed'${keepHistorical};`
  // Disjoint binary-collation ranges cover the entire key space, including old
  // keys absent from the manifest. Each statement stays below D1's query limit.
  // Do not prune against independent VALUES chunks: that would delete rows in
  // the other chunks and recreate the write amplification on every replay.
  const keyIndex = table === 'content_concepts' ? 1 : 0, keyColumn = cols[keyIndex]
  const compare = (a, b) => Buffer.compare(Buffer.from(a), Buffer.from(b))
  rows.sort((a, b) => compare(a[keyIndex], b[keyIndex]))
  function range(values, lower, upper) {
    const bounds = [lower == null ? '' : `${keyColumn}>=${q(lower)} COLLATE BINARY`, upper == null ? '' : `${keyColumn}<${q(upper)} COLLATE BINARY`].filter(Boolean)
    const result = `WITH desired(${cols.join(',')}) AS (VALUES ${values.map(row => '('+row.map(q).join(',')+')').join(',')}) DELETE FROM ${table} WHERE source='seed'${keepHistorical}${bounds.map(b => ` AND ${b}`).join('')} AND NOT EXISTS(SELECT 1 FROM desired d WHERE ${cols.slice(0,3).map(c => `d.${c}=${table}.${c}`).join(' AND ')});`
    if (Buffer.byteLength(result) <= 90000) return result
    if (values.length < 2) throw Error(`Single seed relation exceeds safe query size: ${table}`)
    let split = Math.floor(values.length / 2)
    while (split < values.length && values[split][keyIndex] === values[split - 1][keyIndex]) split++
    if (split === values.length) {
      split = Math.floor(values.length / 2)
      while (split > 0 && values[split][keyIndex] === values[split - 1][keyIndex]) split--
    }
    if (!split || split === values.length) throw Error(`Single seed relation key exceeds safe query size: ${table}; reduce associations before seeding`)
    const boundary = values[split][keyIndex]
    return range(values.slice(0, split), lower, boundary) + '\n' + range(values.slice(split), boundary, upper)
  }
  return range(rows, null, null)
}
const sql = []
const questionSqlIndex = new Map()
const questionTracks = new Map()
let repeatedQuestionIds = 0
const now = Date.now()
let nTracks = 0, nDecks = 0, nCards = 0, nQuestions = 0, nLessons = 0, nArticles = 0, nLearn = 0, nPlans = 0, nConcepts = 0
const articleIds = new Set()
const linkChecks = [] // { where, target } internal /library/... links to verify once every track is read
const POSITIONAL = /tất cả|cả hai|cả [a-d]|không đáp án nào|không phương án nào|all of the above|none of the above|both [a-d]|[a-d] (và|and|&) [a-d]|[a-d], [a-d]/i
const mdFiles = (dir) => (existsSync(dir) ? readdirSync(dir).filter((f) => /\.md$/.test(f)).sort() : [])

// Shared concept registry. Concepts are loaded before tracks so every article
// association can safely reference one during the same seed transaction.
const conceptFiles = existsSync(CONCEPTS)
  ? readdirSync(CONCEPTS, { withFileTypes: true })
      .filter((d) => d.isDirectory())
      .flatMap((d) => yamlFiles(join(CONCEPTS, d.name)).map((f) => join(CONCEPTS, d.name, f)))
  : []
const conceptDocs = new Map()
for (const file of conceptFiles) {
  let doc
  try { doc = parse(readFileSync(file, 'utf8')) } catch (e) { err(file, e.message); continue }
  if (!doc?.id || !/^[a-z0-9-]+\/[a-z0-9-]+$/.test(doc.id)) { err(file, 'concept id must use namespace/slug'); continue }
  if (conceptDocs.has(doc.id)) { err(file, `duplicate concept id: ${doc.id}`); continue }
  conceptDocs.set(doc.id, { ...doc, file })
}
for (const [id, doc] of conceptDocs) {
  for (const field of ['prerequisites', 'related']) {
    if (doc[field] != null && !Array.isArray(doc[field])) err(doc.file, `${field} must be a list`)
    for (const target of doc[field] ?? []) if (!conceptDocs.has(target)) err(doc.file, `${field} points to unknown concept: ${target}`)
  }
}
const contentRelationsPruneAt = sql.length; sql.push('')
const conceptRelationsPruneAt = sql.length; sql.push('')
sql.push(`DELETE FROM concepts WHERE source = 'seed'${conceptDocs.size ? ` AND id NOT IN (${[...conceptDocs.keys()].map(q).join(', ')})` : ''};`)
for (const [id, doc] of conceptDocs) {
  sql.push(
    `INSERT INTO concepts (id, title, kind, summary, aliases, source, created_at) VALUES (${q(id)}, ${q(String(doc.title ?? id))}, ${q(String(doc.kind ?? 'concept'))}, ${q(String(doc.summary ?? ''))}, ${q(JSON.stringify(Array.isArray(doc.aliases) ? doc.aliases.map(String) : []))}, 'seed', ${now + nConcepts})
     ON CONFLICT(id) DO UPDATE SET title = excluded.title, kind = excluded.kind, summary = excluded.summary, aliases = excluded.aliases WHERE concepts.source = 'seed' AND (concepts.title IS NOT excluded.title OR concepts.kind IS NOT excluded.kind OR concepts.summary IS NOT excluded.summary OR concepts.aliases IS NOT excluded.aliases);`,
  )
  conceptUpserts.set(id, sql.at(-1))
  nConcepts++
}
for (const [id, doc] of conceptDocs) {
  for (const type of ['prerequisite', 'related']) {
    for (const [position, target] of (doc[type === 'prerequisite' ? 'prerequisites' : 'related'] ?? []).entries()) {
      seedRelation('concept_edges', [id, target, type, position])
    }
  }
}

for (const dir of existsSync(TRACKS) ? readdirSync(TRACKS, { withFileTypes: true }).filter((d) => d.isDirectory()) : []) {
  const base = join(TRACKS, dir.name)
  const trackFile = join(base, 'track.yaml')
  if (!existsSync(trackFile)) { err(dir.name, 'missing track.yaml'); continue }
  let t
  try { t = parse(readFileSync(trackFile, 'utf8')) } catch (e) { err(trackFile, e.message); continue }
  if (!t?.id || !/^[a-z0-9-]+$/.test(t.id)) err(trackFile, 'id must be a-z0-9-')
  if (!['language', 'tech', 'cert'].includes(t?.kind)) err(trackFile, 'kind must be language | tech | cert')
  if (!t?.name) err(trackFile, 'missing name')
  currentTrack = t?.id
  const trackSqlStart = sql.length
  const domainIds = new Set((t?.exam?.domains ?? []).map((d) => d.id))
  const exam = t?.exam
    ? {
        title: String(t.exam.title ?? `Thi thử: ${t.name}`),
        questions: Number(t.exam.questions ?? 40),
        minutes: Number(t.exam.minutes ?? 60),
        pass_pct: Number(t.exam.pass_pct ?? 70),
        domains: (t.exam.domains ?? []).map((d) => ({ id: String(d.id), name: String(d.name ?? d.id), weight: Number(d.weight ?? 1) })),
      }
    : null
  sql.push(
    `INSERT INTO tracks (id, kind, name, description, lang, exam, source, created_at) VALUES (${q(t.id)}, ${q(t.kind)}, ${q(t.name)}, ${q(t.description ?? '')}, ${q(t.lang ?? null)}, ${q(exam ? JSON.stringify(exam) : null)}, 'seed', ${now + nTracks})
     ON CONFLICT(id) DO UPDATE SET kind = excluded.kind, name = excluded.name, description = excluded.description, lang = excluded.lang, exam = excluded.exam WHERE (tracks.kind IS NOT excluded.kind OR tracks.name IS NOT excluded.name OR tracks.description IS NOT excluded.description OR tracks.lang IS NOT excluded.lang OR tracks.exam IS NOT excluded.exam);`,
  )
  nTracks++

  for (const f of yamlFiles(join(base, 'decks'))) {
    const file = join(base, 'decks', f)
    let d
    try { d = parse(readFileSync(file, 'utf8')) } catch (e) { err(file, e.message); continue }
    if (!d?.id) { err(file, 'missing id'); continue }
    sql.push(
      `INSERT INTO decks (id, track_id, name, description, source, created_at) VALUES (${q(d.id)}, ${q(t.id)}, ${q(d.name ?? d.id)}, ${q(d.description ?? '')}, 'seed', ${now + nDecks})
       ON CONFLICT(id) DO UPDATE SET name = excluded.name, description = excluded.description WHERE (decks.name IS NOT excluded.name OR decks.description IS NOT excluded.description);`,
    )
    if (d.concepts != null && !Array.isArray(d.concepts)) err(file, 'concepts must be a list')
    for (const ref of d.concepts ?? []) {
      const concept = typeof ref === 'string' ? ref : ref?.id
      const role = typeof ref === 'object' && ref?.role ? String(ref.role) : 'practices'
      if (!conceptDocs.has(concept)) err(file, `unknown deck concept: ${concept}`)
      else seedRelation('content_concepts', ['deck', d.id, concept, role])
    }
    nDecks++
    const fronts = new Set()
    ;(d.cards ?? []).forEach((c, i) => {
      if (!c?.front || !c?.back) return err(file, `card #${i + 1} is missing front/back`)
      const front = String(c.front).trim()
      if (fronts.has(front)) return err(file, `duplicate card front: ${front}`)
      fronts.add(front)
      const identityKey = JSON.stringify([d.id, front])
      const identity = identities.overrides.find(row => row.deck_id === d.id && row.front.trim() === front)
      if (identity) { if (identity.track_id !== t.id) return err(file, 'Stable card identity belongs to another track'); seenIdentityKeys.add(identityKey) }
      const id = identity?.id ?? `s_${hash(d.id, front)}`
      const tags = JSON.stringify(Array.isArray(c.tags) ? c.tags.map(String) : [])
      const extra = c.extra && typeof c.extra === 'object' ? JSON.stringify(c.extra) : null
      sql.push(
        `INSERT INTO cards (id, deck_id, front, back, reading, han_viet, example, tags, position, source, created_at, extra) VALUES (${q(id)}, ${q(d.id)}, ${q(front)}, ${q(String(c.back).trim())}, ${q(c.reading ?? null)}, ${q(c.han_viet ?? null)}, ${q(c.example ?? null)}, ${q(tags)}, ${i}, 'seed', ${now}, ${q(extra)})
         ON CONFLICT(id) DO UPDATE SET deck_id = excluded.deck_id, extra = COALESCE(excluded.extra, cards.extra), back = excluded.back, reading = excluded.reading, han_viet = excluded.han_viet, example = excluded.example, tags = excluded.tags, position = excluded.position WHERE cards.source = 'seed' AND (cards.deck_id IS NOT excluded.deck_id OR cards.back IS NOT excluded.back OR cards.reading IS NOT excluded.reading OR cards.han_viet IS NOT excluded.han_viet OR cards.example IS NOT excluded.example OR cards.tags IS NOT excluded.tags OR cards.position IS NOT excluded.position OR cards.extra IS NOT COALESCE(excluded.extra, cards.extra));`,
      )
      nCards++
    })
  }

  const kept = []
  for (const f of mdFiles(join(base, 'library'))) {
    const file = join(base, 'library', f)
    const slug = f.replace(/\.md$/, '')
    if (!/^[a-z0-9-]+$/.test(slug)) { err(file, 'file name must be a-z0-9- (it becomes the article id)'); continue }
    const raw = readFileSync(file, 'utf8').replace(/^\uFEFF/, '').replace(/\r\n/g, '\n')
    const m = raw.match(/^---\n([\s\S]*?)\n---\n?/)
    let meta = {}
    if (m) { try { meta = parse(m[1]) ?? {} } catch (e) { err(file, `front matter: ${e.message}`); continue } }
    const body = (m ? raw.slice(m[0].length) : raw).trim()
    const h1 = body.match(/^#\s+(.+)$/m)
    const title = String(meta.title ?? (h1 ? h1[1] : '')).trim()
    if (!title) { err(file, 'missing title (front matter or a # heading)'); continue }
    if (body.length < 200) { err(file, 'article body is too short'); continue }
    const id = `${t.id}/${slug}`
    articleIds.add(id)
    kept.push(id)
    for (const l of body.matchAll(/\]\(\/library\/([a-z0-9-]+\/[a-z0-9-]+)(?:#[^)]*)?\)/g)) linkChecks.push({ where: file, target: l[1] })
    const minutes = Number(meta.minutes) > 0 ? Number(meta.minutes) : Math.max(1, Math.round(body.split(/\s+/).length / 180))
    const tags = JSON.stringify(Array.isArray(meta.tags) ? meta.tags.map(String) : [])
    sql.push(
      `INSERT INTO articles (id, track_id, slug, title, summary, category, level, minutes, position, tags, body, source, created_at, updated_at) VALUES (${q(id)}, ${q(t.id)}, ${q(slug)}, ${q(title)}, ${q(String(meta.summary ?? meta.description ?? ''))}, ${q(String(meta.category ?? ''))}, ${q(meta.level == null ? null : String(meta.level))}, ${minutes}, ${Number(meta.order ?? 0) || 0}, ${q(tags)}, ${q(body)}, 'seed', ${now}, ${now})
       ON CONFLICT(id) DO UPDATE SET title = excluded.title, summary = excluded.summary, category = excluded.category, level = excluded.level, minutes = excluded.minutes, position = excluded.position, tags = excluded.tags, body = excluded.body, updated_at = excluded.updated_at WHERE articles.source = 'seed' AND (articles.title IS NOT excluded.title OR articles.summary IS NOT excluded.summary OR articles.category IS NOT excluded.category OR articles.level IS NOT excluded.level OR articles.minutes IS NOT excluded.minutes OR articles.position IS NOT excluded.position OR articles.tags IS NOT excluded.tags OR articles.body IS NOT excluded.body);`,
    )
    if (meta.concepts != null && !Array.isArray(meta.concepts)) err(file, 'concepts must be a list')
    for (const ref of meta.concepts ?? []) {
      const concept = typeof ref === 'string' ? ref : ref?.id
      const role = typeof ref === 'object' && ref?.role ? String(ref.role) : 'related'
      if (!conceptDocs.has(concept)) err(file, `unknown article concept: ${concept}`)
      else seedRelation('content_concepts', ['article', id, concept, role])
    }
    nArticles++
  }
  // Articles removed from the repo disappear from the app; uploaded and user-written ones are never touched.
  sql.push(`DELETE FROM articles WHERE track_id = ${q(t.id)} AND source = 'seed'${kept.length ? ` AND id NOT IN (${kept.map(q).join(', ')})` : ''};`)

  // Step-by-step lessons: content/tracks/<track>/learn/*.yaml (format in content/README.md).
  const learnKept = []
  for (const f of yamlFiles(join(base, 'learn'))) {
    const file = join(base, 'learn', f)
    let L
    try { L = parse(readFileSync(file, 'utf8')) } catch (e) { err(file, e.message); continue }
    const slug = String(L?.id ?? '')
    if (!/^[a-z0-9-]+$/.test(slug)) { err(file, 'id must be a-z0-9-'); continue }
    if (!L.title || !L.chapter) { err(file, 'missing title or chapter'); continue }
    const nodes = Array.isArray(L.diagram?.nodes) ? L.diagram.nodes : []
    const edges = Array.isArray(L.diagram?.edges) ? L.diagram.edges : []
    const nodeIds = new Set()
    for (const n of nodes) {
      if (!n?.id || !n?.label) { err(file, 'every diagram node needs id and label'); continue }
      if (nodeIds.has(n.id)) err(file, `duplicate node id ${n.id}`)
      nodeIds.add(n.id)
      if (!(n.x >= 0 && n.x <= 100 && n.y >= 0 && n.y <= 60)) err(file, `node ${n.id}: x must be 0-100 and y 0-60`)
    }
    const edgeIds = new Set()
    for (const e of edges) {
      if (!e?.id) { err(file, 'every diagram edge needs an id'); continue }
      if (edgeIds.has(e.id)) err(file, `duplicate edge id ${e.id}`)
      edgeIds.add(e.id)
      if (!nodeIds.has(e.from) || !nodeIds.has(e.to)) err(file, `edge ${e.id} points at an unknown node`)
    }
    const steps = Array.isArray(L.steps) ? L.steps : []
    if (steps.length < 4 || steps.length > 14) err(file, `needs 4-14 steps, has ${steps.length}`)
    steps.forEach((st, i) => {
      const where = `${file} step #${i + 1}`
      if (!st?.title || !st?.body) return err(where, 'missing title or body')
      for (const k of ['show', 'flow', 'focus']) {
        if (st[k] != null && !Array.isArray(st[k])) err(where, `${k} must be a list`)
      }
      for (const id of st.show ?? []) if (!nodeIds.has(id)) err(where, `show: unknown node ${id}`)
      for (const id of st.focus ?? []) if (!nodeIds.has(id)) err(where, `focus: unknown node ${id}`)
      for (const id of st.flow ?? []) if (!edgeIds.has(id)) err(where, `flow: unknown edge ${id}`)
      for (const k of ['examples', 'sounds']) {
        if (st[k] == null) continue
        if (!Array.isArray(st[k]) || !st[k].length) { err(where, `${k} must be a non-empty list`); continue }
        for (const x of st[k]) if (!x?.text || !x?.vi) err(where, `${k}: every entry needs text and vi`)
      }
    })
    const check = Array.isArray(L.check) ? L.check : []
    check.forEach((c, i) => {
      const where = `${file} check #${i + 1}`
      if (!c?.q || !Array.isArray(c.options) || c.options.length < 2) return err(where, 'needs q and at least 2 options')
      if (!Number.isInteger(c.answer) || c.answer < 0 || c.answer >= c.options.length) err(where, 'answer must be a valid option index')
    })
    const id = `${t.id}/${slug}`
    learnKept.push(id)
    const data = {
      learn: Array.isArray(L.learn) ? L.learn.map(String) : [],
      diagram: nodes.length ? { nodes, edges } : null,
      steps: steps.map((st) => ({ title: String(st.title), tag: st.tag ?? null, body: String(st.body), key: st.key ?? null, note: st.note ?? null, show: st.show ?? null, flow: st.flow ?? [], focus: st.focus ?? [], ...hearable(st) })),
      check: check.map((c) => ({ q: String(c.q), options: c.options.map(String), answer: c.answer, why: c.why ?? '' })),
    }
    for (const l of JSON.stringify(data).matchAll(/\]\(\/library\/([a-z0-9-]+\/[a-z0-9-]+)(?:#[^)]*)?\)/g)) linkChecks.push({ where: file, target: l[1] })
    sql.push(
      `INSERT INTO learn_lessons (id, track_id, slug, chapter, position, title, level, minutes, summary, steps, data, source, created_at) VALUES (${q(id)}, ${q(t.id)}, ${q(slug)}, ${q(String(L.chapter))}, ${Number(L.order ?? 0) || 0}, ${q(String(L.title))}, ${q(L.level ?? null)}, ${Number(L.minutes) > 0 ? Number(L.minutes) : 10}, ${q(String(L.summary ?? ''))}, ${steps.length}, ${q(JSON.stringify(data))}, 'seed', ${now})
       ON CONFLICT(id) DO UPDATE SET chapter = excluded.chapter, position = excluded.position, title = excluded.title, level = excluded.level, minutes = excluded.minutes, summary = excluded.summary, steps = excluded.steps, data = excluded.data WHERE (learn_lessons.chapter IS NOT excluded.chapter OR learn_lessons.position IS NOT excluded.position OR learn_lessons.title IS NOT excluded.title OR learn_lessons.level IS NOT excluded.level OR learn_lessons.minutes IS NOT excluded.minutes OR learn_lessons.summary IS NOT excluded.summary OR learn_lessons.steps IS NOT excluded.steps OR learn_lessons.data IS NOT excluded.data);`,
    )
    if (lessonChatOnly && supportsLessonChat(id)) lessonChatSql.push(sql.at(-1))
    if (L.concepts != null && !Array.isArray(L.concepts)) err(file, 'concepts must be a list')
    for (const ref of L.concepts ?? []) {
      const concept = typeof ref === 'string' ? ref : ref?.id
      const role = typeof ref === 'object' && ref?.role ? String(ref.role) : 'practices'
      if (!conceptDocs.has(concept)) err(file, `unknown learn concept: ${concept}`)
      else seedRelation('content_concepts', ['learn', id, concept, role])
    }
    nLearn++
  }
  sql.push(`DELETE FROM learn_lessons WHERE track_id = ${q(t.id)} AND source = 'seed'${learnKept.length ? ` AND id NOT IN (${learnKept.map(q).join(', ')})` : ''};`)

  // 30-day plan: content/tracks/<track>/month.yaml (format in content/README.md).
  const monthFile = join(base, 'month.yaml')
  if (existsSync(monthFile)) {
    let M
    try { M = parse(readFileSync(monthFile, 'utf8')) } catch (e) { err(monthFile, e.message); M = null }
    if (M) {
      const slugs = new Set(learnKept.map((id) => id.split('/')[1]))
      const deckIds = new Set()
      for (const f of yamlFiles(join(base, 'decks'))) { try { deckIds.add(parse(readFileSync(join(base, 'decks', f), 'utf8'))?.id) } catch {} }
      const T = M.targets ?? {}
      for (const k of ['words', 'mastered', 'lessons', 'quiz_pct', 'mock_pct', 'active_days']) if (!(Number(T[k]) > 0)) err(monthFile, `targets.${k} must be a positive number`)
      if (!Array.isArray(M.weeks) || M.weeks.length < 1) err(monthFile, 'weeks must be a list')
      if (!Array.isArray(M.outcomes) || M.outcomes.length < 3) err(monthFile, 'outcomes needs at least 3 items')
      for (const [i, w] of (M.weeks ?? []).entries()) {
        if (!w?.title || !w?.goal) err(monthFile, `week ${i + 1}: needs title and goal`)
        for (const s of w?.lessons ?? []) if (!slugs.has(s)) err(monthFile, `week ${i + 1}: unknown step lesson ${s}`)
        for (const d of w?.decks ?? []) if (!deckIds.has(d)) err(monthFile, `week ${i + 1}: unknown deck ${d}`)
      }
      const plan = {
        title: String(M.title ?? `${t.name} — 30 ngày đầu`),
        daily_minutes: Number(M.daily_minutes) > 0 ? Number(M.daily_minutes) : 30,
        targets: Object.fromEntries(['words', 'mastered', 'lessons', 'quiz_pct', 'mock_pct', 'active_days'].map((k) => [k, Number(T[k]) || 0])),
        outcomes: (M.outcomes ?? []).map(String),
        weeks: (M.weeks ?? []).map((w) => ({ title: String(w.title ?? ''), goal: String(w.goal ?? ''), lessons: (w.lessons ?? []).map(String), decks: (w.decks ?? []).map(String), daily: (w.daily ?? []).map(String), checkpoint: String(w.checkpoint ?? '') })),
      }
      sql.push(`INSERT INTO track_plans (track_id, data) VALUES (${q(t.id)}, ${q(JSON.stringify(plan))}) ON CONFLICT(track_id) DO UPDATE SET data = excluded.data WHERE (track_plans.data IS NOT excluded.data);`)
      nPlans++
    }
  } else sql.push(`DELETE FROM track_plans WHERE track_id = ${q(t.id)};`)

  const pathFile = join(base, 'path.yaml')
  if (existsSync(pathFile)) {
    let p
    try { p = parse(readFileSync(pathFile, 'utf8')) } catch (e) { err(pathFile, e.message); p = null }
    const lessonIds = new Set()
    ;(p?.chapters ?? []).forEach((ch, ci) => {
      if (!ch?.id || !ch?.title) return err(pathFile, `chapter #${ci + 1} is missing id/title`)
      const chId = `${t.id}--${ch.id}`
      sql.push(
        `INSERT INTO chapters (id, track_id, position, title) VALUES (${q(chId)}, ${q(t.id)}, ${ci + 1}, ${q(ch.title)})
         ON CONFLICT(id) DO UPDATE SET position = excluded.position, title = excluded.title WHERE (chapters.position IS NOT excluded.position OR chapters.title IS NOT excluded.title);`,
      )
      ;(ch.lessons ?? []).forEach((l, li) => {
        const where = `${pathFile} ${ch.id} lesson #${li + 1}`
        if (!l?.id || !l?.title) return err(where, 'missing id/title')
        if (lessonIds.has(l.id)) return err(where, `duplicate lesson id: ${l.id}`)
        lessonIds.add(l.id)
        const resources = (l.resources ?? []).map((r) => ({ title: String(r?.title ?? ''), url: String(r?.url ?? '') }))
        for (const r of resources) {
          if (/^\/library\/[a-z0-9-]+\/[a-z0-9-]+$/.test(r.url) && r.title) linkChecks.push({ where, target: r.url.slice('/library/'.length) })
          else if (!/^https:\/\//.test(r.url) || !r.title) err(where, `resource needs a title and an https url or a /library/<track>/<slug> link: ${r.url}`)
        }
        if (l.domain && domainIds.size && !domainIds.has(l.domain)) err(where, `domain "${l.domain}" is not in exam.domains`)
        sql.push(
          `INSERT INTO lessons (id, chapter_id, track_id, position, title, minutes, guide, resources, deck_id, domain) VALUES (${q(`${t.id}--${l.id}`)}, ${q(chId)}, ${q(t.id)}, ${li + 1}, ${q(l.title)}, ${Number(l.minutes ?? 25)}, ${q(l.guide ?? '')}, ${q(JSON.stringify(resources))}, ${q(l.deck ?? null)}, ${q(l.domain ?? null)})
           ON CONFLICT(id) DO UPDATE SET chapter_id = excluded.chapter_id, position = excluded.position, title = excluded.title, minutes = excluded.minutes, guide = excluded.guide, resources = excluded.resources, deck_id = excluded.deck_id, domain = excluded.domain WHERE (lessons.chapter_id IS NOT excluded.chapter_id OR lessons.position IS NOT excluded.position OR lessons.title IS NOT excluded.title OR lessons.minutes IS NOT excluded.minutes OR lessons.guide IS NOT excluded.guide OR lessons.resources IS NOT excluded.resources OR lessons.deck_id IS NOT excluded.deck_id OR lessons.domain IS NOT excluded.domain);`,
        )
        if (l.concepts != null && !Array.isArray(l.concepts)) err(where, 'concepts must be a list')
        for (const ref of l.concepts ?? []) {
          const concept = typeof ref === 'string' ? ref : ref?.id
          const role = typeof ref === 'object' && ref?.role ? String(ref.role) : 'practices'
          if (!conceptDocs.has(concept)) err(where, `unknown lesson concept: ${concept}`)
          else seedRelation('content_concepts', ['lesson', `${t.id}--${l.id}`, concept, role])
        }
        nLessons++
      })
    })
  }

  for (const f of yamlFiles(join(base, 'questions'))) {
    const file = join(base, 'questions', f)
    let doc
    try { doc = parse(readFileSync(file, 'utf8')) } catch (e) { err(file, e.message); continue }
    if (doc.concepts != null && !Array.isArray(doc.concepts)) err(file, 'concepts must be a list')
    // The file-level domain is only the default and the id anchor (so ids stay stable when a question is re-tagged);
    // a question may carry its own `domain:` that is the one validated and stored.
    const fileDomain = String(doc?.domain ?? basename(f).replace(/\.ya?ml$/, ''))
    ;(doc?.questions ?? []).forEach((x, i) => {
      const where = `${file} question #${i + 1}`
      if (!x?.stem) return err(where, 'missing stem')
      if (x.concepts != null && !Array.isArray(x.concepts)) err(where, 'concepts must be a list')
      const domain = String(x.domain ?? fileDomain)
      if (domainIds.size && !domainIds.has(domain)) return err(where, `domain "${domain}" is not in the track's exam.domains`)
      const opts = Array.isArray(x.options) ? x.options.map(String) : null
      switch (x.type) {
        case 'single':
          if (!opts || opts.length < 2) return err(where, 'single needs at least 2 options')
          if (!Number.isInteger(x.answer) || x.answer < 0 || x.answer >= opts.length) return err(where, 'answer must be a valid option index')
          break
        case 'multi':
          if (!opts || opts.length < 2) return err(where, 'multi needs at least 2 options')
          if (!Array.isArray(x.answer) || !x.answer.length || x.answer.some((a) => !Number.isInteger(a) || a < 0 || a >= opts.length))
            return err(where, 'answer must be a list of valid option indices')
          break
        case 'text':
          if (!Array.isArray(x.answer) || !x.answer.length) return err(where, 'text needs answer as a list of accepted answers')
          break
        case 'essay':
          if (typeof x.answer !== 'string') return err(where, 'essay needs answer as a rubric string')
          break
        default:
          return err(where, `invalid type: ${x.type}`)
      }
      let answer = x.type === 'multi' ? [...new Set(x.answer)].sort((a, b) => a - b) : x.type === 'text' ? x.answer.map(String) : x.answer
      const baseId = `s_${hash(t.id, fileDomain, String(x.stem).trim())}`
      const version = versionByBaseId.get(baseId)
      const id = version?.id ?? baseId
      // Writers tend to put the right answer in the same few slots, so options are permuted with a seed taken from the
      // question id (stable across reloads). Questions whose options point at each other ("cả A và B") keep their order.
      if (opts && (x.type === 'single' || x.type === 'multi') && !POSITIONAL.test(opts.join(' | '))) {
        const order = opts.map((_, i) => i)
        let seed = parseInt(baseId.slice(2, 10), 16) || 1
        const rnd = () => ((seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0) / 4294967296)
        for (let i = order.length - 1; i > 0; i--) {
          const j = Math.floor(rnd() * (i + 1))
          ;[order[i], order[j]] = [order[j], order[i]]
        }
        const pos = (old) => order.indexOf(old)
        opts.splice(0, opts.length, ...order.map((i) => opts[i]))
        answer = x.type === 'multi' ? answer.map(pos).sort((a, b) => a - b) : pos(answer)
      }
      if (version) {
        const payload = [domain, x.type, String(x.stem).trim(), opts ? JSON.stringify(opts) : null,
          JSON.stringify(answer), x.explanation ?? '', Number(x.difficulty ?? 2)]
        const digest = createHash('sha256').update(JSON.stringify(payload)).digest('hex')
        if (seenVersions.has(baseId) || version.track_id !== t.id || digest !== version.payload_sha256) {
          throw Error('Question version payload mismatch: ' + baseId)
        }
        seenVersions.add(baseId)
      } else if (versionIds.has(id)) throw Error('Question version ID collision: ' + id)
      // Preserve the existing last-writer result for legacy repeated IDs, while
      // avoiding intermediate overwrites on every seed. Content/IDs stay unchanged.
      if (questionSqlIndex.has(id)) { sql[questionSqlIndex.get(id)] = ''; repeatedQuestionIds++ }
      questionSqlIndex.set(id, sql.length)
      questionTracks.set(id, t.id)
      sql.push(
        `INSERT INTO questions (id, track_id, domain, type, stem, options, answer, explanation, difficulty, source, created_at) VALUES (${q(id)}, ${q(t.id)}, ${q(domain)}, ${q(x.type)}, ${q(String(x.stem).trim())}, ${q(opts ? JSON.stringify(opts) : null)}, ${q(JSON.stringify(answer))}, ${q(x.explanation ?? '')}, ${Number(x.difficulty ?? 2)}, 'seed', ${now})
         ON CONFLICT(id) DO UPDATE SET domain = excluded.domain, type = excluded.type, options = excluded.options, answer = excluded.answer, explanation = excluded.explanation, difficulty = excluded.difficulty WHERE (questions.domain IS NOT excluded.domain OR questions.type IS NOT excluded.type OR questions.options IS NOT excluded.options OR questions.answer IS NOT excluded.answer OR questions.explanation IS NOT excluded.explanation OR questions.difficulty IS NOT excluded.difficulty);`,
      )
      const refs = [...new Map([...(Array.isArray(doc.concepts) ? doc.concepts : []), ...(Array.isArray(x.concepts) ? x.concepts : [])].map((ref) => [typeof ref === 'string' ? ref : ref?.id, ref])).values()]
      for (const ref of refs) {
        const concept = typeof ref === 'string' ? ref : ref?.id
        const role = typeof ref === 'object' && ref?.role ? String(ref.role) : 'assesses'
        if (!conceptDocs.has(concept)) err(file, `unknown question concept: ${concept}`)
        else seedRelation('content_concepts', ['question', id, concept, role])
      }
      nQuestions++
    })
  }
  trackRanges.set(currentTrack, [trackSqlStart, sql.length])
  currentTrack = null
}

for (const row of identities.overrides) if (!seenIdentityKeys.has(JSON.stringify([row.deck_id, row.front.trim()]))) err(identityFile, `Pinned card missing from source: ${row.front}`)
for (const row of identities.retirements) {
  if (!/^s_[a-f0-9]{16}$/.test(row.id) || !/^s_[a-f0-9]{16}$/.test(row.canonical_id) || row.id === row.canonical_id) throw Error('Invalid retired card mapping')
  sql.push(`UPDATE cards SET suspended=1 WHERE id=${q(row.id)} AND source='seed' AND suspended!=1 AND EXISTS(SELECT 1 FROM cards canonical WHERE canonical.id=${q(row.canonical_id)} AND canonical.source='seed');`)
}

sql[contentRelationsPruneAt] = pruneRelations('content_concepts')
sql[conceptRelationsPruneAt] = pruneRelations('concept_edges')

// Explicit question replacements only: retire after the full seed inserts an active replacement.
if (seenVersions.size !== versionByBaseId.size) throw Error('Missing question version source')
const retiredQuestionIds = new Set()
const retirementById = new Map()
for (const row of questionRetirements) {
  if (!/^s_[a-f0-9]{16}$/.test(row.id) || !/^s_[a-f0-9]{16}$/.test(row.replacement_id) ||
      typeof row.track_id !== 'string' || !row.track_id || retiredQuestionIds.has(row.id) || questionTracks.has(row.id) ||
      !questionTracks.has(row.replacement_id) ||
      questionTracks.get(row.replacement_id) !== row.track_id) {
    throw Error('Invalid or ambiguous retired question mapping: ' + row.id)
  }
  retiredQuestionIds.add(row.id)
  retirementById.set(row.id, row)
  sql.push(`UPDATE questions SET active=0 WHERE id=${q(row.id)} AND track_id=${q(row.track_id)} AND source='seed' AND active=1 AND EXISTS(SELECT 1 FROM questions replacement WHERE replacement.id=${q(row.replacement_id)} AND replacement.track_id=${q(row.track_id)} AND replacement.source='seed' AND replacement.active=1);`)
  // Retain SRS state/review history; only suspend the generated mistake card for
  // an actually retired seed question with an active same-track replacement.
  sql.push(`UPDATE cards SET suspended=1 WHERE id=${q('m_'+row.id)} AND source='mistake' AND suspended=0 AND EXISTS(SELECT 1 FROM decks d WHERE d.id=cards.deck_id AND d.id=${q('mistakes-'+row.track_id)} AND d.track_id=${q(row.track_id)} AND d.source='mistake') AND EXISTS(SELECT 1 FROM questions old WHERE old.id=${q(row.id)} AND old.track_id=${q(row.track_id)} AND old.source='seed' AND old.active=0) AND EXISTS(SELECT 1 FROM questions replacement WHERE replacement.id=${q(row.replacement_id)} AND replacement.track_id=${q(row.track_id)} AND replacement.source='seed' AND replacement.active=1);`)

}

// Only explicitly equivalent rendered items share evidence identity. This is not
// inferred from text, ID proximity, or retirement alone (a replacement may test a different skill).
const lineageMembers = new Set()
for (const row of masteryLineages) {
  const members = row.question_ids
  if (!Array.isArray(members) || members.length < 2 || !members.includes(row.logical_id) ||
      questionTracks.has(row.logical_id) || typeof row.track_id !== 'string') throw Error('Invalid question mastery lineage')
  const active = members.filter(id => questionTracks.get(id) === row.track_id)
  if (active.length !== 1) throw Error('Question mastery lineage needs one active item: ' + row.logical_id)
  for (const id of members) {
    const retirement = retirementById.get(id)
    if (!/^s_[a-f0-9]{16}$/.test(id) || lineageMembers.has(id) ||
        (id !== active[0] && (retirement?.track_id !== row.track_id || retirement.replacement_id !== active[0]))) {
      throw Error('Invalid question mastery lineage member: ' + id)
    }
    lineageMembers.add(id)
  }
}

for (const { where, target } of linkChecks) if (!articleIds.has(target)) err(where, `links to /library/${target}, which does not exist`)
console.log(`${nTracks} tracks, ${nDecks} decks, ${nCards} cards, ${nQuestions} questions, ${nLessons} lessons, ${nArticles} articles, ${nLearn} step lessons, ${nPlans} 30-day plans, ${nConcepts} concepts`)
if (repeatedQuestionIds) console.warn(`${repeatedQuestionIds} legacy repeated question IDs: only the final existing payload will be emitted; source review remains required.`)
if (errors.length) {
  console.error(`\n${errors.length} error(s):\n- ${errors.join('\n- ')}`)
  process.exit(1)
}
if (mode === 'check') process.exit(0)
if (lessonChatOnly && !lessonChatSql.length) throw Error('No supported exam step lessons in the seed')
if (scopedTrack && !trackRanges.has(scopedTrack)) throw Error('Track is missing: ' + scopedTrack)
const statements = scopedTrack
  ? [
      ...[...scopedConcepts].sort().map(id => conceptUpserts.get(id)),
      ...sql.slice(...trackRanges.get(scopedTrack)).filter(statement => statement.startsWith('INSERT INTO ')),
    ]
  : lessonChatOnly ? lessonChatSql : [...sql]
if (mode === 'remote' && !scopedTrack && !lessonChatOnly && trackRanges.has(ROADMAP)) {
  const [start, end] = trackRanges.get(ROADMAP)
  statements.splice(start, end - start)
  console.log('Skipped ' + ROADMAP + ': publish it with --roadmap-only.')
}
if (scopedTrack) console.log('Scope: ' + statements.length + ' additive ' + scopedTrack + ' upserts (including referenced concepts; no deletion or retirement).')
if (lessonChatOnly) console.log('Scope: ' + statements.length + ' Goethe, IELTS, DELF and HSK step lessons.')
if (mode === 'emit') { writeFileSync(process.argv[emitAt + 1], statements.join('\n') + '\n'); console.log('SQL generated only; no database was contacted.'); process.exit(0) }

const out = join(ROOT, '.seed.sql')
writeFileSync(out, statements.join('\n') + '\n')
const wrangler = join(ROOT, 'node_modules', 'wrangler', 'bin', 'wrangler.js')
execFileSync(process.execPath, [wrangler, 'd1', 'execute', 'learning_os', `--${mode}`, '--file', out, '--yes', ...(mode === 'local' ? ['--env', 'local'] : [])], { stdio: 'inherit', cwd: ROOT })
console.log(`Content loaded into D1 (${mode}).`)
