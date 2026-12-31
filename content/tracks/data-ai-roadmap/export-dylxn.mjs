// Private, offline export. Never discover inputs by walking a worktree.
import { execFileSync } from 'node:child_process'
import { createHash } from 'node:crypto'
import {
  lstatSync, mkdirSync, mkdtempSync, readFileSync, realpathSync, renameSync, rmSync, writeFileSync,
} from 'node:fs'
import { basename, dirname, isAbsolute, join, relative, resolve, sep } from 'node:path'
import { parseArgs } from 'node:util'

const root = realpathSync.native(resolve(import.meta.dirname, '../../..'))
const allowlist = 'content/tracks/data-ai-roadmap/dylxn-allowlist.sha256'
const firstRevision = '6a23b2eda86b9157949b02a01b1d601d9a2ee2ab'
const firstDigest = '09ca493491cbd52ae0c5e24c0aa3bd6f31fe90b5a3b3fb26e4759870aa837b73'
const licenseDigest = 'cad0983918c2f2262655cd2e27ceaa99f93ddef6a082b07e726a7d2466a3b168'
const sha256 = bytes => createHash('sha256').update(bytes).digest('hex')
const digestPattern = /^[a-f0-9]{64}$/
const utf8 = new TextDecoder('utf-8', { fatal: true, ignoreBOM: true })

class Refusal extends Error {}

function check(condition, message) {
  if (!condition) throw new Refusal(message)
}

// No ambient Git overrides, replace refs, smudge filters, remote transports or lazy fetch.
function git(args, input) {
  return execFileSync('git', ['--no-replace-objects', '--git-dir=.git', ...args], {
    cwd: root, input, stdio: ['pipe', 'pipe', 'pipe'], maxBuffer: 4 * 1024 * 1024,
    env: {
      PATH: process.env.PATH, SystemRoot: process.env.SystemRoot,
      GIT_CONFIG_NOSYSTEM: '1', GIT_CONFIG_GLOBAL: '/dev/null',
      GIT_ALLOW_PROTOCOL: '', GIT_NO_LAZY_FETCH: '1', GIT_TERMINAL_PROMPT: '0',
    },
  })
}

// Check the exact tree entries before reading object bytes. A symlink also has type blob.
function blobs(revision, paths) {
  const tree = git(['ls-tree', '-z', '--full-tree', revision, '--', ...paths])
  const entries = utf8.decode(tree).split('\0').filter(Boolean)
  const objects = new Map()
  for (const entry of entries) {
    const match = /^100644 blob ([0-9a-f]{40})\t(.+)$/.exec(entry)
    check(match && paths.includes(match[2]) && !objects.has(match[2]), 'Unexpected tree entry or mode')
    objects.set(match[2], match[1])
  }
  check(objects.size === paths.length, 'Missing tracked file')

  const batch = git(['cat-file', '--batch'], [...objects.values()].join('\n') + '\n')
  const result = new Map()
  let offset = 0
  for (const [path, oid] of objects) {
    const end = batch.indexOf(10, offset)
    const [id, type, size] = batch.toString('ascii', offset, end).split(' ')
    check(end > offset && id === oid && type === 'blob' && /^\d+$/.test(size), 'Invalid Git blob')
    offset = end + 1 + Number(size)
    check(batch[offset] === 10, 'Incomplete Git blob')
    result.set(path, batch.subarray(end + 1, offset))
    offset++
  }
  check(offset === batch.length, 'Unexpected Git data')
  return result
}

function readList(revision, digest) {
  check(typeof revision === 'string' && /^[a-f0-9]{40}$/.test(revision) &&
    typeof digest === 'string' && digestPattern.test(digest), 'Full revision and SHA-256 required')
  check(git(['cat-file', '-t', revision]).toString() === 'commit\n', 'Expected a commit')
  const bytes = blobs(revision, [allowlist]).get(allowlist)
  check(sha256(bytes) === digest, 'Allowlist digest mismatch')
  const lines = utf8.decode(bytes).split('\n')
  check(lines.pop() === '' && lines.length >= 1 && lines.length <= 22, 'Invalid allowlist size or ending')
  const entries = new Map()
  for (const line of lines) {
    const match = /^([a-f0-9]{64})  (content\/tracks\/data-ai-roadmap\/library\/([a-z0-9]+(?:-[a-z0-9]+)*)\.md)$/.exec(line)
    check(match, 'Invalid allowlist entry')
    const [, hash, path, slug] = match
    check(!entries.has(path), 'Duplicate allowlist path')
    entries.set(path, { hash, slug })
  }
  return entries
}

