import assert from 'node:assert/strict'
import { execFileSync, spawnSync } from 'node:child_process'
import { createHash } from 'node:crypto'
import {
  copyFileSync, existsSync, mkdirSync, mkdtempSync, readFileSync, readdirSync, rmSync, symlinkSync, writeFileSync,
} from 'node:fs'
import { join, resolve } from 'node:path'
import { test } from 'node:test'

const root = resolve(import.meta.dirname, '..')
const track = 'content/tracks/data-ai-roadmap'
const listPath = track + '/dylxn-allowlist.sha256'
const script = track + '/export-dylxn.mjs'
const revision = '6a23b2eda86b9157949b02a01b1d601d9a2ee2ab'
const digest = '09ca493491cbd52ae0c5e24c0aa3bd6f31fe90b5a3b3fb26e4759870aa837b73'
const sha = value => createHash('sha256').update(value).digest('hex')
const read = file => readFileSync(file, 'utf8')
const json = file => JSON.parse(read(file))
const env = {
  PATH: process.env.PATH, SystemRoot: process.env.SystemRoot,
  GIT_CONFIG_NOSYSTEM: '1', GIT_CONFIG_GLOBAL: '/dev/null', GIT_ALLOW_PROTOCOL: '',
  GIT_NO_LAZY_FETCH: '1', GIT_NO_REPLACE_OBJECTS: '1',
  GIT_AUTHOR_NAME: 'Fixture', GIT_AUTHOR_EMAIL: 'fixture@example.invalid',
  GIT_COMMITTER_NAME: 'Fixture', GIT_COMMITTER_EMAIL: 'fixture@example.invalid',
}
function git(cwd, args, input) {
  return execFileSync('git', args, { cwd, input, env, encoding: 'utf8' })
}

// A disposable Git repo borrows only read access to local objects. Its sibling exports,
// synthetic objects, dirty files and index never touch the real index or course.
const tmp = mkdtempSync(join(import.meta.dirname, '.dylxn-test-'))
process.once('exit', () => rmSync(tmp, { recursive: true, force: true }))
const repo = join(tmp, 'repo')
git(tmp, ['init', '--quiet', '--template=', repo])
writeFileSync(join(repo, '.git/objects/info/alternates'),
  git(root, ['rev-parse', '--path-format=absolute', '--git-path', 'objects']))
mkdirSync(join(repo, track, 'library'), { recursive: true })
copyFileSync(join(root, script), join(repo, script))
const pinned = path => git(repo, ['cat-file', 'blob', revision + ':' + path])
const list = pinned(listPath)
const rows = list.trim().split('\n').map(line => line.split('  '))
const [firstHash, firstPath] = rows[0]
const raw = pinned(firstPath)
const canary = 'PRIVATE_FIXTURE_MUST_NOT_LEAK'
for (const path of ['LICENSE', listPath, firstPath, track + '/library/synced.md']) {
  writeFileSync(join(repo, path), canary)
}

function invoke(args, failure) {
  const result = spawnSync(process.execPath, [script, ...args], { cwd: repo, env, encoding: 'utf8' })
  assert.ifError(result.error)
  assert.ok(!result.stdout.includes(canary) && !result.stderr.includes(canary))
  if (failure) {
    assert.equal(result.status, 1, result.stdout)
    assert.match(result.stderr, failure)
  } else {
    assert.equal(result.status, 0, result.stderr)
    assert.equal(result.stderr, '')
  }
  return result.stdout
}

const pins = (rev = revision, hash = digest) => ['--revision', rev, '--allowlist-sha256', hash]
const initial = join(tmp, 'initial')
const manifestPath = dir => join(dir, 'manifest.json')
const previous = dir => ['--previous', manifestPath(dir), '--previous-sha256', sha(read(manifestPath(dir)))]
const run = (out, args = pins(), failure) => invoke([...args, '--output', out], failure)
const output = run(initial)
const manifest = json(manifestPath(initial))
const manifestHash = sha(read(manifestPath(initial)))

