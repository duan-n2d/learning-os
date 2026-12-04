// Compare this bounded presentation release with its deployed baseline.
import assert from 'node:assert/strict'
import { execFileSync } from 'node:child_process'
import { readFileSync, readdirSync } from 'node:fs'
import { createHash } from 'node:crypto'
import { parse } from 'yaml'

const base = 'b74da4cb221338fd830d86814359d547fdf8b556'
const files = execFileSync('git', ['ls-tree', '-r', '--name-only', base, 'content'], { encoding: 'utf8' }).trim().split('\n')
const objects = execFileSync('git', ['cat-file', '--batch'], { input: files.map(p => `${base}:${p}\n`).join(''), maxBuffer: 32e6 })
const originals = new Map()
let offset = 0
for (const p of files) {
  const end = objects.indexOf(10, offset)
  const size = Number(objects.subarray(offset, end).toString().split(' ')[2])
  assert(Number.isInteger(size))
  originals.set(p, objects.subarray(end + 1, end + 1 + size).toString('utf8').replaceAll('\r\n', '\n'))
  offset = end + size + 2
}
const before = p => originals.get(p)
const after = p => readFileSync(p, 'utf8').replaceAll('\r\n', '\n')
const hash = s => createHash('sha256').update(s).digest('hex')
const id = (...parts) => 's_' + createHash('sha1').update(parts.join('\0')).digest('hex').slice(0, 16)
const seed = files.filter(p => /\/tracks\/[^/]+\/(?:decks|questions|learn|library)\//.test(p) || /\/(?:track|path|month)\.yaml$/.test(p) || p.startsWith('content/concepts/'))
const changed = seed.filter(p => before(p) !== after(p))
assert.equal(changed.length, 15)
const identities = { cards: [], questions: [], learn: [], path: [], library: [] }
function collect(read) {
  const out = structuredClone(identities)
  for (const p of seed) {
    const track = p.split('/')[2]
    if (p.includes('/library/')) { out.library.push(`${track}--${p.split('/').at(-1).replace(/\.md$/, '')}`); continue }
    if (!p.endsWith('.yaml')) continue
    const doc = parse(read(p))
    if (p.includes('/decks/')) for (const c of doc.cards ?? []) out.cards.push(id(doc.id, String(c.front).trim()))
    if (p.includes('/questions/')) for (const q of doc.questions ?? []) out.questions.push(id(track, String(doc.domain ?? p.split('/').at(-1).replace(/\.ya?ml$/, '')), String(q.stem).trim()))
    if (p.includes('/learn/')) out.learn.push(`${track}--${doc.id}`)
    if (p.endsWith('/path.yaml')) for (const c of doc.chapters ?? []) for (const l of c.lessons ?? []) out.path.push(`${track}--${l.id}`)
  }
  for (const values of Object.values(out)) values.sort()
  return out
}
const original = collect(before), current = collect(after)
assert.deepEqual(current, original)

const changes = []
for (const p of changed) {
  const a = before(p), b = after(p)
  if (p.includes('/learn/')) {
    const old = parse(a), now = parse(b)
    assert.equal(now.id, old.id)
    if (p.endsWith('/auto-loader-ingestion.yaml')) {
      assert.equal(old.steps[2].body.split('\n').slice(1).join('\n'), now.steps[2].body.split('\n').slice(1).join('\n'))
      old.steps[2].body = now.steps[2].body
    } else {
      for (let i = 0; i < old.diagram.edges.length; i++) {
        const edge = old.diagram.edges[i], next = now.diagram.edges[i]
        if (edge.label && !next.label) {
          assert(now.steps.some(s => s.note?.includes(edge.label) && s.flow?.includes(edge.id)), `${p}: label retained at relevant step`)
          delete edge.label
        }
      }
      for (let i = 0; i < old.steps.length; i++) {
        if (old.steps[i].note !== now.steps[i].note) {
          assert(!old.steps[i].note || now.steps[i].note.startsWith(old.steps[i].note))
          old.steps[i].note = now.steps[i].note
        }
      }
      if (p.endsWith('/kafka-event-flow.yaml')) {
        const node = old.diagram.nodes.find(n => n.id === 'consumer')
        assert.equal(node.x, 80); node.x = 76
      }
    }
    assert.deepEqual(now, old, `${p}: only approved presentation fields`)
  } else {
    // Both library edits only reflow inline code into fenced blocks.
    const normalize = s => s.replace(/```(?:python|text)?/g, '').replaceAll('`', '').replace(/\s/g, '')
    if (p.endsWith('/pyspark-essentials.md')) {
      const call = 'notebookutils.notebook.run("Clean_Silver",600,{"load_date":"2026-11-29"})'
      assert(normalize(a).includes(call) && normalize(b).includes(call))
      assert.equal(normalize(a).replace(call, '').replace('chạynotebookkhác;runMultiplechạysongsong.', ''), normalize(b).replace(call, '').replace('notebookutils.notebook.runchạynotebookkhác;runMultiplechạysongsong:', ''))
    } else {
      assert(p.endsWith('/xmla-external-tools.md'))
      assert(a.includes('powerbi://api.powerbi.com/v1.0/<tenant>/<workspace>'))
      assert(b.includes('powerbi://api.powerbi.com/v1.0/<tenant>/<workspace>'))
      assert.equal(normalize(a).replace('Chuỗikếtnốiworkspace:powerbi://api.powerbi.com/v1.0/<tenant>/<workspace>(tênworkspacemãhóaURI);lấy', ''), normalize(b).replace('Chuỗikếtnốiworkspace(tênworkspacemãhóaURI):powerbi://api.powerbi.com/v1.0/<tenant>/<workspace>Lấy', ''))
    }
  }
  changes.push({ path: p, before_sha256_lf: hash(a), after_sha256_lf: hash(b) })
}
console.log(JSON.stringify({ passed: true, baseline: base, source_files_compared: seed.length, changed_source_files: changes, identities_compared: Object.fromEntries(Object.entries(current).map(([k, v]) => [k, v.length])), id_changes: 0, removed_source_files: 0 }, null, 2))