function article(bytes, hash) {
  check(sha256(bytes) === hash, 'Article hash mismatch')
  const text = utf8.decode(bytes)
  check(!/[\x00-\x09\x0b-\x1f\x7f\u200b-\u200f\u202a-\u202e\ufeff]/.test(text), 'Invalid article characters')
  const parts = /^---\ntitle: ([^\n]+)\nsummary: ([^\n]+)\n([\s\S]+?)\n---\n([\s\S]+)$/.exec(text)
  check(parts, 'Missing lesson metadata')
  const [, title, summary, fields, body] = parts
  check(/^[A-Za-z0-9][A-Za-z0-9 ,.-]*$/.test(title) && !title.includes('---') &&
    /^[A-Za-z0-9][A-Za-z0-9 ,.-]*$/.test(summary), 'Invalid title or summary')
  return { title, fields, body }
}

// These checks supplement, never replace, human review of the full blob before pinning a digest.
function checkBody(text) {
  check(!/https?:|www\.|:\/\/|mailto:|file:|\]\s*\(|^\s*\[.*?\]:|<[/!a-z]|\/library\//im.test(text),
    'Link or markup in lesson')
  const privateIndicators = [
    /[\w.+-]+@[\w.-]+\.\w+|(?:\d[ .()-]*){9}|\b(?:\d{1,3}\.){3}\d{1,3}\b/,
    /[a-z]:[\\/]|\/(?:home|Users)\/|\\\\/i,
    /(?:password|secret|token|api[_-]?key|authorization|source_repo|synced)["']?\s*[:=]/i,
    /BEGIN .*PRIVATE KEY|Bearer\s+\S+|\b(?:sk-|gh[pousr]_|github_pat_|AKIA)[\w-]{8,}/i,
  ]
  check(!privateIndicators.some(pattern => pattern.test(text)), 'Potential private data in lesson')
}

function markdown(entry, current, original) {
  const { title, fields, body } = current
  // Match the reviewed header below title/summary byte for byte, including reference destinations.
  // This rejects extra YAML keys (e.g. source_repo), duplicate fields, aliases and overrides.
  const marker = '\nlanguage: en\nexport_license: MIT\nsource_use: reference-only\nsource_urls:'
  const metadata = fields.split(marker)
  check(fields === original.fields && metadata.length === 2, 'Unapproved lesson metadata')
  const references = metadata[1] === ' []' ? [] : metadata[1].split('\n').slice(1).map(line => {
    check(/^  - https:\/\/github\.com\/[\w-]+\/[\w.-]+(?:\/blob\/main\/translations\/vi\/README\.md)?$/.test(line),
      'Invalid reference')
    return line.slice(4)
  })

  // Drop the reference/navigation footer. Preserve labels of inline lesson cross-references.
  const text = body.split('\n## Links\n')[0].trim().normalize('NFC')
    .replace(/\[([^\[\]\n]+)\]\(\/library\/data-ai-roadmap\/[a-z0-9-]+\)/g, '$1')
  check(text.startsWith('# ' + title + '\n') && /\n## Ghi nhớ\n\s*\S/.test(text), 'Incomplete lesson')
  checkBody(text)

  const id = 'data-ai-roadmap/' + entry.slug
  const file = 'documents/' + entry.slug + '.md'
  const metadataOut = { id, title, language: 'en', export_license: 'MIT', source_use: 'reference-only' }
  const header = Object.entries(metadataOut).map(([key, value]) => key + ': ' + JSON.stringify(value))
  const content = ['---', ...header, '---', '', text, ''].join('\n')
  const record = { ...metadataOut, file, file_sha256: sha256(content), content_hash: sha256(text), references }
  return { content, record }
}

function snapshot(revision, digest, approved) {
  const list = revision === firstRevision && digest === firstDigest ? approved : readList(revision, digest)
  const paths = [...list.keys()].sort()
  check(paths.every(path => approved.has(path)), 'Path outside reviewed set')
  const input = blobs(revision, ['LICENSE', ...paths])
  const license = input.get('LICENSE')
  check(sha256(license) === licenseDigest, 'Unapproved MIT license')
  const changed = paths.filter(path => list.get(path).hash !== approved.get(path).hash)
  const originals = changed.length ? blobs(firstRevision, changed) : new Map()

  const files = new Map([['LICENSE', license]])
  const documents = paths.map(path => {
    const entry = list.get(path)
    const current = article(input.get(path), entry.hash)
    const original = originals.has(path) ? article(originals.get(path), approved.get(path).hash) : current
    const { record, content } = markdown(entry, current, original)
    files.set(record.file, content)
    return {
      ...record, revision,
      provenance: {
        path, blob_sha256: entry.hash, visibility: 'internal',
        source_url: 'https://github.com/duan-n2d/learning-os/blob/' + revision + '/' + path,
      },
    }
  })
  const manifest = {
    schema: 'learning-os/data-ai-roadmap/v1', revision, allowlist_sha256: digest,
    license: 'MIT', license_sha256: licenseDigest, documents,
  }
  const bytes = canonical(manifest)
  const hash = sha256(bytes)
  files.set('manifest.json', bytes)
  files.set('manifest.sha256', hash + '  manifest.json\n')
  return { files, documents, hash }
}

// Compact UTF-8 JSON, sorted keys at every level, one final LF. No clock or machine paths.
function canonical(value) {
  return JSON.stringify(value, (_, item) =>
    item && typeof item === 'object' && !Array.isArray(item)
      ? Object.fromEntries(Object.keys(item).sort().map(key => [key, item[key]]))
      : item) + '\n'
}

function plan(previous, next) {
  const before = new Map(previous?.documents.map(doc => [doc.id, doc.content_hash]))
  const add = []
  const update = []
  for (const { id, content_hash } of next.documents) {
    if (!before.has(id)) add.push(id)
    else if (before.get(id) !== content_hash) update.push(id)
    before.delete(id)
  }
  return {
    previous_sha256: previous?.hash ?? null, manifest_sha256: next.hash,
    add, update, delete: [...before.keys()],
  }
}

function contains(parent, child) {
  const path = relative(parent, child)
  return !isAbsolute(path) && path !== '..' && !path.startsWith('..' + sep)
}

function localPath(value) {
  check(value && !/^[\\/]{2}|[\0\r\n]/.test(value), 'Expected a local path')
  const path = resolve(value)
  const parent = dirname(path)
  const actual = realpathSync.native(parent)
  check(/^[a-z0-9._-]+$/i.test(basename(path)) && !basename(path).endsWith('.') &&
    !contains(root, path) && !contains(root, actual) && relative(actual, parent) === '',
    'Use an existing local parent outside the repository')
  return path
}

// Verify the operator's previous pin, then reconstruct rather than trusting any previous IDs or paths.
function readPrevious(path, digest, approved) {
  check(basename(path) === 'manifest.json' && digestPattern.test(digest), 'Previous manifest and digest required')
  const stat = lstatSync(path)
  check(stat.isFile() && stat.size <= 256 * 1024, 'Invalid previous manifest file')
  const bytes = readFileSync(path)
  check(sha256(bytes) === digest, 'Previous digest mismatch')
  const { revision, allowlist_sha256 } = JSON.parse(utf8.decode(bytes))
  const previous = snapshot(revision, allowlist_sha256, approved)
  check(previous.hash === digest, 'Previous manifest does not match tracked sources')
  return previous
}

function requireNew(output) {
  check(!lstatSync(output, { throwIfNoEntry: false }), 'Output already exists')
}

function publish(output, files) {
  const stage = mkdtempSync(join(dirname(output), '.dylxn-'))
  try {
    mkdirSync(join(stage, 'documents'), { mode: 0o700 })
    for (const [name, bytes] of files) {
      writeFileSync(join(stage, name), bytes, { flag: 'wx', mode: 0o600 })
    }
    requireNew(output)
    renameSync(stage, output)
  } catch (error) {
    // Only our own unpublished scratch directory. Never apply any deletion intent.
    rmSync(stage, { recursive: true, force: true })
    throw error
  }
}

function main() {
  const { values } = parseArgs({
    options: Object.fromEntries(['revision', 'allowlist-sha256', 'output', 'previous', 'previous-sha256']
      .map(key => [key, { type: 'string', multiple: true }])),
  })
  check(Object.values(values).every(args => args.length === 1 && args[0]), 'Repeated or empty option')
  const revision = values.revision?.[0]
  const digest = values['allowlist-sha256']?.[0]
  const prior = values.previous?.[0]
  const priorDigest = values['previous-sha256']?.[0]
  check(revision && digest && values.output && Boolean(prior) === Boolean(priorDigest),
    'Require --revision --allowlist-sha256 --output and optionally --previous with --previous-sha256')
  check(prior || (revision === firstRevision && digest === firstDigest), 'Initial release requires approved pins')
  const output = localPath(values.output[0])
  requireNew(output)
  const approved = readList(firstRevision, firstDigest)
  check(approved.size === 22, 'Incomplete initial release')
  let previous
  if (prior) {
    const path = localPath(prior)
    check(!contains(dirname(path), output), 'Output inside previous export')
    previous = readPrevious(path, priorDigest, approved)
  }
  const next = snapshot(revision, digest, approved)
  const intents = plan(previous, next)
  if (!intents.add.length && !intents.update.length && !intents.delete.length) {
    console.log('No changes. Retain manifest ' + previous.hash)
    return
  }
  next.files.set('intents.json', canonical(intents))
  publish(output, next.files)
  console.log(next.documents.length + ' documents. Manifest SHA-256 ' + next.hash)
  console.log('Intents: add ' + intents.add.length + ', update ' + intents.update.length +
    ', delete ' + intents.delete.length)
}

try {
  main()
} catch (error) {
  // Never echo source text, arbitrary arguments, Git diagnostics or private filesystem locations.
  console.error(error instanceof Refusal ? error.message : 'Export refused. Check arguments, local Git objects and paths.')
  process.exitCode = 1
}
