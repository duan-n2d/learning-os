import { createHash } from 'node:crypto'
import { execFileSync } from 'node:child_process'
import { readFileSync, writeFileSync, mkdirSync, readdirSync, cpSync, mkdtempSync, rmSync, realpathSync } from 'node:fs'
import { join, dirname, basename } from 'node:path'
import { tmpdir } from 'node:os'
import { pathToFileURL } from 'node:url'
import { DatabaseSync } from 'node:sqlite'
import assert from 'node:assert/strict'
import { build } from 'esbuild'
// Dormant activation prototype regression: only synthetic local data.
const root = join(import.meta.dirname, '..')
const tempParent = realpathSync(tmpdir())
const work = mkdtempSync(join(tempParent, 'learning-card-diagnostic-'))
const startDirectory = process.cwd()
try {
  for (const name of ['shared', 'worker', 'migrations']) cpSync(join(root, name), join(work, name), { recursive: true })
  mkdirSync(join(work, 'scripts'))
  cpSync(join(root, 'scripts/seed.mjs'), join(work, 'scripts/seed.mjs'))
  cpSync(join(root, 'package.json'), join(work, 'package.json'))
  mkdirSync(join(work, 'node_modules'), { recursive: true })
  cpSync(join(root, 'node_modules/yaml'), join(work, 'node_modules/yaml'), { recursive: true })
  mkdirSync(join(work, 'content/identities'), { recursive: true })
  writeFileSync(join(work, 'content/identities/cards.json'), JSON.stringify({ version: 1, overrides: [], retirements: [] }))
  process.chdir(work)
  const fixture='content/tracks/fixture-cards'
  mkdirSync(fixture+'/decks',{recursive:true})
  writeFileSync(fixture+'/track.yaml',JSON.stringify({id:'fixture-cards',kind:'language',name:'Synthetic card fixture',lang:'en-US'}))
  const deck='fixture-card-deck'
  const front='Synthetic prompt'
  const old='s_'+createHash('sha1').update(deck+'\0'+front).digest('hex').slice(0,16)
  const replacement='s_'+createHash('sha1').update(old+'\0new-version').digest('hex').slice(0,16)
  const registryPath='content/identities/cards.json'
  const original=readFileSync(registryPath,'utf8')
  const deckFile=fixture+'/decks/cards.yaml'
  function card(front,back,example){writeFileSync(deckFile,JSON.stringify({id:deck,cards:[{front,back,example}]}))}
  function emit(label){const output='fixture-'+label+'.sql';execFileSync(process.execPath,['scripts/seed.mjs','--emit-sql',output],{stdio:'inherit'});return readFileSync(output,'utf8')}
  async function bundle(label){const file='fixture-'+label+'.mjs';await build({absWorkingDir:work,entryPoints:[join(work,'worker/srs.ts')],bundle:true,platform:'node',format:'esm',outfile:join(work,file),nodePaths:[join(root,'node_modules')]});return import(pathToFileURL(join(work,file)).href)}
  const db=new DatabaseSync(':memory:',{enableForeignKeyConstraints:true})
  for(const f of readdirSync('migrations').filter(x=>x.endsWith('.sql')).sort())db.exec(readFileSync('migrations/'+f,'utf8'))
  const DB={prepare(sql){return {bind(...args){return statement(sql,args)},...statement(sql,[])}},async batch(stmts){db.exec('BEGIN');try{const result=[];for(const s of stmts)result.push(await s.run());db.exec('COMMIT');return result}catch(e){db.exec('ROLLBACK');throw e}}}
  function statement(sql,args){function prepare(){return db.prepare(sql)}function bind(){const found=[...new Set([...sql.matchAll(/\?([0-9]+)/g)].map(m=>m[1]))];return found.length?[Object.fromEntries(found.map(n=>['?'+n,args[Number(n)-1]]))]:args}return{async first(){return prepare().get(...bind())??null},async all(){return{results:prepare().all(...bind())}},async run(){return{meta:prepare().run(...bind())}}}}
  const env={DB}
  const opts={deck,limit:20}
  const snapshot=()=>({state:db.prepare('SELECT * FROM card_state WHERE card_id=?').get(old),logs:db.prepare('SELECT * FROM review_log WHERE card_id=? ORDER BY id').all(old)})
  card(front,'First answer','first example')
  const baseSql=emit('base')
  db.exec(baseSql)
  const guardSource=readFileSync('worker/card-identity.ts','utf8')
  const rollbackSource=guardSource.replace(/  const revision = await env\.DB\.prepare\('SELECT 1 FROM card_revision_activation WHERE predecessor_id=\?1'\)\.bind\(id\)\.first\(\)\r?\n  if \(revision\) throw new HttpError\(409, 'This historical card is archived; its review history is retained\.'\)\r?\n/,'')
  assert.notEqual(rollbackSource,guardSource)
  writeFileSync('worker/card-identity.ts',rollbackSource)
  const base=await bundle('old')
  writeFileSync('worker/card-identity.ts',guardSource)
  const revised=await bundle('new')
  assert.equal((await base.buildQueue(env,opts)).cards[0].id,old)
  await base.reviewCard(env,old,3,100)
  card(front,'First answer','new example')
  const exampleSql=emit('example')
  const history=snapshot()
  db.exec(exampleSql)
  assert.deepEqual(snapshot(),history)
  db.prepare('UPDATE card_state SET due=0 WHERE card_id=?').run(old)
  const dueHistory=snapshot()
  const oldCard=db.prepare('SELECT * FROM cards WHERE id=?').get(old)
  const payload=db.prepare('SELECT json_array(front,back,reading,han_viet,example,tags,position,extra) p FROM cards WHERE id=?').get(old).p
  const replacementPayload=JSON.stringify(['Edited synthetic prompt','Materially different answer',null,null,'fresh example','[]',0,null])
  const activate=db.prepare('INSERT INTO card_revision_activation VALUES(?,?,?,?,?,?,?)')
  const activation=[old,replacement,deck,'fixture-cards',payload,replacementPayload,123]
  const assertOldQueue=async()=>{for(const w of [base,revised])assert.deepEqual((await w.buildQueue(env,opts)).cards.map(c=>c.id),[old]);assert.deepEqual(snapshot(),dueHistory)}
  await assertOldQueue()
  // Before activation, owner changes are not frozen; activation still refuses stale ownership.
  assert.throws(()=>activate.run(old,replacement,deck,'wrong-track',payload,replacementPayload,123),/invalid card revision/)
  db.prepare("UPDATE decks SET source='user' WHERE id=?").run(deck)
  assert.throws(()=>activate.run(...activation),/invalid card revision/)
  db.prepare("UPDATE decks SET source='seed' WHERE id=?").run(deck)
  db.prepare("UPDATE tracks SET source='user' WHERE id=?").run('fixture-cards')
  assert.throws(()=>activate.run(...activation),/invalid card revision/)
  db.prepare("UPDATE tracks SET source='seed' WHERE id=?").run('fixture-cards')
  assert.throws(()=>activate.run(old,replacement,'wrong-deck','fixture-cards',payload,replacementPayload,123),/invalid card revision/)
  assert.throws(()=>activate.run(old,replacement,deck,'fixture-cards','[]',replacementPayload,123),/invalid card revision/)
  db.prepare('INSERT INTO cards(id,deck_id,front,back,source,suspended,created_at) VALUES(?,?,?,?,?,?,?)').run(replacement,deck,'collision','collision','user',1,123)
  assert.throws(()=>activate.run(...activation),/invalid card revision/)
  db.prepare('DELETE FROM cards WHERE id=?').run(replacement)
  db.exec("CREATE TRIGGER interrupted_activation BEFORE INSERT ON cards WHEN NEW.id='"+replacement+"' BEGIN SELECT RAISE(ABORT,'injected interruption'); END;")
  assert.throws(()=>activate.run(...activation),/injected interruption/)
  db.exec('DROP TRIGGER interrupted_activation')
  assert.equal(db.prepare('SELECT count(*) n FROM card_revision_activation').get().n,0)
  assert.deepEqual(db.prepare('SELECT * FROM cards WHERE id=?').get(old),oldCard)
  await assertOldQueue()
  console.log('PASS wrong deck, wrong predecessor payload, collision and interrupted activation preserve queue/history')
  activate.run(...activation)
  db.prepare("UPDATE decks SET name='Renamed deck',description='Changed display metadata' WHERE id=?").run(deck)
  db.prepare("UPDATE tracks SET name='Renamed track',description='Changed display metadata' WHERE id=?").run('fixture-cards')
  db.prepare("INSERT INTO tracks(id,kind,name,source,created_at) VALUES('other-track','language','Other','seed',0)").run()
  for(const [sql,args] of [
    ["UPDATE decks SET source='user' WHERE id=?",[deck]],
    ["UPDATE decks SET track_id='other-track' WHERE id=?",[deck]],
    ["UPDATE tracks SET source='user' WHERE id=?",['fixture-cards']],
    ['INSERT OR REPLACE INTO decks SELECT * FROM decks WHERE id=?',[deck]],
    ['INSERT OR REPLACE INTO tracks SELECT * FROM tracks WHERE id=?',['fixture-cards']]
  ])assert.throws(()=>db.prepare(sql).run(...args),/immutable card revision|FOREIGN KEY/)
  assert.equal(db.prepare('SELECT source,track_id,name FROM decks WHERE id=?').get(deck).source,'seed')
  assert.equal(db.prepare('SELECT track_id FROM decks WHERE id=?').get(deck).track_id,'fixture-cards')
  assert.equal(db.prepare('SELECT name FROM decks WHERE id=?').get(deck).name,'Renamed deck')
  assert.equal(db.prepare('SELECT name FROM tracks WHERE id=?').get('fixture-cards').name,'Renamed track')
  assert.equal(db.prepare('SELECT source FROM tracks WHERE id=?').get('fixture-cards').source,'seed')
  const afterActivate=db.prepare('SELECT total_changes() n').get().n
  activate.run(...activation)
  assert.equal(db.prepare('SELECT total_changes() n').get().n,afterActivate)
  assert.throws(()=>activate.run(old,replacement,deck,'fixture-cards',payload,replacementPayload,456),/invalid card revision/)
  assert.deepEqual(snapshot(),dueHistory)
  for(const runtime of [base,revised]){const q=await runtime.buildQueue(env,opts);assert.equal(q.cards.length,1);assert.equal(q.cards[0].id,replacement);assert.equal(q.cards[0].front,'Edited synthetic prompt');assert.equal(q.cards[0].back,'Materially different answer');assert.equal(q.cards[0].state,null)}
  console.log('PASS atomic activation, immutable parent ownership with editable display metadata, exact retry zero writes and independent replacement queue in both workers')
  await assert.rejects(revised.reviewCard(env,old,3,100), {status:409})
  await assert.rejects(base.reviewCard(env,old,3,100), /immutable card revision history/)
  await assert.rejects(base.resetCard(env,old), /immutable card revision history/)
  for(const [sql,args] of [
    ['DELETE FROM cards WHERE id=?',[old]],['UPDATE cards SET back=? WHERE id=?',['bad',old]],['UPDATE cards SET suspended=0 WHERE id=?',[old]],
    ['DELETE FROM cards WHERE id=?',[replacement]],['DELETE FROM decks WHERE id=?',[deck]],['DELETE FROM tracks WHERE id=?',['fixture-cards']],
    ['DELETE FROM review_log WHERE card_id=?',[old]],['UPDATE review_log SET card_id=? WHERE card_id=?',[replacement,old]],
    ['UPDATE card_state SET due=123 WHERE card_id=?',[old]],
    ['INSERT OR REPLACE INTO cards SELECT * FROM cards WHERE id=?',[old]],
    ['INSERT OR REPLACE INTO review_log SELECT id,?,rating,prev_state,next_due,duration_ms,revlog,reviewed_at FROM review_log WHERE card_id=?',[replacement,old]],
    ['DELETE FROM card_revision_activation WHERE predecessor_id=?',[old]]
  ])assert.throws(()=>db.prepare(sql).run(...args),/immutable card revision|FOREIGN KEY/)
  // The old generator fails closed before overwriting or unsuspending an archived card.
  assert.throws(()=>db.exec(baseSql),/immutable card revision payload/)
  assert.deepEqual(snapshot(),dueHistory)
  await revised.reviewCard(env,replacement,3,100)
  assert.deepEqual(snapshot(),dueHistory)
  assert.equal(db.prepare('SELECT count(*) n FROM review_log WHERE card_id=?').get(replacement).n,1)
  assert.equal(db.prepare('PRAGMA foreign_key_check').all().length,0)
  console.log('PASS archived history survives old worker review/reset, direct mutation, REPLACE, cascade and old seed; new review independent')

} finally {
  process.chdir(startDirectory)
  // Only remove the temporary directory created above, never the checkout.
  if (dirname(realpathSync(work)) !== tempParent || !basename(work).startsWith('learning-card-diagnostic-')) {
    throw Error('Unexpected temporary directory; refusing cleanup')
  }
  rmSync(work, { recursive: true })
}
