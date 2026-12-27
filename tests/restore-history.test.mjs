import { readFileSync, readdirSync } from 'node:fs'
import { DatabaseSync } from 'node:sqlite'
import { timingSafeEqual } from 'node:crypto'
import { build } from 'esbuild'
import { createRequire } from 'node:module'
import assert from 'node:assert/strict'
const root = new URL('../', import.meta.url)
const bundled = await build({ entryPoints: [new URL('worker/index.ts',root).pathname.replace(/^\/(?=[A-Za-z]:)/,'')], bundle: true, platform: 'node', format: 'cjs', write: false })
const module = { exports: {} }
new Function('module','exports','require',bundled.outputFiles[0].text)(module,module.exports,createRequire(import.meta.url))
const { app } = module.exports
// Node's Web Crypto does not have the Workers constant-time extension.
if (!crypto.subtle.timingSafeEqual) Object.defineProperty(crypto.subtle, 'timingSafeEqual', { value: timingSafeEqual })
function fixture() {
  const db = new DatabaseSync(':memory:', {enableForeignKeyConstraints:true})
  for (const f of readdirSync(new URL('migrations/',root)).filter(x=>x.endsWith('.sql')).sort()) db.exec(readFileSync(new URL('migrations/'+f,root),'utf8'))
  function statement(sql,args) {
    const bindings = () => {const found=[...new Set([...sql.matchAll(/\?([0-9]+)/g)].map(m=>m[1]))];return found.length?[Object.fromEntries(found.map(n=>['?'+n,args[Number(n)-1]]))]:args}
    return { read: /^SELECT\b/i.test(sql), async first(){return db.prepare(sql).get(...bindings())??null}, async all(){return {results:db.prepare(sql).all(...bindings())}}, async run(){return {meta:db.prepare(sql).run(...bindings())}} }
  }
  const DB = {prepare(sql){return {bind(...args){return statement(sql,args)},...statement(sql,[])}}, async batch(stmts){db.exec('BEGIN');try{const r=[];for(const s of stmts)r.push(await (s.read ? s.all() : s.run()));db.exec('COMMIT');return r}catch(e){db.exec('ROLLBACK');throw e}}}
  const request = async (path,body) => app.fetch(new Request('https://fixture.invalid/api/'+path,{method:body?'POST':'GET',headers:{authorization:'Bearer synthetic-test','content-type':'application/json'},body:body?JSON.stringify(body):undefined}),{DB, APP_TOKEN:'synthetic-test',KNOWLEDGE_CONTENT_POLICY:'off'})
  return {db,request}
}
function populate(db) {
  db.exec("INSERT INTO tracks(id,kind,name,created_at) VALUES('fixture','language','Synthetic',1); INSERT INTO decks(id,track_id,name,created_at) VALUES('d','fixture','Synthetic deck',1); INSERT INTO cards(id,deck_id,front,back,created_at) VALUES('c','d','Front','Back',1); INSERT INTO card_state(card_id,due,state,reps,lapses,fsrs,updated_at) VALUES('c',100,2,1,0,'{}',1); INSERT INTO review_log(card_id,rating,prev_state,next_due,revlog,reviewed_at) VALUES('c',3,0,100,'{}',1); INSERT INTO learn_lessons(id,track_id,slug,chapter,title,steps,data,created_at) VALUES('fixture/a','fixture','a','x','A',8,'{}',1); INSERT INTO learn_progress(lesson_id,step,done,checked,quiz_score,updated_at) VALUES('fixture/a',7,1,'[0]',80,1); INSERT INTO practice_attempts(lesson_id,response,reflection,created_at,self_scores,rubric_version) VALUES('fixture/a','synthetic answer','synthetic reflection',1,'{}','v1');")
  db.exec("UPDATE cards SET suspended=1 WHERE id='c'; INSERT INTO cards(id,deck_id,front,back,created_at) VALUES('c-b','d','Revised front','New back',2); INSERT INTO learn_lessons(id,track_id,slug,chapter,title,steps,data,created_at) VALUES('fixture/a-v2','fixture','a-v2','x','A revision',5,'{}',2);")
}
const counts=db=>db.prepare('SELECT total_changes() AS n').get().n
function history(db) {
  return Object.fromEntries(['cards','card_state','review_log','learn_lessons','learn_progress','practice_attempts'].map(t=>[t,db.prepare('SELECT * FROM '+t+' ORDER BY 1').all()]))
}
const source=fixture()
populate(source.db)
const response=await source.request('export')
assert.equal(response.status,200)
const backup=await response.json()
const fresh=fixture()
const result=await fresh.request('import',backup)
assert.equal(result.status,200)
const populated=fixture()
populate(populated.db)
populated.db.exec("INSERT INTO practice_attempts(lesson_id,response,created_at) VALUES('fixture/a','later attempt',2)")
const before=history(populated.db), changed=counts(populated.db)
const old={...backup,version:1,tables:{...backup.tables}}
delete old.tables.practice_attempts
const restored=await populated.request('import',old)
if(process.argv.includes('--baseline')){
  assert.equal(backup.tables.practice_attempts,undefined)
  assert.equal(history(fresh.db).practice_attempts.length,0)
  assert.equal(restored.status,200)
  assert.equal(history(populated.db).practice_attempts.length,0)
  console.log('REPRO exact export omits attempts; exact populated restore cascades later attempt')
}else{
  assert.equal(backup.version,2)
  assert.deepEqual(history(fresh.db), history(source.db))
  assert.equal(restored.status,409)
  assert.equal(counts(populated.db),changed)
  assert.deepEqual(history(populated.db),before)
  assert.equal((await populated.request('import',backup)).status,409)
  assert.equal(counts(populated.db),changed)
  assert.deepEqual(history(populated.db),before)
  const malformed=fixture()
  const malformedBefore=counts(malformed.db)
  assert.equal((await malformed.request('import',{...old,version:2})).status,400)
  assert.equal(counts(malformed.db),malformedBefore)
  const invalid = [
    ['missing version', b=>delete b.version, 400],
    ['missing table', b=>delete b.tables.learn_progress, 400],
    ['non-array', b=>b.tables.cards={}, 400],
    ['null row', b=>b.tables.cards=[null], 400],
    ['array row', b=>b.tables.cards=[[]], 400],
    ['unknown table', b=>b.tables.unknown=[], 400],
    ['unknown column', b=>b.tables.cards[0].unknown_column_fixture='x', 400],
    ['missing nullable column', b=>delete b.tables.cards[0].example, 400],
    ['missing primary key', b=>delete b.tables.cards[0].id, 400],
    ['null primary key', b=>b.tables.cards[0].id=null, 400],
    ['false numeric type', b=>b.tables.card_state[0].reps='1', 400],
    ['nested value', b=>b.tables.cards[0].back={}, 400],
    ['duplicate primary key', b=>b.tables.cards.push(b.tables.cards[0]), 400],
    ['too many rows', b=>b.tables.notes=Array(50001).fill({}), 413],
    ['too many bytes', b=>b.tables.cards[0].back='x'.repeat(16*1024*1024), 413],
  ]
  for(const [label,mutate,status] of invalid){
    const target=fixture(), payload=structuredClone(backup)
    mutate(payload)
    const before=counts(target.db)
    assert.equal((await target.request('import',payload)).status,status,label)
    assert.equal(counts(target.db),before,label+' no writes')
    target.db.close()
  }
  console.log('PASS 15 adversarial preflight cases refused before first write')
  const oldFresh=fixture()
  const oldResult=await oldFresh.request('import',old)
  assert.equal(oldResult.status,200)
  assert.equal((await oldResult.json()).warnings.length,1)
  assert.equal(history(oldFresh.db).practice_attempts.length,0)
  for(const x of [source,fresh,populated,oldFresh]) assert.deepEqual(x.db.prepare('PRAGMA foreign_key_check').all(),[])
  console.log('PASS exact v2 fresh roundtrip; legacy populated refusal before writes; legacy fresh warning; FK0')
}
