import { readFileSync, readdirSync } from 'node:fs'
import { build } from 'esbuild'
import { Miniflare, convertV4MiniflareOptions } from 'miniflare'
import { unstable_splitSqlQuery } from 'wrangler'
import assert from 'node:assert/strict'
const script=(await build({entryPoints:['worker/index.ts'],bundle:true,platform:'browser',format:'esm',write:false,external:['node:*','cloudflare:*']})).outputFiles[0].text
const fixtures=[]
async function fixture() {
  const mf=new Miniflare(convertV4MiniflareOptions({modules:true,script,compatibilityDate:'2026-11-01',compatibilityFlags:['nodejs_compat'],d1Databases:{DB:'synthetic-local'},bindings:{APP_TOKEN:'synthetic-test',KNOWLEDGE_CONTENT_POLICY:'off'}}))
  fixtures.push(mf)
  const db=await mf.getD1Database('DB')
  for(const f of readdirSync('migrations').filter(x=>x.endsWith('.sql')).sort()){
    const sql=unstable_splitSqlQuery(readFileSync('migrations/'+f,'utf8'))
    if(sql.length) await db.batch(sql.map(s=>db.prepare(s)))
  }
  const request=(path,b)=>mf.dispatchFetch('http://localhost/api/'+path,{method:b?'POST':'GET',headers:{authorization:'Bearer synthetic-test','content-type':'application/json'},body:b?JSON.stringify(b):undefined})
  return {db,request}
}
async function counts(db) {
  return Object.fromEntries(await Promise.all(['tracks','decks','cards','learn_lessons','learn_progress','practice_attempts','notes'].map(async t=>[t,(await db.prepare('SELECT count(*) AS n FROM '+t).first()).n])))
}
try {
  const source=await fixture()
  await source.db.batch([
    "INSERT INTO tracks(id,kind,name,created_at) VALUES('fixture','language','Synthetic',1)",
    "INSERT INTO decks(id,track_id,name,created_at) VALUES('d','fixture','Synthetic',1)",
    "INSERT INTO cards(id,deck_id,front,back,created_at) VALUES('c','d','Front','Back',1)",
    "INSERT INTO learn_lessons(id,track_id,slug,chapter,title,steps,data,created_at) VALUES('fixture/a','fixture','a','x','A',8,'{}',1)",
    "INSERT INTO learn_progress(lesson_id,step,done,checked,quiz_score,updated_at) VALUES('fixture/a',7,1,'[0]',80,1)",
    "INSERT INTO practice_attempts(lesson_id,response,reflection,created_at,self_scores,rubric_version) VALUES('fixture/a','synthetic answer','synthetic reflection',1,'{}','v1')"
  ].map(s=>source.db.prepare(s)))
  let r=await source.request('export')
  assert.equal(r.status,200)
  const backup=await r.json()
  const target=await fixture()
  const invalid=structuredClone(backup); invalid.tables.cards[0].deck_id='missing'
  r=await target.request('import',invalid); console.log('invalid FK',r.status,await counts(target.db))
  if(process.argv.includes('--baseline')) {assert.equal(r.status,500);assert.equal((await counts(target.db)).tracks,1);assert.equal((await counts(target.db)).decks,1)}
  else {assert.equal(r.status,500);assert.ok(Object.values(await counts(target.db)).every(n=>n===0))}
  const good=await fixture();r=await good.request('import',backup)
  assert.equal(r.status,200);assert.deepEqual(await counts(good.db),await counts(source.db))
  const export2=await (await good.request('export')).json();assert.deepEqual(backup.tables, export2.tables)
  console.log('PASS exact full v2 export/import, practice_attempts preserved')
  if(!process.argv.includes('--baseline')){
    const cap=await fixture(), edge=await fixture(), track=backup.tables.tracks[0]
    const atSize=(n)=>{
      const x=structuredClone(backup), total=Object.values(x.tables).reduce((s,r)=>s+r.length,0), card=x.tables.cards[0]
      for(let i=0;i<n-total;i++) x.tables.cards.push({...card,id:'extra-'+i,front:'Synthetic flashcard '+i,back:'Synthetic explanation and worked example '+i,position:i+1})
      assert.equal(Object.values(x.tables).reduce((s,r)=>s+r.length,0),n)
      return x
    }
    const over=atSize(501), exact=atSize(500)
    r=await cap.request('import',over);assert.equal(r.status,413);assert.ok(Object.values(await counts(cap.db)).every(n=>n===0));console.log('PASS 501 rows over cap 413 no writes')
    r=await edge.request('import',exact);assert.equal(r.status,200);assert.deepEqual((await (await edge.request('export')).json()).tables,exact.tables)
    console.log('PASS exact 500-row mixed atomic envelope and roundtrip')
    // Force the same transaction guard after another writer has committed,
    // even if both requests already completed their read-only emptiness checks.
    const expr=Object.keys(backup.tables).concat(['track_plans','ai_log','lesson_step_documents']).map(t=>`EXISTS(SELECT 1 FROM ${t})`).join(' OR ')
    await assert.rejects(edge.db.batch([
      edge.db.prepare(`INSERT INTO settings(key,value) SELECT '__restore_guard__',NULL WHERE ${expr}`),
      edge.db.prepare("INSERT INTO tracks(id,kind,name,created_at) VALUES('late','language','Late',1)")
    ]),/NOT NULL/)
    assert.equal((await counts(edge.db)).tracks,1)
    console.log('PASS forced in-transaction occupancy race guard (actual D1)')
    const race=await fixture(), two=structuredClone(backup)
    two.tables=Object.fromEntries(Object.entries(two.tables).map(([name])=>[name,[]]))
    two.tables.tracks=[{...track,id:'disjoint'}]
    const outcomes=await Promise.all([race.request('import',backup),race.request('import',two)])
    console.log('race status',outcomes.map(x=>x.status),await counts(race.db))
    assert.equal(outcomes.filter(x=>x.status===200).length,1)
    assert.equal((await counts(race.db)).tracks,1)
  }
} finally {await Promise.all(fixtures.map(m=>m.dispose()))}