test('the exact approved lessons produce byte-identical private exports, independent of worktree files', () => {
  assert.equal(sha(list), digest)
  assert.equal(manifest.documents.length, 22)
  assert.deepEqual(manifest.documents.map(doc => doc.provenance.path), rows.map(row => row[1]).sort())
  assert.equal(manifest.revision, revision)
  assert.equal(manifest.allowlist_sha256, digest)
  assert.equal(manifest.license, 'MIT')
  assert.equal(manifest.license_sha256, sha(pinned('LICENSE')))
  assert.equal(read(join(initial, 'LICENSE')), pinned('LICENSE'))
  assert.equal(read(join(initial, 'manifest.sha256')), manifestHash + '  manifest.json\n')
  assert.equal(manifestHash, 'f41f13c44c521b94d7fab71c3bfe389a5da260ce4cca1339861ba7eda5c346b2')
  assert.match(output, new RegExp(manifestHash))
  const repeat = join(tmp, 'repeat')
  assert.equal(run(repeat), output)
  const files = ['LICENSE', 'manifest.json', 'manifest.sha256', 'intents.json', 'documents',
    ...manifest.documents.map(doc => doc.file)]
  for (const dir of [initial, repeat]) {
    assert.deepEqual(readdirSync(dir, { recursive: true }).map(p => p.replaceAll('\\', '/')).sort(), files.sort())
  }
  for (const file of files.filter(f => f !== 'documents')) {
    const bytes = readFileSync(join(initial, file))
    assert.deepEqual(bytes, readFileSync(join(repeat, file)))
    assert.ok(!bytes.includes(canary) && !bytes.includes(tmp))
  }
  assert.deepEqual(json(join(initial, 'intents.json')), {
    previous_sha256: null, manifest_sha256: manifestHash,
    add: manifest.documents.map(doc => doc.id), update: [], delete: [],
  })
  console.log('Pinned manifest SHA-256 ' + manifestHash)
})

