import { readFileSync, readdirSync } from 'node:fs'
import { execFileSync } from 'node:child_process'
import { build } from 'esbuild'
import { Miniflare, convertV4MiniflareOptions } from 'miniflare'
import { unstable_splitSqlQuery } from 'wrangler'
import assert from 'node:assert/strict'

const baseline = execFileSync('git', ['show', 'e327c37:worker/index.ts'], {encoding:'utf8'})
const source = readFileSync('worker/index.ts','utf8')
const wrapper = `
import handler from './worker/index.ts'
export default { async fetch(req,env,ctx) {
  if (new URL(req.url).pathname !== '/api/export') return handler.fetch(req,env,ctx)
  const db = env.DB
  let inserted = false
  async function advance() {
    if(inserted) return
    inserted = true
    await db.batch([
      db.prepare("INSERT INTO learn_lessons(id,track_id,slug,chapter,title,steps,data,created_at) VALUES('fixture/b','fixture','b','x','B',5,'{}',2)"),
      db.prepare("INSERT INTO learn_progress(lesson_id,step,done,checked,quiz_score,updated_at) VALUES('fixture/b',4,1,'[]',100,2)"),
      db.prepare("INSERT INTO practice_attempts(lesson_id,response,reflection,created_at,self_scores,rubric_version) VALUES('fixture/b','synthetic successor','',2,'{}','v1')")
    ])
  }
  const wrapped = {
    prepare(sql) {
      const stmt = db.prepare(sql)
      if(sql !== 'SELECT * FROM learn_lessons') return stmt
      return { real: stmt, async all(){const result=await stmt.all(); await advance(); return result} }
    },
    async batch(statements) {
      const result=await db.batch(statements.map(s=>s.real??s))
      await advance()
      return result
    }
  }
  return handler.fetch(req,{...env,DB:wrapped},ctx)
} }
`
async function run(label, workerSource, expectMixed) {
  const script=(await build({stdin:{contents:wrapper,resolveDir:process.cwd(),sourcefile:'export-consistency-fixture.ts',loader:'ts'},bundle:true,platform:'browser',format:'esm',write:false,external:['node:*','cloudflare:*'],plugins:[{name:'fixture-source',setup(b){b.onLoad({filter:/worker[\\/]index\.ts$/},()=>({contents:workerSource,loader:'ts'}))}}]})).outputFiles[0].text
  const mf=new Miniflare(convertV4MiniflareOptions({modules:true,script,compatibilityDate:'2026-11-01',compatibilityFlags:['nodejs_compat'],d1Databases:{DB:'synthetic-consistency'},bindings:{APP_TOKEN:'synthetic-test',KNOWLEDGE_CONTENT_POLICY:'off'}}))
  try {
    const db=await mf.getD1Database('DB')
    for(const f of readdirSync('migrations').filter(x=>x.endsWith('.sql')).sort()){
      const sql=unstable_splitSqlQuery(readFileSync('migrations/'+f,'utf8'))
      if(sql.length) await db.batch(sql.map(s=>db.prepare(s)))
    }
    await db.batch([
      "INSERT INTO tracks(id,kind,name,created_at) VALUES('fixture','language','Synthetic',1)",
      "INSERT INTO learn_lessons(id,track_id,slug,chapter,title,steps,data,created_at) VALUES('fixture/a','fixture','a','x','A',8,'{}',1)",
      "INSERT INTO learn_progress(lesson_id,step,done,checked,quiz_score,updated_at) VALUES('fixture/a',7,1,'[0]',80,1)",
      "INSERT INTO practice_attempts(lesson_id,response,reflection,created_at,self_scores,rubric_version) VALUES('fixture/a','synthetic predecessor','',1,'{}','v1')",
      "INSERT INTO settings(key,value) VALUES('ai_key_fixture','fake-not-exportable')"
    ].map(s=>db.prepare(s)))
    // Representative curriculum-size control, independent of interactive import cap.
    for(let i=0;i<756;i+=100) await db.batch(Array.from({length:Math.min(100,756-i)},(_,j)=>db.prepare("INSERT INTO learn_lessons(id,track_id,slug,chapter,title,steps,data,created_at) VALUES(?,'fixture',?,'x','Synthetic',5,'{}',1)").bind('fixture/s'+(i+j),'s'+(i+j))))
    const res=await mf.dispatchFetch('http://localhost/api/export',{headers:{authorization:'Bearer synthetic-test'}})
    assert.equal(res.status,200)
    const {tables}=await res.json()
    assert.equal(tables.learn_lessons.length,757)
    assert.equal(tables.learn_lessons.some(x=>x.id==='fixture/b'),false)
    assert.equal(tables.practice_attempts.some(x=>x.lesson_id==='fixture/b'),expectMixed)
    assert.equal(tables.learn_progress.some(x=>x.lesson_id==='fixture/b'),expectMixed)
    assert.equal(tables.learn_progress.find(x=>x.lesson_id==='fixture/a').quiz_score,80)
    assert.equal(tables.settings.some(x=>x.key==='ai_key_fixture'),false)
    assert.equal((await db.prepare("SELECT count(*) n FROM learn_lessons").first()).n,758)
    assert.deepEqual((await db.prepare('PRAGMA foreign_key_check').all()).results,[])
    console.log(label, '757 exported lessons; post-read database 758; successor attempt exported:',expectMixed)
  } finally {await mf.dispose()}
}
await run('RED pinned #31 sequential route',baseline,true)
await run('GREEN candidate transactional route',source,false)

