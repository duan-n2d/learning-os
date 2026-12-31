// Local, document-level JSONL. Never discover files by walking the repository.
import { createHash } from 'node:crypto'
import { copyFileSync, mkdirSync, readFileSync, realpathSync, writeFileSync } from 'node:fs'
import { join, resolve } from 'node:path'
import { parse } from 'yaml'

const dir = realpathSync(import.meta.dirname)
const root = resolve(dir, '../../..')
const allowlist = readFileSync(join(dir, 'dylxn-allowlist.sha256'), 'utf8')
const seen = new Set()
const records = allowlist.trimEnd().split(/\r?\n/).map((line) => {
  const entry = /^([a-f0-9]{64})  (content\/tracks\/data-ai-roadmap\/library\/([a-z0-9-]+)\.md)$/.exec(line)
  if (!entry) throw Error('Invalid Dylxn allowlist entry')
  const [, sha256, path, slug] = entry
  const file = join(root, path)
  if (seen.has(path) || realpathSync(file) !== file) throw Error('Duplicate or redirected path: ' + path)
  seen.add(path)
  const bytes = readFileSync(file)
  if (createHash('sha256').update(bytes).digest('hex') !== sha256) throw Error('Review changed article: ' + path)

  const parts = /^---\n([\s\S]+?)\n---\n([\s\S]+)$/.exec(bytes.toString('utf8'))
  if (!parts) throw Error('Missing metadata: ' + path)
  const { title, language, export_license, source_use, source_urls } = parse(parts[1])
  if (language !== 'en' || export_license !== 'MIT' || source_use !== 'reference-only' ||
      !Array.isArray(source_urls) || !source_urls.every(url => /^https:\/\/github\.com\//.test(url))) {
    throw Error('Unapproved metadata: ' + path)
  }
  // Keep reference URLs out of indexable text. No dereferencing or network calls.
  const text = parts[2].split('\n## Links\n')[0].trim()
  if (!title || !text || /https?:\/\//i.test(text)) throw Error('Review article body: ' + path)
  return JSON.stringify({ id: 'data-ai-roadmap/' + slug, path, sha256, title, language,
    export_license, source_use, source_urls, text })
})

const output = join(root, 'dylxn-data-ai-roadmap.local')
mkdirSync(output) // Refuse to overwrite an existing export.
copyFileSync(join(root, 'LICENSE'), join(output, 'LICENSE'))
writeFileSync(join(output, 'articles.jsonl'), records.join('\n') + '\n')
console.log(records.length + ' local articles in ' + output)
