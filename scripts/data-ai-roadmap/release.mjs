import { createHash, verify } from 'node:crypto'
import { lstatSync, readFileSync, readdirSync } from 'node:fs'
import { join } from 'node:path'
import { isDeepStrictEqual } from 'node:util'
import { parse } from 'yaml'

const track = 'data-ai-roadmap'
const base = 'content/tracks/' + track
const pin = '51d7f47963fcba7cf04457dc52827febfe01ff18e72b02e5e9261f6427d61efe'
// Disposable fixture signer. No operator credentials or private key in this project.
export const localPublicKey = `-----BEGIN PUBLIC KEY-----
MCowBQYDK2VwAyEACD9+Sq4Ho1VzoQbYyApdxjjuOauIMperASupeS52SZ4=
-----END PUBLIC KEY-----`
export const sha = bytes => createHash('sha256').update(bytes).digest('hex')
const hash = object => sha(JSON.stringify(object))

// Only open named regular files from the pinned inventory. Refuse surprises in
// the track directory, including a new curriculum type the compiler ignores.
export function readInventory() {
  const root = join(import.meta.dirname, '../..')
  const manifest = readFileSync(join(import.meta.dirname, 'local-release.json'))
  if (sha(manifest) !== pin) throw Error('Unapproved manifest')
  const paths = Object.keys(JSON.parse(manifest).sources)
  const files = new Map()
  for (const path of paths) {
    let file = root
    for (const part of path.split('/')) {
      file = join(file, part)
      if (lstatSync(file).isSymbolicLink()) throw Error('Redirected source: ' + path)
    }
    if (!lstatSync(file).isFile()) throw Error('Missing regular source: ' + path)
    files.set(path, readFileSync(file))
  }
  for (const dir of [base, base + '/library']) {
    for (const name of readdirSync(join(root, dir))) {
      const path = dir + '/' + name
      if (path !== base + '/library' && !files.has(path)) throw Error('Unexpected source: ' + path)
    }
  }
  return { manifest, files }
}

export function readCandidate() {
  const signature = readFileSync(join(import.meta.dirname, 'local-release.sig'), 'utf8').trim()
  return { ...readInventory(), signature }
}

// Deliberately closed projection of this one release. All SQL identifiers
// come from the literal row shapes below, never YAML keys or the manifest.
function compile(files, timestamp) {
  const text = path => files.get(path).toString('utf8')
  const t = parse(text(base + '/track.yaml'))
  const { chapters } = parse(text(base + '/path.yaml'))
  const rows = {
    tracks: [{
      id: t.id, kind: t.kind, name: t.name, description: t.description,
      lang: null, exam: null, source: 'seed', created_at: timestamp,
    }],
    chapters: [], lessons: [], articles: [], content_concepts: [],
  }
  function link(type, id, refs, role) {
    for (const concept_id of refs) {
      rows.content_concepts.push({ content_type: type, content_id: id, concept_id, role, source: 'seed' })
    }
  }
  for (const [i, chapter] of chapters.entries()) {
    const chapter_id = track + '--' + chapter.id
    rows.chapters.push({ id: chapter_id, track_id: track, position: i + 1, title: chapter.title })
    for (const [j, lesson] of chapter.lessons.entries()) {
      const id = track + '--' + lesson.id
      rows.lessons.push({
        id, chapter_id, track_id: track, position: j + 1, title: lesson.title, minutes: lesson.minutes,
        guide: lesson.guide, resources: JSON.stringify(lesson.resources), deck_id: null, domain: null,
      })
      link('lesson', id, lesson.concepts, 'practices')
    }
  }
  for (const path of files.keys()) {
    if (!path.startsWith(base + '/library/')) continue
    const slug = path.slice((base + '/library/').length, -3)
    const id = track + '/' + slug
    const [, header, body] = text(path).match(/^---\n([\s\S]*?)\n---\n([\s\S]*)$/)
    const meta = parse(header)
    rows.articles.push({
      id, track_id: track, slug, title: meta.title, summary: meta.summary, category: meta.category,
      level: meta.level, minutes: meta.minutes, position: meta.order, tags: JSON.stringify(meta.tags),
      body: body.trim(), source: 'seed', import_id: null, created_at: timestamp, updated_at: timestamp,
    })
    link('article', id, meta.concepts, 'related')
  }
  const ids = new Set(rows.content_concepts.map(row => row.concept_id))
  const concepts = [...ids].sort().map(id => {
    const doc = parse(text('content/concepts/' + id + '.yaml'))
    return {
      id: doc.id, title: doc.title, kind: doc.kind ?? 'concept', summary: doc.summary ?? '',
      aliases: JSON.stringify(doc.aliases ?? []), source: 'seed',
    }
  })
  return { rows, concepts }
}

function checkRows(table, rows, expected) {
  const actual = Object.fromEntries(rows.map(row => [
    row.id ?? [row.content_type, row.content_id, row.concept_id].join(':'), hash(row),
  ]))
  if (rows.length !== Object.keys(expected).length || !isDeepStrictEqual(actual, expected)) {
    throw Error('Release row mismatch: ' + table)
  }
}

export function admit(approval, { manifest, signature, files }) {
  if (approval?.reviewedSha256 !== pin || sha(manifest) !== pin) throw Error('Unapproved manifest')
  checkSignature(manifest, signature, localPublicKey)
  return compileInventory(approval.revision, { manifest, files })
}

export function checkSignature(manifest, signature, publicKey) {
  const signed = Buffer.from(signature ?? '', 'base64')
  if (signed.length !== 64 || signed.toString('base64') !== signature ||
      !verify(null, manifest, publicKey, signed)) {
    throw Error('Missing or invalid signature')
  }
}

export function compileInventory(revision, { manifest, files }) {
  if (sha(manifest) !== pin) throw Error('Unapproved inventory')
  const release = JSON.parse(manifest)
  if (revision !== release.revision || release.scope !== 'local-only/data-ai-roadmap' ||
      release.version !== 1 || release.action !== 'install') throw Error('Stale or invalid release')
  const sources = Object.fromEntries([...files].map(([path, bytes]) => [path, sha(bytes)]))
  if (hash(sources) !== release.source_sha256 || !isDeepStrictEqual(sources, release.sources)) {
    throw Error('Source digest mismatch')
  }
  const { rows, concepts } = compile(files, release.timestamp)
  if (!isDeepStrictEqual(Object.keys(rows), Object.keys(release.rows))) throw Error('Release table mismatch')
  for (const [table, records] of Object.entries(rows)) checkRows(table, records, release.rows[table])
  checkRows('concepts', concepts, release.reuse)
  const receipt = {
    track_id: track, version: release.version, revision: release.revision,
    manifest_sha256: pin, source_sha256: release.source_sha256,
  }
  return { rows, concepts, receipt }
}
