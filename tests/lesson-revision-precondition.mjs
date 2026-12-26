import { DatabaseSync } from 'node:sqlite'
import { readFileSync, readdirSync } from 'node:fs'
import { build } from 'esbuild'
import assert from 'node:assert/strict'

const { outputFiles } = await build({ entryPoints: ['worker/learn.ts'], bundle: true, platform: 'node', format: 'esm', write: false })
const { learnApi } = await import('data:text/javascript;base64,' + Buffer.from(outputFiles[0].contents).toString('base64'))
learnApi.onError((e,c) => c.json({ error: e.message }, e.status ?? 500))
const db = new DatabaseSync(':memory:', { enableForeignKeyConstraints: true })
for (const f of readdirSync('migrations').filter(x => x.endsWith('.sql')).sort()) db.exec(readFileSync('migrations/' + f, 'utf8'))
db.exec("INSERT INTO tracks(id,kind,name,created_at) VALUES ('fixture','tech','Fixture',1)")
const content = (n, label) => JSON.stringify({ learn: [label], steps: Array.from({length:n}, (_,i)=>({ title: label+i, body:label })), check:[{q:label, options:['yes','no'], answer:label==='A'?0:1}] })
const A = content(8,'A'), B = content(5,'B')
function insert(slug, data, steps) {
  db.prepare("INSERT INTO learn_lessons(id,track_id,slug,chapter,title,steps,data,created_at) VALUES (?,'fixture',?,'chapter','Fixture',?,?,1)").run('fixture/'+slug,slug,steps,data)
}
insert('lesson',A,8)
const id='fixture/lesson'
const path='/learn/'+id
let race=false
const DB={prepare(sql) { return {bind(...args){return statement(sql,args)},...statement(sql,[])} }}
function statement(sql,args) {
  function query(){return db.prepare(sql)}
  function bindings(){const found=[...new Set([...sql.matchAll(/\?([0-9]+)/g)].map(m=>m[1]))];return found.length?[Object.fromEntries(found.map(n=>['?'+n,args[Number(n)-1]]))]:args}
  return {
    async first(){return query().get(...bindings())??null},
    async all(){return {results:query().all(...bindings())}},
    async run(){if(race && sql.startsWith('INSERT INTO learn_progress')){race=false; db.prepare('UPDATE learn_lessons SET data=?,steps=5 WHERE id=?').run(B,id)};return {meta:query().run(...bindings())}}
  }
}
const request=(p, body)=>learnApi.request(p,body===undefined?{}:{method:'PUT',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)},{DB})
async function get(p=path){const r=await request(p);assert.equal(r.status,200);return r.json()}
const put=(body,p=path)=>request(p+'/progress',body)
const progress=(id)=>db.prepare('SELECT * FROM learn_progress WHERE lesson_id=?').get(id)
const a=await get()
assert.match(a.revision,/^[0-9a-f]{64}$/)
assert.equal((await put({revision:a.revision,step:7,checked:[0],quiz_score:80})).status,200)
const before=progress(id)
assert.equal((await put({revision:a.revision,step:7,checked:[0],quiz_score:80})).status,200)
assert.deepEqual(progress(id),before)
assert.equal((await put({step:7})).status,200,'legacy same-content write')
assert.deepEqual(progress(id),before)
race=true
assert.equal((await put({revision:a.revision,step:4,done:true,quiz_score:100})).status,409,'guard SQL races activation')
assert.deepEqual(progress(id),before)
const b=await get()
assert.notEqual(b.revision,a.revision)
assert.equal((await put({revision:a.revision,step:4,checked:[],quiz_score:100})).status,409)
assert.deepEqual(progress(id),before)
assert.equal((await put({revision:a.revision,done:true})).status,409)
assert.deepEqual(progress(id),before)
// Same-slug B must remain unpublished: fresh B still sees A's history.
assert.equal(b.step,7)
assert.equal(b.quiz_score,80)
db.prepare('UPDATE learn_lessons SET data=?,steps=8 WHERE id=?').run(A,id)
insert('lesson-v2',B,5)
const v2=await get('/learn/fixture/lesson-v2')
assert.equal(v2.step,0); assert.equal(v2.quiz_score,null)
assert.equal((await put({revision:v2.revision,step:4,quiz_score:100},'/learn/fixture/lesson-v2')).status,200)
assert.deepEqual(progress(id),before)
assert.equal((await get()).revision,a.revision)
assert.equal(db.prepare('PRAGMA foreign_key_check').all().length,0)
console.log('PASS current revision, legacy unchanged, replay, stale quiz/check/finish, atomic race, independent revision and old bookmark; unresolved same-slug history and rollback seed')
