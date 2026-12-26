import { createHash } from 'node:crypto'
import { execFileSync } from 'node:child_process'
import { readFileSync, writeFileSync, mkdirSync, readdirSync, cpSync, mkdtempSync, rmSync, realpathSync } from 'node:fs'
import { join, dirname, basename } from 'node:path'
import { tmpdir } from 'node:os'
import { pathToFileURL } from 'node:url'
import { DatabaseSync } from 'node:sqlite'
import assert from 'node:assert/strict'
import { build } from 'esbuild'
// Diagnostic, not a regression gate: RED output intentionally proves known defects.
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
  const base=await bundle('old')
  assert.equal((await base.buildQueue(env,opts)).cards[0].id,old)
  await base.reviewCard(env,old,3,100)
  const history=snapshot()
  card(front,'First answer','new example')
  const exampleSql=emit('example')
  db.exec(exampleSql)
  assert.deepEqual(snapshot(),history)
  assert.equal(db.prepare('SELECT example FROM cards WHERE id=?').get(old).example,'new example')
  console.log('CONTROL example-only retains actual review and FSRS')
  card(front,'Materially different answer','new example')
  const badSql=emit('material')
  db.exec(badSql)
  assert.deepEqual(snapshot(),history)
  assert.equal(db.prepare('SELECT back FROM cards WHERE id=?').get(old).back,'Materially different answer')
  console.log('REPRO material answer changed under unchanged actual FSRS state')
  db.exec(exampleSql)
  const pinned=JSON.parse(original);pinned.overrides.push({track_id:'fixture-cards',deck_id:deck,front:'Edited synthetic prompt',id:old})
  card('Edited synthetic prompt','First answer','new example')
  writeFileSync(registryPath,JSON.stringify(pinned))
  db.exec(emit('pinned-front'))
  assert.equal(db.prepare('SELECT front FROM cards WHERE id=?').get(old).front,front)
  console.log('REPRO same pinned ID does not update rendered front')
  const revision=JSON.parse(original);revision.overrides.push({track_id:'fixture-cards',deck_id:deck,front:'Edited synthetic prompt',id:replacement});revision.retirements.push({track_id:'fixture-cards',id:old,canonical_id:replacement,front,reason:'Synthetic material revision'})
  writeFileSync(registryPath,JSON.stringify(revision))
  card('Edited synthetic prompt','Materially different answer','fresh example')
  const revised=await bundle('new')
  const newSql=emit('revision')
  db.prepare('UPDATE card_state SET due=0 WHERE card_id=?').run(old)
  const dueHistory=snapshot()
  assert.equal((await base.buildQueue(env,opts)).cards[0].id,old)
  assert.equal((await revised.buildQueue(env,opts)).cards.length,0)
  console.log('REPRO new runtime before seed hides old, no replacement')
  db.exec(newSql)
  assert.deepEqual(snapshot(),dueHistory)
  for(const runtime of [base,revised]){const q=await runtime.buildQueue(env,opts);assert.equal(q.cards.length,1);assert.equal(q.cards[0].id,replacement);assert.equal(q.cards[0].front,'Edited synthetic prompt');assert.equal(q.cards[0].back,'Materially different answer');assert.equal(q.cards[0].state,null)}
  const replayBefore=db.prepare('SELECT total_changes() n').get().n
  db.exec(newSql)
  assert.equal(db.prepare('SELECT total_changes() n').get().n,replayBefore)
  await assert.rejects(revised.reviewCard(env,old,3,100), {status:409})
  await revised.reviewCard(env,replacement,3,100)
  assert.deepEqual(snapshot(),dueHistory)
  console.log('CONTROL versioned seed preserves old state; queue/new review, front, zero-write replay')
  await base.reviewCard(env,old,3,100)
  assert.notDeepEqual(snapshot(),dueHistory)
  console.log('REPRO rolled-back worker can review archived old ID directly')
  assert.equal(db.prepare('PRAGMA foreign_key_check').all().length,0)
  writeFileSync(registryPath,original)
} finally {
  process.chdir(startDirectory)
  // Only remove the temporary directory created above, never the checkout.
  if (dirname(realpathSync(work)) !== tempParent || !basename(work).startsWith('learning-card-diagnostic-')) {
    throw Error('Unexpected temporary directory; refusing cleanup')
  }
  rmSync(work, { recursive: true })
}
