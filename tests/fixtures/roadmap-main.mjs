import { execFileSync } from 'node:child_process'
import { mkdtempSync, readFileSync, readdirSync, rmSync } from 'node:fs'
import { join } from 'node:path'
import { DatabaseSync } from 'node:sqlite'

const main = '92890f9d011b9b167ae2488fa610cd47e0e2b569'
const root = join(import.meta.dirname, '../..')
const env = {
  PATH: process.env.PATH, SystemRoot: process.env.SystemRoot,
  GIT_CONFIG_NOSYSTEM: '1', GIT_CONFIG_GLOBAL: '/dev/null', GIT_ALLOW_PROTOCOL: '',
  GIT_NO_LAZY_FETCH: '1', GIT_NO_REPLACE_OBJECTS: '1',
}

export function gitObject(...args) {
  return execFileSync('git', args, { cwd: root, env, encoding: 'utf8' }).trim()
}

// Render the actual predecessor off to the side. Its global SQL can only
// execute against :memory:. Transfer the finished rows to disposable D1.
export async function loadMain(db) {
  const cwd = mkdtempSync(join(import.meta.dirname, '.main-'))
  const reference = new DatabaseSync(':memory:')
  try {
    const input = execFileSync('git', ['archive', '--format=tar', main, '--',
      'content', 'scripts/seed.mjs', 'shared/lesson-chat.ts', 'migrations'],
    { cwd: root, env, maxBuffer: 96 * 1024 * 1024 })
    execFileSync('tar', ['-xf', '-'], { cwd, env, input })
    execFileSync(process.execPath, ['scripts/seed.mjs', '--emit-sql', 'main.sql'], { cwd, env })
    const migrations = readdirSync(join(cwd, 'migrations')).sort()
    for (const file of migrations) {
      const sql = readFileSync(join(cwd, 'migrations', file), 'utf8')
      reference.exec(sql)
      await db.prepare(sql).run()
    }
    reference.exec(readFileSync(join(cwd, 'main.sql'), 'utf8'))
    // FK order. The migrated D1 triggers rebuild the step documents and FTS.
    for (const table of ['tracks', 'decks', 'cards', 'questions', 'chapters', 'lessons',
      'articles', 'learn_lessons', 'track_plans', 'concepts', 'concept_edges', 'content_concepts']) {
      const rows = reference.prepare('SELECT * FROM ' + table).all()
      const columns = Object.keys(rows[0])
      const fields = columns.map(name => `value ->> '$.${name}'`)
      const insert = db.prepare(`INSERT INTO ${table} (${columns}) SELECT ${fields} FROM json_each(?)`)
      for (let start = 0; start < rows.length; start += 50) {
        await insert.bind(JSON.stringify(rows.slice(start, start + 50))).run()
      }
    }
    return migrations
  } finally {
    reference.close()
    rmSync(cwd, { recursive: true, force: true })
  }
}