test('all 22 raw blobs, normalized bodies, Dylxn front matter and internal citations agree', () => {
  const hashes = new Map(rows.map(([hash, path]) => [path, hash]))
  for (const doc of manifest.documents) {
    const { path, blob_sha256, source_url, visibility } = doc.provenance
    const article = pinned(path)
    const slug = path.split('/').at(-1).slice(0, -3)
    assert.equal(doc.id, 'data-ai-roadmap/' + slug)
    assert.equal(doc.file, 'documents/' + slug + '.md')
    assert.equal(blob_sha256, hashes.get(path))
    assert.equal(sha(article), blob_sha256)
    assert.equal(doc.revision, revision)
    assert.equal(source_url, 'https://github.com/duan-n2d/learning-os/blob/' + revision + '/' + path)
    assert.equal(visibility, 'internal')
    const [, header, lesson] = article.split('---\n')
    assert.deepEqual(doc.references, [...header.matchAll(/^  - (https:\S+)$/gm)].map(m => m[1]))
    assert.ok(!doc.references.includes(source_url))
    const file = read(join(initial, doc.file))
    assert.equal(sha(file), doc.file_sha256)
    assert.doesNotMatch(file, /https?:|github\.com|## Links|\/library\/|\]\(|source_repo|synced|PRIVATE_FIXTURE/i)
    assert.ok(!file.includes(revision))
    const [, yaml, body] = /^---\n(.+?)\n---\n\n(.+)\n$/s.exec(file)
    const title = header.split('\n')[0].slice('title: '.length)
    assert.deepEqual(yaml.split('\n'), [
      'id: "' + doc.id + '"', 'title: "' + title + '"', 'language: "en"',
      'export_license: "MIT"', 'source_use: "reference-only"',
    ])
    assert.equal(doc.title, title)
    assert.equal(doc.export_license, 'MIT')
    assert.equal(doc.source_use, 'reference-only')
    assert.equal(doc.language, 'en')
    assert.match(body, /^## Ghi nhớ\n\n\S/m)
    const expected = lesson.split('## Links\n')[0].trim()
      .replace('[CDC replay](/library/data-ai-roadmap/kafka-cdc-replay)', 'CDC replay')
      .replace('[metric lab](/library/data-ai-roadmap/semantic-repeat-rate)', 'metric lab')
    assert.equal(body, expected.normalize('NFC'))
    assert.equal(doc.content_hash, sha(body))
  }
})

// Small lexical smoke over the actual exported bodies. No Python execution, index, model or embeddings.
function retrieve(question) {
  const words = text => new Set(text.toLowerCase().match(/\p{L}{3,}/gu))
  const query = words(question)
  const hits = manifest.documents.map(doc => {
    const body = read(join(initial, doc.file)).split('\n---\n\n')[1].trim()
    assert.equal(sha(body), doc.content_hash)
    const score = words(body).intersection(query).size
    return { doc, body, score }
  }).sort((a, b) => b.score - a.score)
  return hits[0].score > hits[1].score ? hits[0] : null
}

// This fixture can support one metric and no identity field. Only parse literal numeric order rows.
function admitNoon(hit, question) {
  if (!hit || !/noon|buổi trưa/i.test(question) || !/how many cents|bao nhiêu xu/i.test(question)) return null
  if (!hit.body.includes('order ID, source version, purchase hour, availability hour and cents') ||
      !hit.body.includes('available strictly before') ||
      !hit.body.includes('[t - 6, t)')) return null
  const rows = /rows = \[([^\]]+)\]/.exec(hit.body)?.[1]
  if (!rows) return null
  const latest = new Map()
  for (const [, order, version, event, available, cents] of rows.matchAll(/\("([A-Z])", (\d+), (\d+), (\d+), (\d+)\)/g)) {
    if (+available < 12 && +version > (latest.get(order)?.version ?? 0)) {
      latest.set(order, { order, version: +version, event: +event, cents: +cents })
    }
  }
  const included = [...latest.values()].filter(row => row.event >= 6 && row.event < 12)
  if (!included.length) return null
  return {
    orders: included.map(row => [row.order, row.version]),
    cents: included.reduce((sum, row) => sum + row.cents, 0),
    citation: hit.doc.provenance.source_url,
  }
}

test('offline EN and VI retrieval admits only A v1 at noon, never a customer identity', () => {
  for (const question of [
    'At noon, which order versions were available at the decision instant and how many cents?',
    'Lúc dự đoán vào buổi trưa, phiên bản đơn nào đã đến trước thời điểm đó và tổng bao nhiêu xu?',
  ]) {
    const hit = retrieve(question)
    assert.equal(hit?.doc.id, 'data-ai-roadmap/asof-features')
    assert.match(hit.body, /"C", 1, 11, 12, 50/)
    assert.match(hit.body, /"A", 2, 8, 14, 350/)
    assert.match(hit.body, /"B", 1, 10, 13, 200/)
    assert.deepEqual(admitNoon(hit, question), {
      orders: [['A', 1]], cents: 300,
      citation: 'https://github.com/duan-n2d/learning-os/blob/' + revision + '/' + track + '/library/asof-features.md',
    })
  }
  for (const question of [
    'Who is the customer behind order A at the noon decision instant, before the correction?',
    'Khách hàng của đơn A là ai tại thời điểm dự đoán vào buổi trưa trước khi có phiên bản mới?',
  ]) {
    const hit = retrieve(question)
    assert.equal(hit?.doc.id, 'data-ai-roadmap/asof-features')
    assert.equal(admitNoon(hit, question), null)
  }
})

// Write isolated trees directly. No checkout, hooks, external remotes or real Git identities.
const storeBlob = value => git(repo, ['hash-object', '-w', '--stdin'], value).trim()
const license = pinned('LICENSE')
const secondPath = rows[1][1]
const second = pinned(secondPath)
function fixture({
  text = raw, mode = '100644', includeSecond = false, licenseText = license, listMode = '100644',
  allow = sha(text) + '  ' + firstPath + '\n' + (includeSecond ? rows[1].join('  ') + '\n' : ''),
} = {}) {
  const entries = [
    [listMode, storeBlob(allow), listPath], ['100644', storeBlob(licenseText), 'LICENSE'],
    [mode, storeBlob(text), firstPath], ['100644', storeBlob(second), secondPath],
  ]
  const input = entries.map(([m, oid, path]) => m + ' ' + oid + '\t' + path + '\0').join('')
  git(repo, ['update-index', '-z', '--index-info'], input)
  const tree = git(repo, ['write-tree']).trim()
  const rev = git(repo, ['commit-tree', tree, '-p', revision, '-m', 'Synthetic offline export test']).trim()
  return pins(rev, sha(allow))
}

function refused(args, error) {
  const out = join(tmp, 'refused')
  run(out, args, error)
  assert.equal(existsSync(out), false)
  assert.ok(!readdirSync(tmp).some(name => name.startsWith('.dylxn-')))
}

test('explicit initial pins, local new directory and pinned previous manifest are mandatory', () => {
  invoke([], /Require/)
  refused(pins('HEAD'), /Initial/)
  refused(pins(revision.slice(0, 12)), /Initial/)
  refused(pins(revision, 'f'.repeat(64)), /Initial/)
  refused(fixture(), /Initial/)
  refused([...pins(), '--revision', revision], /Repeated/)
  refused([...pins(), '--previous', manifestPath(initial)], /Require/)
  refused([...pins(), ...previous(initial).slice(0, -1), digest], /Previous digest/)
  const forged = join(tmp, 'forged')
  mkdirSync(forged)
  writeFileSync(manifestPath(forged), read(manifestPath(initial)).replace('data-ai-roadmap/asof-features', canary))
  refused([...pins(), ...previous(forged)], /Previous manifest does not match/)
  run(initial, pins(), /already exists/)
  const empty = join(tmp, 'empty')
  mkdirSync(empty)
  run(empty, pins(), /already exists/)
  run(join(repo, 'inside'), pins(), /outside the repository/)
  const redirect = join(tmp, 'redirect')
  symlinkSync(repo, redirect, 'junction')
  run(join(redirect, 'inside'), pins(), /outside the repository/)
  run(join(initial, 'nested'), [...pins(), ...previous(initial)], /inside previous/)
  assert.equal(existsSync(join(repo, 'inside')), false)
  assert.equal(sha(read(manifestPath(initial))), manifestHash)
})

test('no-op writes nothing, subset removal is intent only, re-add and edit retain stable identity', () => {
  const noop = join(tmp, 'noop')
  assert.match(run(noop, [...pins(), ...previous(initial)]), /No changes/)
  assert.equal(existsSync(noop), false)
  const subset = join(tmp, 'subset')
  const subsetPins = fixture()
  run(subset, [...subsetPins, ...previous(initial)])
  const old = json(manifestPath(subset))
  assert.equal(old.revision, subsetPins[1])
  assert.equal(old.allowlist_sha256, subsetPins[3])
  const [only] = old.documents
  assert.equal(old.documents.length, 1)
  assert.equal(only.provenance.blob_sha256, firstHash)
  const removed = manifest.documents.filter(doc => doc.id !== only.id).map(doc => doc.id)
  assert.deepEqual(json(join(subset, 'intents.json')), {
    previous_sha256: manifestHash, manifest_sha256: sha(read(manifestPath(subset))),
    add: [], update: [], delete: removed,
  })
  for (const doc of manifest.documents) assert.equal(sha(read(join(initial, doc.file))), doc.file_sha256)
  const metadataOnly = fixture({ text: raw.replace('summary: ', 'summary: Reviewed. ').normalize('NFD') })
  assert.match(run(noop, [...metadataOnly, ...previous(subset)]), /No changes/)
  assert.equal(existsSync(noop), false)
  const edited = join(tmp, 'edited')
  const text = raw.replace('A kiosk loses', 'A shop kiosk loses')
  const editedPins = fixture({ text, includeSecond: true })
  run(edited, [...editedPins, ...previous(subset)])
  const current = json(manifestPath(edited))
  const updated = current.documents.find(doc => doc.id === only.id)
  assert.equal(updated.file, only.file)
  assert.notEqual(updated.content_hash, only.content_hash)
  assert.equal(updated.provenance.blob_sha256, sha(text))
  assert.equal(updated.provenance.source_url, 'https://github.com/duan-n2d/learning-os/blob/' + editedPins[1] + '/' + firstPath)
  assert.equal(sha(read(join(subset, only.file))), only.file_sha256)
  assert.deepEqual(json(join(edited, 'intents.json')), {
    previous_sha256: sha(read(manifestPath(subset))), manifest_sha256: sha(read(manifestPath(edited))),
    add: ['data-ai-roadmap/sql-order-grain'], update: [only.id], delete: [],
  })
})

test('a late write failure leaves no partial export or staging directory', () => {
  const hook = join(tmp, 'fail-write.mjs')
  writeFileSync(hook, `
    import fs from 'node:fs'
    import { syncBuiltinESMExports } from 'node:module'
    const write = fs.writeFileSync
    fs.writeFileSync = (file, ...args) => {
      if (file.endsWith('manifest.json')) {
        console.log('before manifest')
        throw Error('PRIVATE_FIXTURE_MUST_NOT_LEAK')
      }
      return write(file, ...args)
    }
    syncBuiltinESMExports()
  `)
  const out = join(tmp, 'interrupted')
  const result = spawnSync(process.execPath, ['--import', '../fail-write.mjs', script, ...pins(), '--output', out],
    { cwd: repo, env, encoding: 'utf8' })
  assert.equal(result.status, 1)
  assert.match(result.stdout, /before manifest/)
  assert.doesNotMatch(result.stderr, new RegExp(canary))
  assert.equal(existsSync(out), false)
  assert.ok(!readdirSync(tmp).some(name => name.startsWith('.dylxn-')))
})

test('revision, allowlist, blob hash, missing paths and Git modes fail closed', () => {
  const reject = (args, error) => refused([...args, ...previous(initial)], error)
  reject(pins('HEAD'), /Full revision/)
  reject(pins('0'.repeat(40)), /Export refused/)
  reject(pins(storeBlob(raw)), /Expected a commit/)
  reject(pins(revision, 'abc'), /Full revision/)
  reject(pins(revision, '0'.repeat(64)), /Allowlist digest/)
  const line = firstHash + '  ' + firstPath + '\n'
  for (const allow of ['', line.trim(), line + '\n', line + line, line.replace('  ', ' '),
    line.replace(firstPath, '../' + firstPath), line.replace('library/', 'library/../library/'),
    line.replace('library/', 'library\\'), line.replace(firstPath, 'private/notes.md')]) {
    reject(fixture({ allow }), /Invalid allowlist|Duplicate allowlist/)
  }
  reject(fixture({ allow: line.replace('python-order-contract', 'synced') }), /outside reviewed set/)
  reject(fixture({ allow: list }), /Missing tracked file/)
  reject(fixture({ allow: line, text: raw + canary }), /Article hash/)
  reject(fixture({ mode: '120000', text: '../private' }), /tree entry or mode/)
  reject(fixture({ mode: '100755' }), /tree entry or mode/)
  reject(fixture({ listMode: '120000' }), /tree entry or mode/)
  reject(fixture({ licenseText: 'Unknown license' }), /Unapproved MIT license/)
})

test('even rehashed lessons cannot introduce unreviewed metadata, links or detectable private data', () => {
  const reject = (text, error) => {
    assert.notEqual(text, raw)
    refused([...fixture({ text }), ...previous(initial)], error)
  }
  for (const replacement of ['language: vi', 'language: en\nlanguage: en', 'source_repo: synced\nlanguage: en',
    'synced: true\nlanguage: en', 'private: ' + canary + '\nlanguage: en', '']) {
    reject(raw.replace('language: en', replacement), /metadata/)
  }
  reject(raw.replace('export_license: MIT', 'export_license: NOASSERTION'), /metadata/)
  reject(raw.replace('source_use: reference-only', 'source_use: copied'), /metadata/)
  reject(raw.replace('github.com/Asabeneh', 'github.com/private'), /metadata/)
  reject(raw.replace('title:', 'unknown:'), /metadata/)
  reject(raw.replace('title: ', 'title: ---'), /Invalid title/)
  reject(raw.replace('## Ghi nhớ', '## Missing'), /Incomplete lesson/)
  for (const value of ['https://example.invalid', '[label](../private)', '<img src=x>',
    canary + '@example.invalid', 'token=' + canary, 'C:\\Users\\' + canary, '+1 555 010 1234']) {
    reject(raw.replace('A kiosk', value + '\nA kiosk'), /Link or markup|private data/)
  }
})
