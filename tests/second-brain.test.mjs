import assert from 'node:assert/strict'
import { readFileSync, readdirSync } from 'node:fs'
import { registerHooks, stripTypeScriptTypes } from 'node:module'
import { DatabaseSync } from 'node:sqlite'
import { test } from 'node:test'
import { timingSafeEqual } from 'node:crypto'

registerHooks({
  resolve(specifier, context, next) {
    if (specifier.startsWith('.') && context.parentURL?.endsWith('.ts') && !/\.[a-z]+$/.test(specifier)) specifier += '.ts'
    return next(specifier, context)
  },
  load(url, context, next) {
    if (url.endsWith('.ts') && !url.includes('/node_modules/')) return { format: 'module', source: stripTypeScriptTypes(readFileSync(new URL(url), 'utf8'), { mode: 'transform' }), shortCircuit: true }
    return next(url, context)
  },
})
const { d1Usage, usageLevel, shouldLogD1UsageAlert } = await import('../worker/d1-usage.ts')
const { assessmentScopes, chooseScopedQuestions, assessAvailability } = await import('../worker/assessment.ts')
const { summarizeEvidence, loadConceptEvidence, questionLineageMap } = await import('../worker/concept-evidence.ts')
test('stage gates require their preceding chapter checkpoint and mandatory gates exclude optional graph', () => {
  for (const [stage, chapter] of [['b1','ml-evaluation'],['b2','llm-apps'],['b3','rag-data'],['b4','safety-ethics'],['b5','workflow-reliability'],['b6','ops-portfolio']]) {
    const scope = assessmentScopes.find(s => s.id === `ai-eng:${stage}-project-checkpoint`)
    assert.ok(scope?.required_lessons.includes(`ai-eng--${chapter}-checkpoint`), stage)
    assert.ok(!scope.required_lessons.some(id => id.includes('graph-optional')), stage)
  }
})
const { createExam, essayAttempts, getExam, saveAnswer, checkAnswer, submitExam } = await import('../worker/exam.ts')
const { reviewCard, resetCard, buildQueue } = await import('../worker/srs.ts')
const pressure = await import('../worker/storage-pressure.ts')
const { knowledgeApi, splitKnowledge, searchExpression, saveKnowledge, searchKnowledge } = await import('../worker/knowledge.ts')
const { brainApi, parseBrainAction } = await import('../worker/brain.ts')
const { Hono } = await import('hono')
const { HttpError } = await import('../worker/util.ts')
const { chatApi, CHAT_PROMPT_VERSION, CHAT_QUALITY_RULES } = await import('../worker/chat.ts')
const { knowledgeImportApi, processKnowledgeImport, consumeKnowledgeQueue, recoverKnowledgeImports } = await import('../worker/knowledge-import.ts')
const { extractHtml, importUrl, fetchKnowledge } = await import('../worker/knowledge-fetch.ts')
const { semanticApi, processSemanticSource, EMBEDDING_MODEL, recoverSemantic } = await import('../worker/semantic.ts')
const { app: application } = await import('../worker/index.ts')
const { default: worker } = await import('../worker/index.ts')
const { knowledgeGraphApi, canonicalConcept, parseLinkDraft } = await import('../worker/knowledge-graph.ts')
const { learningApi, searchLearning, learningResources, sourceConcepts, reviewRecommendations } = await import('../worker/learning.ts')
const { conceptsApi } = await import('../worker/concepts.ts')
const { planApi } = await import('../worker/plan.ts')
const { learnApi } = await import('../worker/learn.ts')
const { contentPolicyApi, assertContentReviewed, POLICY } = await import('../worker/content-policy.ts')
const { knowledgeImagesApi, fetchKnowledgeImage, imageInfo } = await import('../worker/knowledge-images.ts')
const { imageUrl } = await import('../worker/knowledge-fetch.ts')
// Workers exposes this method; use the corresponding native Node implementation.
crypto.subtle.timingSafeEqual = timingSafeEqual

class D1 {
  db = new DatabaseSync(':memory:')
  constructor() {
    this.db.exec('PRAGMA foreign_keys=ON;')
    for (const f of readdirSync(new URL('../migrations/', import.meta.url)).filter(x => x.endsWith('.sql')).sort()) this.db.exec(readFileSync(new URL('../migrations/' + f, import.meta.url), 'utf8'))
  }
  prepare(sql) {
    const db = this.db
    let bindings = []
    const params = () => Object.fromEntries(bindings.map((v, i) => [`?${i + 1}`, v]))
    return {
      reads: /^SELECT\b/i.test(sql),
      bind(...args) { bindings = args; return this },
      async all() { return { results: db.prepare(sql).all(params()) } },
      async first() { return db.prepare(sql).get(params()) ?? null },
      async run() { const out=db.prepare(sql).run(params()); return { meta: {last_row_id:Number(out.lastInsertRowid),changes:Number(out.changes)} } },
    }
  }
  async batch(statements) {
    this.db.exec('BEGIN')
    try { const out = []; for (const s of statements) out.push(await (s.reads ? s.all() : s.run())); this.db.exec('COMMIT'); return out }
    catch (e) { this.db.exec('ROLLBACK'); throw e }
  }
}
function fixture() {
  const DB = new D1()
  const app = new Hono()
  app.onError((e,c) => c.json({ error: e.message }, e instanceof HttpError ? e.status : 500))
  app.route('/', knowledgeApi); app.route('/', brainApi); app.route('/', chatApi); app.route('/', knowledgeImportApi); app.route('/', semanticApi)
  app.route('/', knowledgeGraphApi); app.route('/', learningApi); app.route('/', conceptsApi); app.route('/', learnApi)
  app.route('/', contentPolicyApi); app.route('/', knowledgeImagesApi)
  const env = { DB, KNOWLEDGE_CONTENT_POLICY: 'off', KNOWLEDGE_WRITE_LIMITS: 'off' }
  const request = async (path, body, method = body === undefined ? 'GET' : 'POST', extra = {}) => {
    const res = await app.request('http://test' + path, { method, headers: { 'content-type':'application/json' }, ...(body === undefined ? {} : { body: JSON.stringify(body) }) }, { ...env, ...extra })
    return { status: res.status, json: await res.json() }
  }
  return { DB, env, request }
}

function graphFixture() {
  const f = fixture()
  f.DB.db.exec(`
    INSERT INTO tracks(id,kind,name,created_at) VALUES ('ai-eng','tech','AI',1),('other','tech','Other',1);
    INSERT INTO concepts(id,title,aliases,created_at) VALUES ('ai/rag','Retrieval-Augmented Generation','["RAG"]',1),('ai/embeddings','Embeddings','[]',1);
    INSERT INTO concept_edges(from_id,to_id,type) VALUES ('ai/rag','ai/embeddings','prerequisite');
    INSERT INTO articles(id,track_id,slug,title,body,created_at,updated_at) VALUES ('ai-eng/reading','ai-eng','reading','Evidence manual','Retrieve evidence before generating an answer.',1,1),('other/reading','other','reading','Private scope other','Other track source must not cross the selected track.',1,1);
    INSERT INTO learn_lessons(id,track_id,slug,chapter,title,summary,data,created_at) VALUES ('ai-eng/lab','ai-eng','lab','Basics','Evidence lab','Practice finding evidence.','{"steps":[{"body":"Compare an answer against the retrieved passage."}]}',1);
    INSERT INTO chapters(id,track_id,position,title) VALUES ('ai-eng/b1','ai-eng',1,'Basics');
    INSERT INTO lessons(id,chapter_id,track_id,position,title,guide) VALUES ('ai-eng/check','ai-eng/b1','ai-eng',1,'Evidence checkpoint','Explain how retrieval grounds the answer.');
    INSERT INTO decks(id,track_id,name,created_at) VALUES ('ai-eng/deck','ai-eng','Evidence deck',1);
    INSERT INTO cards(id,deck_id,front,back,created_at) VALUES ('card-a','ai-eng/deck','Evidence question','Ground claims in evidence.',1);
    INSERT INTO questions(id,track_id,domain,type,stem,answer,created_at) VALUES ('question-a','ai-eng','rag','text','How do we ground an answer?','["evidence"]',1);
    INSERT INTO content_concepts(content_type,content_id,concept_id) VALUES ('article','ai-eng/reading','ai/rag'),('article','other/reading','ai/rag'),('learn','ai-eng/lab','ai/rag'),('lesson','ai-eng/check','ai/rag'),('deck','ai-eng/deck','ai/rag'),('question','question-a','ai/rag');
  `)
  return f
}
const GRAPH_BODY = 'RAG retrieves evidence before generating an answer. Embeddings represent meaning as vectors.'
function graphOutput() {
  return { concepts: [
    { concept_id:'',title:'RAG',summary:'',aliases:[],role:'explains',position:0,quote:'RAG retrieves evidence before generating an answer.' },
    { concept_id:'ai/embeddings',title:'Embeddings',summary:'',aliases:[],role:'related',position:0,quote:'Embeddings represent meaning as vectors.' },
  ], edges:[{from:0,to:1,type:'prerequisite'}] }
}
function graphModel(output = graphOutput()) {
  let calls = 0
  const extra = { AI_PROVIDERS:'workers',AI:{async run(_model,payload){calls++;assert.ok(payload.messages.some(m=>m.content.includes('chunks')));return {response:JSON.stringify(output)}}} }
  return {extra,get calls(){return calls}}
}
async function stagedGraph(f, output = graphOutput()) {
  const source=(await f.request('/knowledge/sources',{title:'My evidence notes',body:GRAPH_BODY,track_id:'ai-eng'})).json
  const model=graphModel(output)
  const p=await f.request(`/knowledge/sources/${source.id}/links/analyze`,{mode:'cloud',confirm_cloud:true},'POST',model.extra)
  assert.equal(p.status,200,JSON.stringify(p.json))
  return {source,model,p:p.json}
}
const selection = {revision:1,selected:[{index:0,concept_id:'ai/rag',role:'explains'},{index:1,concept_id:'ai/embeddings',role:'related'}],edges:[0]}

function policyModel() {
  let calls=0
  return {get calls(){return calls},extra:{KNOWLEDGE_CONTENT_POLICY:'enforce',APP_TOKEN:'policy-test-key',CONTENT_REVIEW_SECRET:'separate-private-fixture-signing-key-123456789',AI_PROVIDERS:'workers',AI:{async run(_model,payload){
    calls++;const part=JSON.parse(payload.messages[1].content).text
    return {response:JSON.stringify(part.includes('BLOCKED_FIXTURE')?{verdict:'block',categories:['fraud'],reason:'Nội dung lừa đảo trong fixture.'}:part.includes('UNCERTAIN_FIXTURE')?{verdict:'review',categories:['uncertain'],reason:'Cần làm rõ ngữ cảnh.'}:{verdict:'allow',categories:[],reason:'Tài liệu học tập trong fixture.'})}
  }}}}
}

test('content gate rejects direct saves, unsigned/tampered receipts and block/review verdicts before storing sources', async () => {
  const f=fixture(),model=policyModel(),doc={title:'Safety example',body:'How to recognize fraud and report suspicious messages.'}
  assert.equal((await f.request('/knowledge/sources',doc,'POST',model.extra)).status,428)
  assert.equal((await f.request('/knowledge/policy/review',{...doc,mode:'cloud'},'POST',model.extra)).status,400)
  const blocked=await f.request('/knowledge/policy/review',{...doc,body:'BLOCKED_FIXTURE',mode:'cloud',confirm_cloud:true},'POST',model.extra)
  assert.equal(blocked.json.verdict,'block');assert.equal(blocked.json.receipt,null)
  const review=await f.request('/knowledge/policy/review',{...doc,body:'UNCERTAIN_FIXTURE',mode:'cloud',confirm_cloud:true},'POST',model.extra)
  assert.equal(review.json.verdict,'review');assert.equal(review.json.receipt,null)
  const allowed=await f.request('/knowledge/policy/review',{...doc,mode:'cloud',confirm_cloud:true},'POST',model.extra)
  assert.equal(allowed.json.verdict,'allow');assert.equal(model.calls,3)
  const [payload] = allowed.json.receipt.split('.')
  const attackerKey=await crypto.subtle.importKey('raw',new TextEncoder().encode(model.extra.APP_TOKEN),{name:'HMAC',hash:'SHA-256'},false,['sign'])
  const forgedSig=Buffer.from(await crypto.subtle.sign('HMAC',attackerKey,new TextEncoder().encode(payload))).toString('base64url')
  assert.equal((await f.request('/knowledge/sources',{...doc,moderation_receipt:payload+'.'+forgedSig},'POST',model.extra)).status,428,'Knowing APP_TOKEN must not allow signing review receipts')
  for (const change of [{body:doc.body+' modified'},{title:'Different title'},{url:'https://docs.python.org/3/'}]) assert.equal((await f.request('/knowledge/sources',{...doc,...change,moderation_receipt:allowed.json.receipt},'POST',model.extra)).status,428)
  assert.equal((await f.request('/knowledge/sources',{...doc,moderation_receipt:allowed.json.receipt.slice(0,-8)+'tampered'},'POST',model.extra)).status,428)
  const saved=await f.request('/knowledge/sources',{...doc,moderation_receipt:allowed.json.receipt},'POST',model.extra)
  assert.equal(saved.status,201,JSON.stringify(saved.json))
  assert.equal(f.DB.db.prepare('SELECT policy FROM knowledge_safety').get().policy,POLICY)
  assert.equal((await f.request('/knowledge/search?q=fraud',undefined,'GET',model.extra)).json.length,1)
  const before=f.DB.db.prepare('SELECT total_changes() n').get().n
  assert.equal((await f.request('/knowledge/sources/'+saved.json.id,{...doc,base_revision:1},'PUT',model.extra)).status,200)
  assert.equal(f.DB.db.prepare('SELECT total_changes() n').get().n,before)
})

test('review scans all text parts; expired receipts, local failure and invalid model output fail closed', async () => {
  const f=fixture(),model=policyModel(),doc={title:'Long fixture',body:'a'.repeat(12000)+'BLOCKED_FIXTURE'}
  const result=await f.request('/knowledge/policy/review',{...doc,mode:'cloud',confirm_cloud:true},'POST',model.extra)
  assert.equal(result.json.verdict,'block');assert.equal(result.json.checked_parts,2);assert.equal(model.calls,2)
  const good={title:'Expiry',body:'A short benign education example.'}
  const allowed=await f.request('/knowledge/policy/review',{...good,mode:'cloud',confirm_cloud:true},'POST',model.extra)
  const now=Date.now
  try {Date.now=()=>now()+901000;await assert.rejects(assertContentReviewed({...f.env,...model.extra},good.title,good.body,null,allowed.json.receipt),/kiểm tra/)} finally {Date.now=now}
  const original=globalThis.fetch;let cloud=0
  try {
    globalThis.fetch=async()=>Response.json({choices:[{message:{content:'{"verdict":"allow","categories":["fraud"],"reason":"inconsistent"}'}}]})
    const fail=await f.request('/knowledge/policy/review',{...good,mode:'local'},'POST',{...model.extra,LOCAL_AI_URL:'http://127.0.0.1:11434/v1/chat/completions',CONTENT_REVIEW_LOCAL_MODEL:'fixture',AI:{async run(){cloud++;throw Error('no cloud')}}})
    assert.equal(fail.status,503);assert.equal(cloud,0)
  } finally {globalThis.fetch=original}
  assert.equal(f.DB.db.prepare('SELECT count(*) n FROM knowledge_sources').get().n,0)
})

test('admission reviewer uses operator configuration, not caller/chat provider or model settings', async () => {
  const f=fixture(),model=policyModel();let called=false
  const result=await f.request('/knowledge/policy/review',{title:'Education',body:'A benign learning fixture.',mode:'cloud',confirm_cloud:true,model:'caller-controlled-model',provider:'openrouter'},'POST',{...model.extra,AI_PROVIDERS:'unconfigured-provider',CONTENT_REVIEW_MODEL:'operator-approved-fixture',AI:{async run(name){called=true;assert.equal(name,'operator-approved-fixture');return {response:'{"verdict":"allow","categories":[],"reason":"Fixture"}'}}}})
  assert.equal(result.status,200);assert.equal(called,true)
  const missingSecret=await f.request('/knowledge/policy/review',{title:'Education',body:'A benign learning fixture.',mode:'cloud',confirm_cloud:true},'POST',{...model.extra,CONTENT_REVIEW_SECRET:undefined})
  assert.equal(missingSecret.status,503)
})

test('legacy sources stay readable but are excluded from FTS, graph and semantic hydration until reviewed', async () => {
  const f=graphFixture(),{source}=await stagedGraph(f)
  await f.request(`/knowledge/sources/${source.id}/links/approve`,selection)
  const model=policyModel(),strict={...f.env,...model.extra}
  assert.deepEqual(await searchKnowledge(strict,'RAG',null,{semantic:false}),[])
  assert.deepEqual(await sourceConcepts(strict,[source.id]),[])
  assert.ok(!(await searchLearning(strict,'RAG')).some(h=>h.type==='knowledge'))
  assert.ok(!(await f.request('/concepts/ai/rag',undefined,'GET',model.extra)).json.content.some(h=>h.content_type==='knowledge'))
  assert.equal((await f.request('/knowledge/sources/'+source.id,undefined,'GET',model.extra)).status,200)
  assert.equal((await f.request('/knowledge',undefined,'GET',model.extra)).json.items.find(s=>s.id===source.id).reviewed,false)
  const allowed=await f.request('/knowledge/policy/review',{title:source.title,body:source.body,mode:'cloud',confirm_cloud:true},'POST',model.extra)
  assert.equal((await f.request(`/knowledge/sources/${source.id}/safety`,{revision:2,receipt:allowed.json.receipt},'POST',model.extra)).status,409)
  assert.equal((await f.request(`/knowledge/sources/${source.id}/safety`,{revision:1,receipt:allowed.json.receipt},'POST',model.extra)).status,200)
  assert.equal((await searchKnowledge(strict,'RAG',null,{semantic:false})).length,1)
  assert.ok((await sourceConcepts(strict,[source.id])).includes('ai/rag'))
  assert.equal((await f.request('/knowledge/sources/'+source.id,undefined,'GET',model.extra)).json.revision,1,'Moderation alone must not rewrite the source')
  f.DB.db.exec("DELETE FROM knowledge_safety; INSERT INTO settings(key,value) VALUES ('knowledge_semantic_enabled','true')")
  strict.AI={async run(){return {data:[Array(1024).fill(0.1)]}}}
  strict.KNOWLEDGE_VECTORS={async query(){return {matches:[{id:source.id+':r1:p0',score:0.99}]}}}
  assert.deepEqual(await searchKnowledge(strict,'unmatchedquery'),[])
})

test('source/audit creation rolls back together and an unreviewed URL draft cannot bypass the gate', async () => {
  const f=fixture(),model=policyModel(),doc={title:'Atomic safety',body:'A short study note on safe learning.'}
  const allowed=await f.request('/knowledge/policy/review',{...doc,mode:'cloud',confirm_cloud:true},'POST',model.extra)
  f.DB.db.exec("CREATE TRIGGER safety_failure BEFORE INSERT ON knowledge_safety BEGIN SELECT RAISE(ABORT,'safety constraint'); END")
  assert.equal((await f.request('/knowledge/sources',{...doc,moderation_receipt:allowed.json.receipt},'POST',model.extra)).status,409)
  assert.equal(f.DB.db.prepare('SELECT count(*) n FROM knowledge_sources').get().n,0)
  f.DB.db.exec("INSERT INTO knowledge_import_jobs(id,url,status,title,body,created_at,updated_at) VALUES ('ki_8888888888888888','https://docs.python.org/3/','review','Draft','Unreviewed text',1,1)")
  assert.equal((await f.request('/knowledge/imports/ki_8888888888888888/approve',{},'POST',model.extra)).status,428)
  assert.equal(f.DB.db.prepare('SELECT status FROM knowledge_import_jobs').get().status,'review')
})

test('blocked hosts reject even configured import/image domains; extraction keeps approved article images without trackers', () => {
  assert.throws(()=>importUrl('https://docs.python.org/3/',{KNOWLEDGE_BLOCKED_HOSTS:'python.org'}),/chặn/)
  assert.throws(()=>imageUrl('https://docs.python.org/a.png',{KNOWLEDGE_BLOCKED_HOSTS:'docs.python.org'}),/chặn/)
  for(const u of ['https://www.aibuilderclub.com.evil.org/a.png','https://127.0.0.1/a.png','https://user:pass@docs.python.org/a.png','https://docs.python.org/a.svg','https://docs.python.org/_next/image?url=https://evil.org/a.png']) assert.throws(()=>imageUrl(u,{}),u)
  const html='<img src="https://tracker.invalid/p.png" width="1"><main><img src="../diagram.png" alt="A &amp; B"><img src="data:image/png;base64,xxx" data-src="/lazy.webp" alt="Lazy"><img src="https://unknown.org/a.png" alt="Unknown"><img src="/avatar.png" width="32" height="32"></main>'
  const parsed=extractHtml(html,'https://www.aibuilderclub.com/blog/example',{})
  assert.match(parsed.body,/!\[A & B\]\(<https:\/\/www.aibuilderclub.com\/diagram.png>\)/)
  assert.ok(parsed.body.includes('https://www.aibuilderclub.com/lazy.webp'))
  assert.ok(parsed.body.includes('Unknown')&&!parsed.body.includes('tracker.invalid')&&!parsed.body.includes('unknown.org')&&!parsed.body.includes('avatar.png'))
})

test('image proxy validates bytes, dimensions, MIME, redirects and streaming limits without sending credentials', async () => {
  const png=Uint8Array.from(Buffer.from('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAusB9Wl6zAAAAABJRU5ErkJggg==','base64'))
  // Structural fixture: signature/IHDR/IDAT/IEND. Full decoding is checked in the browser.
  const tiny=new Uint8Array(58);tiny.set([137,80,78,71,13,10,26,10,0,0,0,13,73,72,68,82]);new DataView(tiny.buffer).setUint32(16,1);new DataView(tiny.buffer).setUint32(20,1)
  tiny.set([0,0,0,1,73,68,65,84,0,0,0,0,0],33);tiny.set([0,0,0,0,73,69,78,68,0,0,0,0],46)
  assert.equal(imageInfo(tiny).type,'image/png')
  const bomb=tiny.slice();new DataView(bomb.buffer).setUint32(16,100000)
  assert.throws(()=>imageInfo(bomb),/pixel/)
  assert.throws(()=>imageInfo(new TextEncoder().encode('<svg onload="alert(1)"></svg>')),/Ảnh/)
  const previous=globalThis.fetch
  try {
    globalThis.fetch=async(_url,init)=>{assert.equal(init.redirect,'manual');assert.ok(!Object.keys(init.headers).some(k=>/authorization|cookie/i.test(k)));return new Response(tiny,{headers:{'content-type':'image/png'}})}
    assert.equal((await fetchKnowledgeImage('https://docs.python.org/a.png',{})).width,1)
    globalThis.fetch=async()=>new Response(tiny,{headers:{'content-type':'image/jpeg'}})
    await assert.rejects(fetchKnowledgeImage('https://docs.python.org/a.png',{}),/khớp/)
    globalThis.fetch=async()=>new Response(png,{headers:{'content-type':'image/png','content-length':'2000001'}})
    await assert.rejects(fetchKnowledgeImage('https://docs.python.org/a.png',{}),/2 MB/)
    globalThis.fetch=async()=>new Response(new Uint8Array(2000001),{headers:{'content-type':'image/png'}})
    await assert.rejects(fetchKnowledgeImage('https://docs.python.org/a.png',{}),/2 MB/)
    globalThis.fetch=async()=>new Response(null,{status:302,headers:{location:'https://127.0.0.1/private.png'}})
    await assert.rejects(fetchKnowledgeImage('https://docs.python.org/a.png',{}),/HTTPS/)
  } finally {globalThis.fetch=previous}
})

test('repeated over-limit requests do not continue writing quota counters', async () => {
  const f=fixture();let calls=0
  const extra={AI_PROVIDERS:'workers',AI:{async run(){calls++;return {response:'{"action":"answer","answer":"Fixture"}'}}}}
  for(let i=0;i<12;i++)assert.equal((await f.request('/brain/run',{question:'Quota',mode:'cloud'},'POST',extra)).status,200)
  const before=f.DB.db.prepare('SELECT total_changes() n').get().n
  for(let i=0;i<20;i++)assert.equal((await f.request('/brain/run',{question:'Quota',mode:'cloud'},'POST',extra)).status,429)
  assert.equal(f.DB.db.prepare('SELECT total_changes() n').get().n,before)
  assert.equal(calls,12)
})

test('backup imports cannot forge review audits or bless malicious derived chunks', async () => {
  const f=fixture(),model=policyModel(),doc={title:'Restore fixture',body:'A benign source about studying carefully.'}
  const approval=(await f.request('/knowledge/policy/review',{...doc,mode:'cloud',confirm_cloud:true},'POST',model.extra)).json
  const saved=(await f.request('/knowledge/sources',{...doc,moderation_receipt:approval.receipt},'POST',model.extra)).json
  const audit=f.DB.db.prepare('SELECT * FROM knowledge_safety').get()
  const chunk=f.DB.db.prepare('SELECT * FROM knowledge_chunks').get()
  const env={...f.env,...model.extra}
  const backup=await (await application.request('http://test/api/export',{headers:{authorization:'Bearer '+env.APP_TOKEN}},env)).json()
  backup.tables.knowledge_chunks=[{...chunk,body:'BLOCKED_FIXTURE injected chunk'}]
  backup.tables.knowledge_safety=[audit]
  const restore=DB=>application.request('http://test/api/import',{method:'POST',headers:{authorization:'Bearer '+env.APP_TOKEN,'content-type':'application/json'},body:JSON.stringify(backup)},{...env,DB})
  assert.equal((await restore(f.DB)).status,409)
  assert.equal(f.DB.db.prepare('SELECT body FROM knowledge_chunks').get().body,doc.body)
  const target=fixture()
  assert.equal((await restore(target.DB)).status,200)
  assert.equal(target.DB.db.prepare('SELECT count(*) n FROM knowledge_safety').get().n,0)
  assert.deepEqual(await searchKnowledge({...env,DB:target.DB},'BLOCKED_FIXTURE',null,{semantic:false}),[])
  assert.equal((await target.request(`/knowledge/sources/${saved.id}/safety`,{revision:1,receipt:approval.receipt},'POST',model.extra)).status,200)
  assert.equal(target.DB.db.prepare('SELECT body FROM knowledge_chunks').get().body,doc.body)
  assert.equal(target.DB.db.prepare('SELECT count(*) n FROM knowledge_revisions').get().n,1)
})

test('concept labels resolve aliases, validate exact quoted evidence and reject duplicate/invalid graph assertions', async () => {
  const catalog=[{id:'ai/rag',title:'Retrieval-Augmented Generation',summary:'',aliases:['RAG']}]
  assert.equal(canonicalConcept(catalog,'',['rag']).id,'ai/rag')
  assert.equal(canonicalConcept(catalog,'',['unrelated']),null)
  assert.throws(()=>canonicalConcept([...catalog,{id:'x/ambiguous',title:'Other',summary:'',aliases:['RAG']}],'',['RAG']))
  const draft=await parseLinkDraft(JSON.stringify(graphOutput()),catalog,[GRAPH_BODY],9)
  assert.equal(draft.concepts[0].id,'ai/rag');assert.equal(draft.concepts[0].is_new,false)
  assert.equal(draft.analyzed_chunks,1);assert.equal(draft.total_chunks,9)
  assert.ok(draft.concepts[1].id.startsWith('personal/'))
  const bad=graphOutput();bad.concepts[0].quote='This invented quote is absent.'
  await assert.rejects(parseLinkDraft(JSON.stringify(bad),catalog,[GRAPH_BODY],1),/dẫn chứng/)
  const duplicate=graphOutput();duplicate.concepts[1]={...duplicate.concepts[0]}
  await assert.rejects(parseLinkDraft(JSON.stringify(duplicate),catalog,[GRAPH_BODY],1),/trùng/)
  const edge=graphOutput();edge.edges[0].to=5
  await assert.rejects(parseLinkDraft(JSON.stringify(edge),catalog,[GRAPH_BODY],1),/Quan hệ/)
})

test('graph proposal analysis requires consent, is cached, and only reviewed links become searchable in both directions', async () => {
  const f=graphFixture();const {source,model,p}=await stagedGraph(f)
  assert.equal(p.state,'ready');assert.equal(model.calls,1)
  assert.equal(f.DB.db.prepare('SELECT count(*) n FROM knowledge_concept_links').get().n,0)
  assert.equal((await f.request(`/knowledge/sources/${source.id}/links/analyze`,{mode:'cloud'},'POST',model.extra)).status,400)
  await f.request(`/knowledge/sources/${source.id}/links/analyze`,{mode:'cloud',confirm_cloud:true},'POST',model.extra)
  assert.equal(model.calls,1,'No repeated AI calls for the same source revision')
  assert.equal((await f.request(`/knowledge/sources/${source.id}/links/approve`,{...selection,selected:[{index:0,concept_id:'missing/id',role:'explains'}]})).status,400)
  const result=await f.request(`/knowledge/sources/${source.id}/links/approve`,selection)
  assert.equal(result.status,200,JSON.stringify(result.json));assert.equal(result.json.state,'approved')
  const changes=f.DB.db.prepare('SELECT total_changes() n').get().n
  await f.request(`/knowledge/sources/${source.id}/links/approve`,selection)
  assert.equal(f.DB.db.prepare('SELECT total_changes() n').get().n,changes,'Approval is idempotent')
  assert.deepEqual((await sourceConcepts(f.env,[source.id])).sort(),['ai/embeddings','ai/rag'])
  assert.ok((await f.request('/concepts/ai/rag')).json.content.some(c=>c.content_type==='knowledge'&&c.content_id===source.id))
  const related=(await f.request(`/knowledge/sources/${source.id}/related`)).json
  for(const type of ['article','learn','lesson','deck','question']) assert.ok(related.some(r=>r.type===type),type)
  assert.ok(!related.some(r=>r.track_id==='other'))
  const reverse=(await f.request('/learning/content?type=article&id=ai-eng%2Freading')).json
  assert.ok(reverse.resources.some(r=>r.type==='knowledge'&&r.id===source.id))
  assert.equal((await f.request('/learning/content?type=__proto__&id=x')).status,400)
  assert.equal((await f.request('/learning/content?type=learn&id=missing')).status,404)
  await f.request(`/knowledge/sources/${source.id}/links`,undefined,'DELETE')
  assert.deepEqual(await sourceConcepts(f.env,[source.id]),[])
  assert.ok(!(await f.request('/concepts/ai/rag')).json.content.some(c=>c.content_id===source.id))
})

test('new concepts are created only on approval; stale versions and a raced approval cannot publish links', async () => {
  const f=graphFixture(), out=graphOutput();out.concepts=[{...out.concepts[0],concept_id:'',title:'Evidence provenance',summary:'Track evidence origin',aliases:['source lineage']}];out.edges=[]
  const {source,p}=await stagedGraph(f,out)
  assert.ok(p.draft.concepts[0].is_new)
  const id=p.draft.concepts[0].id
  assert.equal(f.DB.db.prepare('SELECT count(*) n FROM concepts WHERE id=?').get(id).n,0)
  const picked={revision:1,selected:[{index:0,concept_id:id,role:'explains'}],edges:[]}
  const batch=f.DB.batch.bind(f.DB);let raced=false
  f.DB.batch=async statements=>{if(!raced){raced=true;await f.request('/knowledge/sources/'+source.id,{title:source.title,body:'Changed during approval.',base_revision:1,track_id:'ai-eng'},'PUT')}return batch(statements)}
  const race=await f.request(`/knowledge/sources/${source.id}/links/approve`,picked)
  assert.equal(race.status,409)
  assert.equal(f.DB.db.prepare('SELECT count(*) n FROM concepts WHERE id=?').get(id).n,0)
  assert.equal(f.DB.db.prepare('SELECT count(*) n FROM knowledge_concept_links').get().n,0)
  const g=graphFixture(), staged=await stagedGraph(g,out), next=staged.source
  assert.equal((await g.request(`/knowledge/sources/${next.id}/links/approve`,picked)).status,200)
  assert.equal(g.DB.db.prepare('SELECT source FROM concepts WHERE id=?').get(id).source,'user')
  await g.request('/knowledge/sources/'+next.id,{title:next.title,body:'A changed source without the prior assertion.',track_id:'ai-eng',base_revision:1},'PUT')
  assert.equal((await g.request(`/knowledge/sources/${next.id}/links/approve`,picked)).status,409)
  assert.deepEqual(await sourceConcepts(g.env,[next.id]),[])
  assert.equal((await g.request(`/knowledge/sources/${next.id}/links`)).json.proposal,null)
  await g.request('/knowledge/sources/'+next.id,undefined,'DELETE')
  assert.equal(g.DB.db.prepare('SELECT count(*) n FROM knowledge_link_proposals').get().n,0)
  assert.equal(g.DB.db.prepare('SELECT count(*) n FROM knowledge_concept_links').get().n,0)
})

test('graph approval rolls back as a batch; source edits hide prior-version graph edges and quoted links', async () => {
  const f=graphFixture();const {source}=await stagedGraph(f)
  f.DB.db.exec("CREATE TRIGGER fail_graph BEFORE INSERT ON knowledge_concept_edges BEGIN SELECT RAISE(ABORT,'graph failed'); END")
  assert.equal((await f.request(`/knowledge/sources/${source.id}/links/approve`,selection)).status,500)
  assert.equal(f.DB.db.prepare('SELECT count(*) n FROM knowledge_concept_links').get().n,0)
  assert.equal((await f.request(`/knowledge/sources/${source.id}/links`)).json.proposal.state,'ready')
  f.DB.db.exec('DROP TRIGGER fail_graph')
  await f.request(`/knowledge/sources/${source.id}/links/approve`,selection)
  await f.request('/knowledge/sources/'+source.id,{title:source.title,body:'Unrelated updated material with a distinct body.',base_revision:1,track_id:'ai-eng'},'PUT')
  assert.ok(!(await f.request('/concepts/ai/rag')).json.content.some(r=>r.content_id===source.id))
  assert.deepEqual((await f.request(`/knowledge/sources/${source.id}/related`)).json,[])
})

test('unified retrieval spans library, steps, paths, decks, questions and approved personal sources without writes or track leaks', async () => {
  const f=graphFixture();const {source}=await stagedGraph(f)
  await f.request(`/knowledge/sources/${source.id}/links/approve`,selection)
  f.DB.db.exec("UPDATE questions SET active=0 WHERE id='question-a'")
  const before=f.DB.db.prepare('SELECT total_changes() n').get().n
  const hits=await searchLearning(f.env,'RAG','ai-eng',[source.id])
  assert.ok(hits.some(h=>h.type==='learn'&&h.body.includes('Compare an answer')))
  assert.ok(hits.some(h=>h.type==='knowledge'&&h.href.includes('revision=1')))
  assert.ok(hits.some(h=>h.type==='article'&&h.via.includes('ai/rag')))
  assert.ok(!hits.some(h=>h.type==='question'||h.track_id==='other'))
  assert.deepEqual(await learningResources(f.env,[],'ai-eng',"%'); DROP TABLE cards;--"),[])
  assert.equal(f.DB.db.prepare('SELECT total_changes() n').get().n,before)
  f.DB.db.prepare('UPDATE articles SET body=? WHERE id=?').run('Unrelated prefix. '.repeat(1200)+'laterneedle is explained here.','ai-eng/reading')
  assert.ok((await searchLearning(f.env,'laterneedle','ai-eng')).some(h=>h.body.includes('laterneedle is explained here.')),'Excerpt must include matches beyond the first 12k characters')
})

test('review recommendations use the latest graded result and actual links, without changing grades or FSRS', async () => {
  const f=graphFixture()
  f.DB.db.exec(`INSERT INTO review_log(card_id,rating,prev_state,next_due,revlog,reviewed_at) VALUES ('card-a',1,0,100,'{}',10);
    INSERT INTO exams(id,track_id,mode,title,question_ids,started_at,submitted_at) VALUES ('exam-a','ai-eng','short','Test','["question-a"]',1,11);
    INSERT INTO exam_answers(exam_id,question_id,correct,answered_at) VALUES ('exam-a','question-a',0,11);`)
  const changes=f.DB.db.prepare('SELECT total_changes() n').get().n
  const recommendations=await reviewRecommendations(f.env)
  assert.equal(recommendations.length,2)
  assert.ok(recommendations.every(r=>r.resources.some(h=>h.type==='article')))
  assert.equal(f.DB.db.prepare('SELECT total_changes() n').get().n,changes)
  f.DB.db.exec(`INSERT INTO review_log(card_id,rating,prev_state,next_due,revlog,reviewed_at) VALUES ('card-a',3,0,200,'{}',20);
    INSERT INTO exams(id,track_id,mode,title,question_ids,started_at,submitted_at) VALUES ('exam-b','ai-eng','short','Test','["question-a"]',2,21);
    INSERT INTO exam_answers(exam_id,question_id,correct,answered_at) VALUES ('exam-b','question-a',1,21);`)
  assert.deepEqual(await reviewRecommendations(f.env),[])
})

test('simultaneous graph analysis reserves one model call; local analysis never calls a cloud provider', async () => {
  const f=graphFixture()
  const source=(await f.request('/knowledge/sources',{title:'Lease test',body:GRAPH_BODY})).json
  let entered,release,calls=0
  const started=new Promise(resolve=>{entered=resolve}), blocked=new Promise(resolve=>{release=resolve})
  const extra={AI_PROVIDERS:'workers',AI:{async run(){calls++;entered();await blocked;return {response:JSON.stringify(graphOutput())}}}}
  const pending=f.request(`/knowledge/sources/${source.id}/links/analyze`,{mode:'cloud',confirm_cloud:true},'POST',extra)
  await started
  const concurrent=await f.request(`/knowledge/sources/${source.id}/links/analyze`,{mode:'cloud',confirm_cloud:true},'POST',extra)
  assert.equal(concurrent.json.state,'analyzing');assert.equal(calls,1)
  release();assert.equal((await pending).json.state,'ready')
  const g=graphFixture(), original=globalThis.fetch
  const s=(await g.request('/knowledge/sources',{title:'Local graph',body:GRAPH_BODY})).json
  let cloud=0
  try {
    globalThis.fetch=async url=>{assert.equal(url,'http://127.0.0.1:11434/v1/chat/completions');return Response.json({choices:[{message:{content:JSON.stringify(graphOutput())}}]})}
    const result=await g.request(`/knowledge/sources/${s.id}/links/analyze`,{mode:'local'},'POST',{LOCAL_AI_URL:'http://127.0.0.1:11434/v1/chat/completions',LOCAL_AI_MODEL:'fixture',AI_PROVIDERS:'workers',AI:{async run(){cloud++;throw Error('Cloud forbidden')}}})
    assert.equal(result.status,200);assert.equal(result.json.provider,'local');assert.equal(cloud,0)
  } finally {globalThis.fetch=original}
})

test('approved new labels can be corrected to an existing alias; a name collision rolls back all new concepts', async () => {
  const f=graphFixture(),out=graphOutput();out.concepts=[{...out.concepts[0],title:'Novel label',aliases:[]}];out.edges=[]
  const {source,p}=await stagedGraph(f,out)
  const accepted=await f.request(`/knowledge/sources/${source.id}/links/approve`,{revision:1,selected:[{index:0,concept_id:p.draft.concepts[0].id,title:'rag',aliases:[],role:'related'}],edges:[]})
  assert.equal(accepted.status,200)
  assert.equal(accepted.json.draft.concepts[0].id,'ai/rag')
  assert.equal(f.DB.db.prepare("SELECT count(*) n FROM concepts WHERE kind='personal'").get().n,0)
  const g=graphFixture(),staged=await stagedGraph(g,out)
  g.DB.db.prepare('INSERT INTO concept_name_keys(normalized_name,concept_id) VALUES (?,?)').run('novel label','ai/embeddings')
  const collision=await g.request(`/knowledge/sources/${staged.source.id}/links/approve`,{revision:1,selected:[{index:0,concept_id:staged.p.draft.concepts[0].id,role:'explains'}],edges:[]})
  assert.equal(collision.status,409)
  assert.equal(g.DB.db.prepare("SELECT count(*) n FROM concepts WHERE kind='personal'").get().n,0)
  assert.equal(g.DB.db.prepare('SELECT count(*) n FROM knowledge_concept_links').get().n,0)
})

test('maximum approval batches group alias writes and keep the statement count bounded', async () => {
  const f=graphFixture(),out={concepts:Array.from({length:8},(_,i)=>({concept_id:'',title:`Novel concept ${i}`,summary:'',aliases:Array.from({length:5},(_,j)=>`Alias ${i} ${j}`),role:'explains',position:0,quote:GRAPH_BODY})),edges:Array.from({length:8},(_,i)=>({from:i,to:(i+1)%8,type:'related'}))}
  const {source,p}=await stagedGraph(f,out)
  let size=0;const batch=f.DB.batch.bind(f.DB)
  f.DB.batch=async s=>{size=s.length;return batch(s)}
  const result=await f.request(`/knowledge/sources/${source.id}/links/approve`,{revision:1,selected:p.draft.concepts.map((c,index)=>({index,concept_id:c.id,role:c.role})),edges:[0,1,2,3,4,5,6,7]})
  assert.equal(result.status,200,JSON.stringify(result.json))
  assert.ok(size<=33,size)
  assert.equal(f.DB.db.prepare('SELECT count(*) n FROM concept_name_keys').get().n,48)
})

test('agent learning/review tools carry cited resources into saved runs; graph backups round-trip with integrity', async () => {
  const f=graphFixture(),out=graphOutput();out.concepts.push({...out.concepts[0],title:'Evidence lineage',aliases:[]});out.edges.push({from:2,to:0,type:'related'})
  const {source,p}=await stagedGraph(f,out)
  const accepted=await f.request(`/knowledge/sources/${source.id}/links/approve`,{...selection,selected:[...selection.selected,{index:2,concept_id:p.draft.concepts[2].id,role:'explains'}],edges:[0,1]})
  assert.equal(accepted.status,200)
  f.DB.db.exec("INSERT INTO review_log(card_id,rating,prev_state,next_due,revlog,reviewed_at) VALUES ('card-a',1,0,100,'{}',10)")
  let calls=0
  const run=await f.request('/brain/run',{question:'RAG evidence study plan',mode:'cloud'},'POST',{AI_PROVIDERS:'workers',AI:{async run(_model,payload){
    calls++
    if(calls===1) {assert.ok(payload.messages.some(m=>m.content.includes('learning_evidence')));return {response:'{"action":"get_review_recommendations"}'}}
    assert.ok(payload.messages.some(m=>m.content.includes('Evidence manual')))
    return {response:'{"action":"answer","answer":"Read the evidence manual [L1]. No schedule changed."}'}
  }}})
  assert.equal(run.status,200);assert.equal(run.json.learning_sources.length>0,true)
  assert.deepEqual((await f.request('/brain/runs/'+run.json.id)).json.learning_sources,run.json.learning_sources)
  const env={...f.env,APP_TOKEN:'graph-backup'}
  const req=async(path,body)=>{const r=await application.request('http://test/api'+path,{method:body===undefined?'GET':'POST',headers:{authorization:'Bearer graph-backup','content-type':'application/json'},...(body===undefined?{}:{body:JSON.stringify(body)})},env);return {status:r.status,json:await r.json()}}
  const backup=await req('/export')
  assert.equal(backup.status,200);assert.ok(backup.json.tables.concept_name_keys.length>0)
  assert.equal((await req('/import',backup.json)).status,409)
  env.DB=fixture().DB
  assert.equal((await req('/import',backup.json)).status,200)
  assert.equal(env.DB.db.prepare('SELECT count(*) n FROM knowledge_concept_links').get().n,3)
  assert.equal(env.DB.db.prepare('SELECT count(*) n FROM knowledge_concept_edges').get().n,2)
  assert.deepEqual(env.DB.db.prepare('PRAGMA foreign_key_check').all(),[])
})

test('versioned source lifecycle: dedup, optimistic lock, search replacement, historic body, deletion', async () => {
  const { DB, request } = fixture()
  const a = await request('/knowledge/sources', { title:'Kafka', body:'Kafka lưu sự kiện và consumer offset.', url:'https://example.org/kafka' })
  assert.equal(a.status,201); const id = a.json.id
  assert.equal((await request('/knowledge/search?q=su%20kien')).json[0].source_id, id)
  assert.equal((await request('/knowledge/sources', { title:'Copy',body:'Kafka lưu sự kiện và consumer offset.\r\n' })).status,409)
  assert.equal((await request('/knowledge/sources/' + id, { title:'New',body:'Đã cập nhật nội dung khác.',base_revision:0 },'PUT')).status,409)
  const update = await request('/knowledge/sources/' + id, { title:'Consumer',body:'Consumer checkpoint bền vững.',base_revision:1 },'PUT')
  assert.equal(update.status,200); assert.equal(update.json.revision,2)
  assert.deepEqual((await request('/knowledge/search?q=offset')).json,[])
  assert.equal((await request('/knowledge/search?q=checkpoint')).json[0].revision,2)
  assert.match((await request(`/knowledge/sources/${id}/revisions/1`)).json.body,/offset/)
  assert.equal((await request('/knowledge/sources/' + id, { title:'Consumer',body:'Consumer checkpoint bền vững.',base_revision:2 },'PUT')).json.revision,2)
  assert.equal((await request('/knowledge')).json.items.length,1)
  assert.equal((await request('/knowledge/sources/' + id,undefined,'DELETE')).status,200)
  assert.deepEqual((await request('/knowledge/search?q=checkpoint')).json,[])
  assert.equal(DB.db.prepare('SELECT count(*) n FROM knowledge_revisions').get().n,0)
  assert.deepEqual(DB.db.prepare('PRAGMA foreign_key_check').all(),[])
})

test('strict input limits and FTS syntax remain data, not operators', async () => {
  const { request } = fixture()
  assert.equal((await request('/knowledge/sources', { title:'x',body:'x',url:'javascript:alert(1)' })).status,400)
  assert.equal((await request('/knowledge/sources', { title:'x',body:'x',track_id:'missing' })).status,400)
  assert.equal((await request('/knowledge/sources', { title:'x',body:'x'.repeat(60001) })).status,400)
  assert.equal((await request('/knowledge/sources', null)).status,400)
  assert.equal((await request('/knowledge/search?q='+encodeURIComponent('" OR * NOT x:(abc)'))).status,200)
  assert.equal(searchExpression('---'), '')
  const original = ('Một ví dụ 😀 có dấu.\n').repeat(300)
  assert.equal(splitKnowledge(original).join(''),original)
  assert.ok(splitKnowledge(original).every(x => x.length <= 1800 && !/[\uD800-\uDBFF]$/.test(x)))
})

test('atomic batch rolls back FTS and source when a later revision write fails', async () => {
  const { DB, request } = fixture()
  const a = (await request('/knowledge/sources',{title:'Original',body:'original unique term'})).json
  DB.db.exec("CREATE TRIGGER reject_revision BEFORE INSERT ON knowledge_revisions WHEN new.revision=2 BEGIN SELECT RAISE(ABORT,'constraint test'); END;")
  assert.equal((await request('/knowledge/sources/'+a.id,{title:'Bad',body:'changed content',base_revision:1},'PUT')).status,409)
  assert.equal((await request('/knowledge/sources/'+a.id)).json.revision,1)
  assert.equal((await request('/knowledge/search?q=original')).json.length,1)
  assert.equal((await request('/knowledge/search?q=changed')).json.length,0)
})

test('main API enforces auth; export/restore includes sources, versions, search and agent history', async () => {
  const { DB } = fixture()
  const env={DB,KNOWLEDGE_CONTENT_POLICY:'off',KNOWLEDGE_WRITE_LIMITS:'off',APP_TOKEN:'test-secret'}
  const req=async (path,body,token='test-secret') => {
    const r=await application.request('http://test/api'+path,{method:body===undefined?'GET':'POST',headers:{authorization:'Bearer '+token,'content-type':'application/json'},...(body===undefined?{}:{body:JSON.stringify(body)})},env)
    return {status:r.status,json:await r.json()}
  }
  assert.equal((await req('/knowledge',undefined,'wrong')).status,401)
  assert.equal((await req('/brain/run',{question:'x',mode:'cloud'},'wrong')).status,401)
  await req('/knowledge/sources',{title:'Backup knowledge',body:'Knowledge restore evidence'})
  DB.db.exec("INSERT INTO knowledge_import_jobs(id,url,status,title,body,created_at,updated_at) VALUES ('ki_3333333333333333','https://docs.python.org','review','Staged backup','Staged draft text',1,1)")
  DB.db.exec("INSERT INTO settings(key,value) VALUES ('ai_key_groq','private-key');")
  const backup=await req('/export')
  assert.equal(backup.status,200)
  assert.equal(backup.json.tables.knowledge_sources.length,1)
  assert.equal(backup.json.tables.knowledge_revisions.length,1)
  assert.equal(backup.json.tables.knowledge_import_jobs[0].body,'Staged draft text')
  assert.ok(!JSON.stringify(backup.json).includes('private-key'))
  assert.equal((await req('/import',backup.json)).status,409)
  // A fresh target rebuilds the search index through the chunk triggers.
  const target=fixture().DB
  env.DB=target
  assert.equal((await req('/import',backup.json)).status,200)
  assert.equal((await req('/knowledge/search?q=restore')).json.length,1)
  assert.deepEqual(target.db.prepare('PRAGMA foreign_key_check').all(),[])
  assert.equal(target.db.prepare('SELECT body FROM knowledge_import_jobs').get().body,'Staged draft text')
  target.db.exec("INSERT INTO knowledge_fts(knowledge_fts,rank) VALUES ('integrity-check',1)")
})

test('pagination returns all sources once even with shared timestamps; invalid cursor fails', async () => {
  const { DB, request } = fixture()
  for(let i=0;i<35;i++) await request('/knowledge/sources',{title:'Doc '+i,body:'Distinct body '+i})
  DB.db.exec('UPDATE knowledge_sources SET created_at=1000')
  const first=(await request('/knowledge')).json
  assert.equal(first.items.length,30)
  const second=(await request('/knowledge?before='+encodeURIComponent(first.next))).json
  assert.equal(second.items.length,5)
  assert.equal(new Set([...first.items,...second.items].map(s=>s.id)).size,35)
  assert.equal((await request('/knowledge?before=invalid')).status,400)
})

test('agent reads real SQLite evidence and progress through bounded tool loop; never mutates study data', async () => {
  const { DB, request } = fixture()
  await request('/knowledge/sources',{title:'Kafka notes',body:'Kafka offset: checkpoint trước commit có thể gây replay.'})
  let calls = 0
  const AI = { async run(_model, input) {
    calls++
    if (calls===1) {
      assert.match(JSON.stringify(input.messages), /checkpoint/)
      return { response: JSON.stringify({action:'get_learning_progress'}) }
    }
    assert.match(JSON.stringify(input.messages),/get_learning_progress/)
    return { response:JSON.stringify({action:'answer',answer:'Hãy kiểm tra checkpoint [K1]. Đây là đề xuất bài tập, chưa lưu.'}) }
  } }
  const r = await request('/brain/run',{question:'Kafka checkpoint',mode:'cloud'},'POST',{AI,AI_PROVIDERS:'workers'})
  assert.equal(r.status,200); assert.equal(calls,2); assert.equal(r.json.trace.length,2)
  assert.equal(r.json.sources[0].revision,1)
  assert.equal(DB.db.prepare('SELECT count(*) n FROM cards').get().n,0)
  const old = await request('/brain/runs/'+r.json.id)
  assert.equal(old.json.answer,r.json.answer)
  assert.equal((await request('/brain/runs')).json.length,1)
  await request('/brain/runs/'+r.json.id,undefined,'DELETE')
  assert.equal((await request('/brain/runs/'+r.json.id)).status,404)
})

test('unsupported tools are rejected and repeated tool requests stop after three decisions', async () => {
  assert.throws(() => parseBrainAction('{"action":"delete_source","source_id":"x"}'))
  assert.throws(() => parseBrainAction('{"action":"fetch_url","url":"http://127.0.0.1"}'))
  assert.throws(() => parseBrainAction('null'))
  const { request } = fixture(); let calls = 0
  const AI = { async run() { calls++; return {response:'{"action":"get_learning_progress"}'} } }
  const r=await request('/brain/run',{question:'Giúp tôi học',mode:'cloud'},'POST',{AI,AI_PROVIDERS:'workers'})
  assert.equal(r.status,200); assert.equal(calls,3); assert.equal(r.json.stopped_by_limit,true)
  assert.equal(r.json.trace.length,3)
})

test('local mode uses only operator endpoint, never configured cloud; invalid JSON and unavailable local fail closed', async () => {
  const { request } = fixture()
  let cloudCalls=0, fetches=0
  const original=globalThis.fetch
  const extra={LOCAL_AI_URL:'http://127.0.0.1:11434/v1/chat/completions',LOCAL_AI_MODEL:'fixture',AI:{async run(){cloudCalls++;throw Error('must not call cloud')}}}
  try {
    globalThis.fetch=async (url,init) => {
      fetches++; assert.equal(url,extra.LOCAL_AI_URL)
      assert.equal(JSON.parse(init.body).model,'fixture')
      return Response.json({choices:[{message:{content:'{"action":"answer","answer":"Local answer"}'}}]})
    }
    assert.equal((await request('/brain/run',{question:'Local test',mode:'local',url:'https://evil.invalid'},'POST',extra)).json.provider,'local')
    globalThis.fetch=async () => Response.json({choices:[{message:{content:'not JSON'}}]})
    assert.equal((await request('/brain/run',{question:'Local test',mode:'local'},'POST',extra)).status,502)
    globalThis.fetch=async () => { throw Error('secret endpoint failure') }
    const fail=await request('/brain/run',{question:'Local test',mode:'local'},'POST',extra)
    assert.equal(fail.status,502); assert.ok(!fail.json.error.includes('secret endpoint'))
    assert.equal((await request('/brain/run',{question:'Local test',mode:'local'})).status,503)
    assert.equal(cloudCalls,0);assert.equal(fetches,1)
  } finally {globalThis.fetch=original}
})

test('agent shares chat rate budget and rejects the thirteenth request before model execution', async () => {
  const { request } = fixture(); let calls=0
  const extra={AI:{async run(){calls++;return {response:'{"action":"answer","answer":"OK"}'}}},AI_PROVIDERS:'workers'}
  for(let i=0;i<12;i++) assert.equal((await request('/brain/run',{question:'Test',mode:'cloud'},'POST',extra)).status,200)
  assert.equal((await request('/brain/run',{question:'Test',mode:'cloud'},'POST',extra)).status,429)
  assert.equal(calls,12)
})

test('ordinary chat retrieves personal evidence even without a selected track', async () => {
  const { request }=fixture()
  await request('/knowledge/sources',{title:'Personal offset note',body:'offset marker PRIVATE_REFERENCE_42'})
  const thread=(await request('/chat/threads',{})).json
  let seen=false
  const AI={async run(_model,input){
    assert.match(input.messages[0].content,/PRIVATE_REFERENCE_42/)
    assert.match(input.messages[0].content,/phiên bản 1/)
    seen=true
    return {response:'Theo nguồn cá nhân: offset marker.'}
  }}
  const r=await request('/chat/threads/'+thread.id+'/messages',{content:'offset marker'},'POST',{AI,AI_PROVIDERS:'workers'})
  assert.equal(r.status,200)
  assert.equal(seen,true)
  assert.equal(r.json.messages[1].content,'Theo nguồn cá nhân: offset marker.')
  assert.equal(r.json.messages[1].provider,'workers')
  assert.equal(r.json.messages[1].model,'@cf/google/gemma-4-26b-a4b-it')
  assert.equal(r.json.messages[1].prompt_version,CHAT_PROMPT_VERSION)
  assert.equal(typeof r.json.messages[1].latency_ms,'number')
  const saved=(await request('/chat/threads/'+thread.id)).json.list[1]
  assert.equal(saved.provider,'workers')
  assert.equal(saved.model,r.json.messages[1].model)
  assert.equal(saved.prompt_version,CHAT_PROMPT_VERSION)
  const feedback=await request('/chat/messages/'+saved.id+'/feedback',{rating:'down',reason:'wrong-fact',eval_consent:true})
  assert.equal(feedback.status,200)
  assert.equal(feedback.json.eval_consent,true)
  const reviewed=(await request('/chat/threads/'+thread.id)).json.list[1]
  assert.equal(reviewed.feedback_rating,'down')
  assert.equal(reviewed.eval_consent,1)
  await request('/chat/messages/'+saved.id+'/feedback',{rating:'up',reason:'correct',eval_consent:false})
  assert.equal((await request('/chat/threads/'+thread.id)).json.list[1].eval_consent,0)
})

test('chat tutor rules cover the five anonymized production issues', () => {
  for (const term of ['follow-up','Vietnamese translations','synonyms','subject, predicate and object','property graphs','topic map','Never call a concept mastered']) assert.ok(CHAT_QUALITY_RULES.includes(term),term)
})

test('lesson chat grounds Goethe A1 and IELTS in the selected step and replays the original context', async () => {
  const { DB, request } = fixture()
  DB.db.exec(`INSERT INTO tracks(id,kind,name,created_at) VALUES ('de','language','German',1),('en','language','English',1)`)
  const insert = DB.db.prepare(`
    INSERT INTO learn_lessons(id,track_id,slug,chapter,title,data,created_at) VALUES (?,?,?,?,?,?,1)
  `)
  for (const [track, slug] of [['de', 'goethe-a1-h3-01'], ['en', 'ielts-w1-table-01'], ['de', 'goethe-a2-h3-01']]) {
    const steps = ['Opening', 'Explanation'].map((title, index) => ({ title, body: `${slug} step ${index}` }))
    insert.run(`${track}/${slug}`, track, slug, 'Test chapter', 'Lesson title',
      JSON.stringify({ steps, check: [{ q: 'QUIZ_QUESTION', answer: 0, why: 'QUIZ_ANSWER' }] }))
  }

  const thread = (await request('/chat/threads', { track_id: 'en' })).json
  const path = `/chat/threads/${thread.id}`
  const calls = []
  let modelText = 'Dựa vào nội dung bước học.\n[B1]'
  const provider = { AI_PROVIDERS: 'workers', AI: { async run(_model, input) {
    calls.push(input.messages)
    return { response: modelText }
  } } }
  const send = (content, lesson_context) => request(path + '/messages', { content, lesson_context }, 'POST', provider)
  const lastPrompt = () => JSON.parse(calls.at(-1).at(-1).content)
  const germanStep = { lesson_id: 'de/goethe-a1-h3-01', step_index: 1 }
  const englishStep = { lesson_id: 'en/ielts-w1-table-01', step_index: 0 }
  const citation = { ...germanStep, lesson_title: 'Lesson title', step_title: 'Explanation' }

  const german = await send('Isolated turn marker', { ...germanStep, body: 'CLIENT_TEXT' })
  assert.equal(german.status, 200, JSON.stringify(german.json))
  assert.equal(lastPrompt().lesson_step.body, 'goethe-a1-h3-01 step 1')
  assert.match(calls.at(-1)[0].content, /German at Goethe A1 level/)
  assert.doesNotMatch(JSON.stringify(calls.at(-1)), /step 0|QUIZ_|CLIENT_TEXT/)
  assert.deepEqual(german.json.messages[1].lesson_citation, citation)
  assert.equal(german.json.messages[1].content, 'Dựa vào nội dung bước học.')
  assert.deepEqual((await request(path)).json.list.at(-1).lesson_citation, citation)

  const follow = await send('Còn trường hợp này?', { ...germanStep, step_index: 0 })
  assert.equal(follow.status, 200)
  assert.equal(lastPrompt().lesson_step.body, 'goethe-a1-h3-01 step 0')
  assert.match(JSON.stringify(calls.at(-1)), /Isolated turn marker/)

  modelText = 'Một câu trả lời chung. [B9](https://example.invalid/forged)'
  const english = await send('Why this step?', englishStep)
  assert.equal(english.status, 200)
  assert.equal(lastPrompt().lesson_step.body, 'ielts-w1-table-01 step 0')
  assert.match(calls.at(-1)[0].content, /English for IELTS/)
  assert.doesNotMatch(JSON.stringify(calls.at(-1)), /Isolated turn marker|Còn trường hợp này/)
  assert.equal(english.json.messages[1].lesson_citation, null)
  assert.equal(english.json.messages[1].content, 'Một câu trả lời chung.')

  modelText = 'Dựa vào nội dung bước học.\n[B1]'
  const replay = await request(path + '/regenerate', { lesson_context: germanStep }, 'POST', provider)
  assert.equal(replay.status, 200)
  assert.equal(lastPrompt().lesson_step.body, 'ielts-w1-table-01 step 0')
  assert.deepEqual(replay.json.message.lesson_citation, { ...englishStep, lesson_title: 'Lesson title', step_title: 'Opening' })

  const revised = await request(`/chat/messages/${german.json.messages[0].id}`, { content: 'Giải thích lại?', lesson_context: englishStep }, 'PUT', provider)
  assert.equal(revised.status, 200)
  assert.equal(lastPrompt().lesson_step.body, 'goethe-a1-h3-01 step 1')
  assert.deepEqual(revised.json.messages.at(-1).lesson_citation, citation)

  const before = calls.length
  assert.equal((await send('Quiz or missing step', { ...germanStep, step_index: 2 })).status, 404)
  assert.equal((await send('Unsupported lesson', { lesson_id: 'de/goethe-b1-h3-01', step_index: 0 })).status, 400)
  assert.equal((await send('Invalid step', { ...germanStep, step_index: -1 })).status, 400)
  assert.equal(calls.length, before)
})

test('FTS step search stays within seeded courses and follows edits and deletes', async () => {
  const { DB, request } = fixture()
  DB.db.exec("INSERT INTO tracks(id,kind,name,created_at) VALUES ('de','language','German',1),('en','language','English',1)")
  const insert = DB.db.prepare('INSERT INTO learn_lessons(id,track_id,slug,chapter,title,data,source,created_at) VALUES (?,?,?,?,?,?,?,1)')
  const data = JSON.stringify({
    steps: [{ title: 'Đặt nhãn bằng chứng', body: 'Đặt dấu nhắc. Die Straße ist leer.', key: 'Tách dữ kiện.' },
      { title: 'Kết luận', body: 'KiemchungFTS chỉ nằm trong bước hai.' }],
    check: [{ q: 'khoabimatkiemtra', why: 'dapankiemtra' }],
  })
  for (const [track, slug, source] of [
    ['de', 'goethe-a1-h3-01', 'seed'],
    ['de', 'goethe-b1-h3-01', 'seed'],
    ['en', 'ielts-r-summary-01', 'seed'],
    ['en', 'ielts-custom', 'user'],
  ]) insert.run(`${track}/${slug}`, track, slug, 'Test chapter', 'Một bài học', data, source)
  const search = (q, track = '') => request(`/learn/search?${new URLSearchParams(track ? { q, track } : { q })}`)

  const german = await search('dat nhan bang chung strasse', 'de')
  assert.equal(german.status, 200, JSON.stringify(german.json))
  assert.equal(german.json[0].lesson_id, 'de/goethe-a1-h3-01')
  assert.equal(german.json[0].step_index, 0)
  assert.equal(german.json[0].step_title, 'Đặt nhãn bằng chứng')
  assert.match(german.json[0].excerpt, /Đặt dấu nhắc\./)
  const street = (await search('straße', 'de')).json
  assert.deepEqual(street.map((row) => row.step_index), [0])
  assert.equal(street[0].excerpt, 'Die Straße ist leer.')
  assert.deepEqual((await search('Đặt nhãn', 'en')).json.map((row) => row.lesson_id), ['en/ielts-r-summary-01'])
  assert.equal((await search('kiemchungfts')).json.length, 2)
  assert.deepEqual((await search('khoabimatkiemtra OR dapankiemtra')).json, [])
  assert.deepEqual((await search('"* () :')).json, [])
  assert.equal((await search('tin', 'it')).status, 400)

  const id = 'de/goethe-a1-h3-01'
  const revised = { ...JSON.parse(data), steps: [{ title: 'Bước thay thế', body: 'MetadatchangeFTS' }] }
  DB.db.prepare('UPDATE learn_lessons SET data=? WHERE id=?').run(JSON.stringify(revised), id)
  assert.deepEqual((await search('straße', 'de')).json, [])
  assert.deepEqual((await search('kiemchungfts', 'de')).json, [])
  assert.equal((await search('metadatchangefts', 'de')).json[0].step_title, 'Bước thay thế')
  const before = DB.db.prepare('SELECT total_changes() n').get().n
  DB.db.prepare('UPDATE learn_lessons SET data=? WHERE id=?').run(JSON.stringify({ ...revised, check: [{ q: 'New quiz only' }] }), id)
  assert.equal(DB.db.prepare('SELECT total_changes() n').get().n - before, 1, 'a quiz-only edit should not reindex any steps')
  DB.db.prepare('DELETE FROM learn_lessons WHERE id=?').run(id)
  assert.deepEqual((await search('metadatchangefts', 'de')).json, [])
})

test('current-step chat supplies related FTS results from the same course and persists only offered citations', async () => {
  const { DB, request } = fixture()
  DB.db.exec("INSERT INTO tracks(id,kind,name,created_at) VALUES ('de','language','German',1),('en','language','English',1)")
  const insert = DB.db.prepare('INSERT INTO learn_lessons(id,track_id,slug,chapter,title,data,created_at) VALUES (?,?,?,?,?,?,1)')
  const lesson = (steps) => JSON.stringify({ steps })
  insert.run('en/ielts-w1-table-01', 'en', 'ielts-w1-table-01', 'Tables', 'Sunshine',
    lesson([{ title: 'Overview', body: 'The warm season stands out.' }, { title: 'Quantile', body: 'Fairlee has 720 hours.' }]))
  insert.run('de/goethe-a1-h3-01', 'de', 'goethe-a1-h3-01', 'Audio', 'Message',
    lesson([{ title: 'Fairlee', body: 'CROSS_TRACK_MARKER Fairlee 720 hours.' }]))
  const thread = (await request('/chat/threads', { track_id: 'de' })).json
  const path = `/chat/threads/${thread.id}`
  const provider = { AI_PROVIDERS: 'workers', AI: { async run(_model, input) {
    const prompt = JSON.parse(input.messages.at(-1).content)
    assert.equal(prompt.lesson_step.body, 'The warm season stands out.')
    assert.deepEqual(prompt.related_steps.map(({ id, body }) => ({ id, body })), [{ id: 'B2', body: 'Fairlee has 720 hours.' }])
    return { response: 'Fairlee có 720 giờ nắng.\n[B1] [B2] [B999]' }
  } } }
  const result = await request(path + '/messages', {
    content: 'Fairlee', lesson_context: { lesson_id: 'en/ielts-w1-table-01', step_index: 0 },
  }, 'POST', provider)
  assert.equal(result.status, 200, JSON.stringify(result.json))
  assert.equal(result.json.messages[1].content, 'Fairlee có 720 giờ nắng.')
  assert.deepEqual(result.json.messages[1].lesson_citations.map((hit) => hit.step_index), [0, 1])
  const history = (await request(path)).json.list
  assert.deepEqual(history.at(-1).lesson_citations, result.json.messages[1].lesson_citations)
  DB.db.prepare('UPDATE chat_messages SET lesson_citation=? WHERE id=?')
    .run(JSON.stringify(history.at(-1).lesson_citations[0]), history.at(-1).id)
  assert.equal((await request(path)).json.list.at(-1).lesson_citations.length, 1, 'existing production citation objects still load')
})

test('DELF, HSK and Goethe A2 search and chat use the correct exam level', async () => {
  const { DB, request } = fixture()
  DB.db.exec(`INSERT INTO tracks(id,kind,name,created_at) VALUES
    ('de','language','German',1),('fr','language','French',1),('zh','language','Chinese',1)`)
  const insert = DB.db.prepare('INSERT INTO learn_lessons(id,track_id,slug,chapter,title,data,created_at) VALUES (?,?,?,?,?,?,1)')
  const cases = [
    { track: 'de', slug: 'goethe-a2-s1-01', other: 'goethe-a1-h1-01',
      query: 'Überweisung', alt: 'Uberweisung', body: 'Die Überweisung ist morgen fällig.', language: /Goethe A2/ },
    { track: 'fr', slug: 'ecrire-message-delf-a2', other: 'delf-a1-pe2-01',
      query: 'réservation', alt: 'reservation', body: 'Votre réservation est confirmée.', language: /DELF A2/ },
    { track: 'zh', slug: 'hsk1-l1-01', other: 'hsk2-r1-01', query: '喜欢', alt: 'xihuan',
      body: '我很喜欢喝牛奶。 Wǒ hěn xǐhuan hē niúnǎi.', language: /HSK\s*1/ },
  ]
  for (const { track, slug, other, body } of cases) {
    const steps = [{ title: 'Opening', body: 'Current lesson context.' }, { title: 'Example', body }]
    insert.run(`${track}/${slug}`, track, slug, 'Exam practice', 'Example lesson', JSON.stringify({ steps }))
    const otherSteps = [{ title: 'Other example', body: `${body} CROSS_LEVEL_MARKER` }]
    insert.run(`${track}/${other}`, track, other, 'Exam practice', 'Other level', JSON.stringify({ steps: otherSteps }))
  }
  for (const { track, slug, query, alt, body, language } of cases) {
    const lesson_id = `${track}/${slug}`
    for (const q of [query, alt]) {
      const found = await request(`/learn/search?${new URLSearchParams({ q, track })}`)
      assert.equal(found.status, 200, JSON.stringify(found.json))
      assert.ok(found.json.some((row) => row.lesson_id === lesson_id && row.step_index === 1 && row.excerpt))
      assert.equal(found.json.length, 2, 'track search spans both seeded levels')
    }
    const thread = (await request('/chat/threads', { track_id: track })).json
    const AI = { async run(_model, input) {
      const prompt = JSON.parse(input.messages.at(-1).content)
      assert.match(input.messages[0].content, language)
      assert.equal(prompt.lesson_step.body, 'Current lesson context.')
      assert.deepEqual(prompt.related_steps.map((step) => step.body), [body])
      return { response: 'This step has the relevant example.\n[B2]' }
    } }
    const result = await request(`/chat/threads/${thread.id}/messages`, {
      content: query, lesson_context: { lesson_id, step_index: 0 },
    }, 'POST', { AI, AI_PROVIDERS: 'workers' })
    assert.equal(result.status, 200, JSON.stringify(result.json))
    assert.deepEqual(result.json.messages[1].lesson_citations.map((hit) => [hit.lesson_id, hit.step_index]), [[lesson_id, 1]])
  }
  const han = await request(`/learn/search?${new URLSearchParams({ q: '奶', track: 'zh' })}`)
  assert.equal(han.status, 200)
  assert.equal(han.json.length, 2, 'single Han characters match inside unspaced text')
})

test('URL gate enforces exact trusted HTTPS hosts, no credentials/ports/literals or redirect bypass', async () => {
  assert.equal(importUrl('https://docs.python.org/3/tutorial/?x=1#top',{}).href,'https://docs.python.org/3/tutorial/?x=1')
  for (const host of ['learn.microsoft.com', 'www.aibuilderclub.com', 'aibuilderclub.com', 'www.baeldung.com']) {
    assert.equal(importUrl(`https://${host}/article#section`, {}).href, `https://${host}/article`)
    assert.throws(() => importUrl(`https://${host}.evil.org/article`, {}))
    assert.throws(() => importUrl(`https://evil.${host}/article`, {}))
    assert.throws(() => importUrl(`https://${host}/article`, { KNOWLEDGE_IMPORT_HOSTS: 'docs.python.org' }), 'Explicit operator override must still replace defaults')
  }
  for(const url of ['http://docs.python.org','https://user:secret@docs.python.org','https://docs.python.org:8443','https://evil.docs.python.org','https://docs.python.org.evil.org','https://127.0.0.1','https://2130706433','https://[::1]','https://localhost','https://x.local','file:///etc/passwd']) {
    assert.throws(()=>importUrl(url,{KNOWLEDGE_IMPORT_HOSTS:'docs.python.org,127.0.0.1,localhost,x.local'}),url)
  }
  const previous=globalThis.fetch;let calls=0
  try {
    globalThis.fetch=async (_url,init)=>{calls++;assert.equal(init.redirect,'manual');assert.ok(!Object.keys(init.headers).some(k=>/authorization|cookie/i.test(k)));return new Response(null,{status:302,headers:{location:'https://127.0.0.1/admin'}})}
    await assert.rejects(fetchKnowledge('https://docs.python.org',{}),/Host/)
    assert.equal(calls,1)
  } finally {globalThis.fetch=previous}
})

test('HTML extraction prefers main, drops hidden/navigation/scripts, preserves code indentation and nested content once', () => {
  const result=extractHtml('<html><head><title>A &amp; B</title></head><body><nav>NO_NAV</nav><header>NO_HEADER</header><main><article><h1>Offset</h1><p>A &amp; B.</p><div hidden>NO_HIDDEN</div><script>NO_SCRIPT</script><pre><code>if ready:\n    commit()\n\n\n    end()</code></pre><p>&lt;img src=x&gt;</p></article></main><footer>NO_FOOTER</footer></body></html>')
  assert.equal(result.title,'A & B')
  for(const word of ['NO_NAV','NO_HEADER','NO_HIDDEN','NO_SCRIPT','NO_FOOTER']) assert.ok(!result.body.includes(word))
  assert.equal(result.body.match(/Offset/g).length,1)
  assert.ok(result.body.includes('    commit()\n\n\n    end()'))
  assert.ok(result.body.includes('\\<img src=x\\>'))
  const list=extractHtml('<main><h2>Title<a class="headerlink">¶</a></h2><ul><li><p>First</p></li><li><p>Second</p></li></ul></main>').body
  assert.match(list,/- First/);assert.match(list,/- Second/);assert.ok(!list.includes('¶'))
})

test('fetcher bounds streamed bytes, decoded size, content type, UTF-8 and redirect count', async () => {
  const previous=globalThis.fetch
  try {
    globalThis.fetch=async()=>new Response('ok',{headers:{'content-type':'application/pdf'}})
    await assert.rejects(fetchKnowledge('https://docs.python.org',{}),/PDF/)
    globalThis.fetch=async()=>new Response('x'.repeat(512001),{headers:{'content-type':'text/plain'}})
    await assert.rejects(fetchKnowledge('https://docs.python.org',{}),/512/)
    globalThis.fetch=async()=>new Response('x'.repeat(60001),{headers:{'content-type':'text/plain'}})
    await assert.rejects(fetchKnowledge('https://docs.python.org',{}),/60.000/)
    globalThis.fetch=async()=>new Response(new Uint8Array([255]),{headers:{'content-type':'text/plain; charset=utf-8'}})
    await assert.rejects(fetchKnowledge('https://docs.python.org',{}),/UTF-8/)
    globalThis.fetch=async()=>new Response('x',{headers:{'content-type':'text/plain; charset=latin1'}})
    await assert.rejects(fetchKnowledge('https://docs.python.org',{}),/UTF-8/)
    let n=0;globalThis.fetch=async()=>{n++;return new Response(null,{status:302,headers:{location:'/again'}})}
    await assert.rejects(fetchKnowledge('https://docs.python.org',{}),/chuyển hướng/)
    assert.equal(n,4)
  } finally {globalThis.fetch=previous}
})

test('queued import stages a review draft; duplicate delivery does not fetch twice; approval is idempotent', async () => {
  const {DB,env,request}=fixture(), sent=[]
  const extra={KNOWLEDGE_QUEUE:{async send(message){sent.push(message)}}}
  const r=await request('/knowledge/imports',{url:'https://docs.python.org/3/tutorial/'},'POST',extra)
  assert.equal(r.status,202);const id=r.json.id
  assert.equal((await request('/knowledge/imports',{url:'https://docs.python.org/3/tutorial/#same'},'POST',extra)).json.id,id)
  assert.equal(sent.length,1)
  const previous=globalThis.fetch;let calls=0
  try {
    globalThis.fetch=async()=>{calls++;return new Response('<main><h1>Checkpoint</h1><p>review unique evidence</p></main>',{headers:{'content-type':'text/html; charset=utf-8'}})}
    assert.equal(await processKnowledgeImport(env,id),null)
    let acks=0
    await consumeKnowledgeQueue({messages:[{body:{job_id:id},ack(){acks++},retry(){assert.fail('must not retry completed job')}}]},env)
    assert.equal(acks,1);assert.equal(calls,1)
  } finally {globalThis.fetch=previous}
  assert.equal((await request('/knowledge/imports/'+id)).json.status,'review')
  assert.deepEqual((await request('/knowledge/search?q=Checkpoint')).json,[])
  assert.ok(!('body' in (await request('/knowledge/imports')).json[0]))
  const saved=await request('/knowledge/imports/'+id+'/approve',{title:'Reviewed title',body:'Edited evidence after review'})
  assert.equal(saved.status,200);assert.equal(saved.json.status,'saved')
  assert.equal((await request('/knowledge/imports/'+id+'/approve',{})).json.source_id,saved.json.source_id)
  assert.equal((await request('/knowledge/search?q=Edited')).json.length,1)
  assert.equal(DB.db.prepare('SELECT count(*) n FROM knowledge_sources').get().n,1)
  await request('/knowledge/imports/'+id,undefined,'DELETE')
  assert.equal((await request('/knowledge/sources/'+saved.json.source_id)).status,200)
})

test('approval reuses an existing exact body and no new source/ID is created', async () => {
  const {DB,request}=fixture()
  const source=(await request('/knowledge/sources',{title:'Original',body:'Already saved body'})).json
  const id='ki_2222222222222222'
  DB.db.prepare("INSERT INTO knowledge_import_jobs(id,url,status,title,body,created_at,updated_at) VALUES (?,?,'review',?,?,1,1)").run(id,'https://docs.python.org','Imported','Already saved body')
  const a=await request('/knowledge/imports/'+id+'/approve',{})
  assert.equal(a.json.source_id,source.id)
  assert.equal(DB.db.prepare('SELECT count(*) n FROM knowledge_sources').get().n,1)
  assert.equal((await request('/knowledge/sources/'+source.id)).json.title,'Original')
})

test('transient failures retry at most three times, permanent failures stop, and deleted jobs cannot publish', async () => {
  const {DB,env,request}=fixture()
  const extra={KNOWLEDGE_QUEUE:{async send(){}}}
  const id=(await request('/knowledge/imports',{url:'https://docs.python.org/retry'},'POST',extra)).json.id
  const previous=globalThis.fetch
  try {
    globalThis.fetch=async()=>new Response(null,{status:503})
    assert.equal(await processKnowledgeImport(env,id),30)
    assert.equal(await processKnowledgeImport(env,id),30)
    assert.equal(await processKnowledgeImport(env,id),null)
    const failed=(await request('/knowledge/imports/'+id)).json
    assert.equal(failed.status,'failed');assert.equal(failed.attempts,3)
    assert.equal((await request('/knowledge/imports/'+id+'/retry',{},'POST',extra)).json.attempts,0)
    globalThis.fetch=async()=>new Response(null,{status:404})
    assert.equal(await processKnowledgeImport(env,id),null)
    assert.equal((await request('/knowledge/imports/'+id)).json.status,'failed')
    await request('/knowledge/imports/'+id,undefined,'DELETE')
    globalThis.fetch=async()=>{assert.fail('deleted job must not fetch')}
    assert.equal(await processKnowledgeImport(env,id),null)
    assert.equal(DB.db.prepare('SELECT count(*) n FROM knowledge_sources').get().n,0)
  } finally {globalThis.fetch=previous}
})

test('expired lease recovery rejects results from the older worker', async () => {
  const {DB,env,request}=fixture()
  const id=(await request('/knowledge/imports',{url:'https://docs.python.org/lease'},'POST',{KNOWLEDGE_QUEUE:{async send(){}}})).json.id
  const previous=globalThis.fetch;let release,started
  const ready=new Promise(resolve=>{started=resolve})
  try {
    globalThis.fetch=()=>{started();return new Promise(resolve=>{release=resolve})}
    const first=processKnowledgeImport(env,id);await ready
    DB.db.prepare('UPDATE knowledge_import_jobs SET lease_until=0 WHERE id=?').run(id)
    globalThis.fetch=async()=>new Response('new worker result',{headers:{'content-type':'text/plain'}})
    await processKnowledgeImport(env,id)
    release(new Response('stale worker result',{headers:{'content-type':'text/plain'}}));await first
    const row=(await request('/knowledge/imports/'+id)).json
    assert.equal(row.body,'new worker result');assert.equal(row.attempts,2)
  } finally {globalThis.fetch=previous}
})

test('enqueue failure is visible and recoverable; scheduled repair dispatches stranded jobs', async () => {
  const {DB,env,request}=fixture()
  assert.equal((await request('/knowledge/imports',{url:'https://docs.python.org'})).status,503)
  const failed=await request('/knowledge/imports',{url:'https://docs.python.org'},'POST',{KNOWLEDGE_QUEUE:{async send(){throw Error('private queue credential')}}})
  assert.equal(failed.status,503);assert.ok(!failed.json.error.includes('credential'))
  const jobs=(await request('/knowledge/imports')).json;assert.equal(jobs[0].status,'failed')
  const sent=[];const extra={KNOWLEDGE_QUEUE:{async send(m){sent.push(m)}}}
  assert.equal((await request('/knowledge/imports/'+jobs[0].id+'/retry',{},'POST',extra)).status,202)
  DB.db.prepare('UPDATE knowledge_import_jobs SET updated_at=0').run()
  await recoverKnowledgeImports({...env,...extra})
  assert.equal(sent.length,2)
})

test('approval batch rollback retains draft; a stale approval cannot create an orphan source', async () => {
  const {DB,env,request}=fixture(),id='ki_4444444444444444'
  DB.db.prepare("INSERT INTO knowledge_import_jobs(id,url,status,title,body,created_at,updated_at) VALUES (?,?,'review','Draft','Pending body',1,1)").run(id,'https://docs.python.org')
  DB.db.exec("CREATE TRIGGER reject_import_revision BEFORE INSERT ON knowledge_revisions BEGIN SELECT RAISE(ABORT,'constraint rollback'); END;")
  assert.equal((await request('/knowledge/imports/'+id+'/approve',{})).status,409)
  assert.equal((await request('/knowledge/imports/'+id)).json.status,'review')
  assert.equal(DB.db.prepare('SELECT count(*) n FROM knowledge_sources').get().n,0)
  DB.db.exec("DROP TRIGGER reject_import_revision; UPDATE knowledge_import_jobs SET status='saved'")
  await assert.rejects(saveKnowledge(env,{json:async()=>({title:'Stale',body:'Different body',url:'https://docs.python.org'})},undefined,id))
  assert.equal(DB.db.prepare('SELECT count(*) n FROM knowledge_sources').get().n,0)
})

test('URL imports have their own quota and malformed queue messages are acknowledged without fetching', async () => {
  const {DB,env,request}=fixture(),extra={KNOWLEDGE_QUEUE:{async send(){}}}
  for(let i=0;i<6;i++) assert.equal((await request('/knowledge/imports',{url:'https://docs.python.org/'+i},'POST',extra)).status,202)
  assert.equal((await request('/knowledge/imports',{url:'https://docs.python.org/7'},'POST',extra)).status,429)
  assert.equal(DB.db.prepare('SELECT count(*) n FROM knowledge_import_jobs').get().n,6)
  let acks=0
  await consumeKnowledgeQueue({messages:[null,{}, {job_id:'x'}, {job_id:123}].map(body=>({body,ack(){acks++},retry(){assert.fail('invalid message retried')}}))},env)
  assert.equal(acks,4)
})

function semanticFixture() {
  const f=fixture(), vectors=new Map(), sent=[], stats={embeddingCalls:0,upserts:0,deletes:0,queries:0,lastOptions:null}
  const extra={
    AI:{async run(model,input){assert.equal(model,EMBEDDING_MODEL);stats.embeddingCalls++;return {data:input.text.map(()=>[1,...Array(1023).fill(0)])}}},
    KNOWLEDGE_QUEUE:{async send(body){sent.push(body)}},
    KNOWLEDGE_VECTORS:{
      async upsert(items){stats.upserts++;for(const v of items)vectors.set(v.id,v);return {mutationId:'fixture-upsert'}},
      async query(_values,options){stats.queries++;stats.lastOptions=options;return {matches:[...vectors.values()].map((v,i)=>({id:v.id,score:.9-i*.01})),count:vectors.size}},
      async deleteByIds(ids){stats.deletes++;for(const id of ids)vectors.delete(id);return {mutationId:'fixture-delete'}},
      async getByIds(ids){return ids.flatMap(id=>vectors.has(id)?[vectors.get(id)]:[])},
    },
  }
  return {...f,extra,vectors,sent,stats,workerEnv:{...f.env,...extra}}
}
async function enableSemantic(f) {
  const r=await f.request('/knowledge/semantic/settings',{enabled:true,confirm_cloud:true},'POST',f.extra)
  assert.equal(r.status,200)
}

test('semantic search is opt-in; source save and keyword search make no cloud call before consent', async () => {
  const f=semanticFixture()
  assert.equal((await f.request('/knowledge/semantic/status',undefined,'GET',f.extra)).json.enabled,false)
  const source=(await f.request('/knowledge/sources',{title:'Index note',body:'Database query optimization'},'POST',f.extra)).json
  assert.equal((await f.request('/knowledge/search?q=Database',undefined,'GET',f.extra)).json[0].source_id,source.id)
  assert.equal(f.stats.embeddingCalls,0);assert.equal(f.sent.length,0)
  assert.equal((await f.request('/knowledge/semantic/settings',{enabled:true},'POST',f.extra)).status,400)
  assert.equal((await f.request('/knowledge/semantic/settings',{enabled:true,confirm_cloud:true})).status,503)
  await enableSemantic(f)
  assert.equal(f.sent.length,1)
  assert.equal(await processSemanticSource(f.workerEnv,source.id),null)
  assert.equal(f.stats.embeddingCalls,1)
  assert.equal((await f.request('/knowledge/semantic/status',undefined,'GET',f.extra)).json.ready,1)
  const hits=(await f.request('/knowledge/search?q=make%20it%20faster',undefined,'GET',f.extra)).json
  assert.equal(hits[0].source_id,source.id)
  assert.equal(f.stats.lastOptions.namespace,'personal-bge-m3-v1')
  assert.ok(!JSON.stringify([...f.vectors.values()].map(v=>v.metadata)).includes('Database'))
  const calls=f.stats.embeddingCalls
  assert.deepEqual((await f.request('/knowledge/search?q=make%20it%20faster&mode=keyword',undefined,'GET',f.extra)).json,[])
  assert.equal(f.stats.embeddingCalls,calls)
})

test('current D1 revision, deletion and track boundaries reject stale or out-of-scope vector matches', async () => {
  const f=semanticFixture()
  f.DB.db.exec("INSERT INTO tracks(id,kind,name,created_at) VALUES ('a','tech','A',1),('b','tech','B',1)")
  const source=(await f.request('/knowledge/sources',{title:'Private B',body:'Only for B',track_id:'b'},'POST',f.extra)).json
  await enableSemantic(f);await processSemanticSource(f.workerEnv,source.id)
  assert.deepEqual((await f.request('/knowledge/search?q=unrelated&track_id=a',undefined,'GET',f.extra)).json,[])
  assert.deepEqual(f.stats.lastOptions.filter,{track_key:{$in:['a','_general']}})
  await f.request('/knowledge/sources/'+source.id,{title:'Version two',body:'Changed payload',base_revision:1,track_id:'b'},'PUT',f.extra)
  // The vector fixture still returns revision 1, bypassing its filter deliberately.
  assert.deepEqual((await f.request('/knowledge/search?q=unrelated',undefined,'GET',f.extra)).json,[])
  await f.request('/knowledge/sources/'+source.id,undefined,'DELETE',f.extra)
  assert.deepEqual((await f.request('/knowledge/search?q=unrelated',undefined,'GET',f.extra)).json,[])
  assert.equal(f.DB.db.prepare('SELECT count(*) n FROM knowledge_vector_jobs').get().n,1)
})

test('disabling stops query embeddings immediately and retires vectors; cleanup journal waits for late mutations', async () => {
  const f=semanticFixture();const source=(await f.request('/knowledge/sources',{title:'Source',body:'Persistent source body'},'POST',f.extra)).json
  await enableSemantic(f);await processSemanticSource(f.workerEnv,source.id)
  const calls=f.stats.embeddingCalls
  assert.equal((await f.request('/knowledge/semantic/settings',{enabled:false},'POST',f.extra)).status,200)
  await f.request('/knowledge/search?q=unrelated',undefined,'GET',f.extra)
  assert.equal(f.stats.embeddingCalls,calls)
  assert.equal(await processSemanticSource(f.workerEnv,source.id),30)
  assert.equal(f.vectors.size,0)
  assert.equal(f.DB.db.prepare('SELECT count(*) n FROM knowledge_vector_ids').get().n,1)
  f.DB.db.exec('UPDATE knowledge_vector_ids SET retired_at=1;UPDATE knowledge_vector_jobs SET next_attempt_at=0')
  assert.equal(await processSemanticSource(f.workerEnv,source.id),null)
  assert.equal(f.DB.db.prepare('SELECT count(*) n FROM knowledge_vector_ids').get().n,0)
  assert.equal((await f.request('/knowledge/sources/'+source.id)).json.body,'Persistent source body')
  assert.equal(f.stats.embeddingCalls,calls)
})

test('embedding/vector failures keep lexical retrieval available; explicit reindex forces a rebuild', async () => {
  const f=semanticFixture();const source=(await f.request('/knowledge/sources',{title:'Fallback',body:'Lexical fallback evidence'},'POST',f.extra)).json
  await enableSemantic(f)
  const good=f.extra.AI.run
  f.extra.AI.run=async()=>({data:[[NaN]]})
  for(let i=0;i<3;i++) {await processSemanticSource(f.workerEnv,source.id);f.DB.db.exec('UPDATE knowledge_vector_jobs SET next_attempt_at=0')}
  assert.equal((await f.request('/knowledge/semantic/status',undefined,'GET',f.extra)).json.failed,1)
  assert.equal((await f.request('/knowledge/search?q=Lexical',undefined,'GET',f.extra)).json[0].source_id,source.id)
  f.extra.AI.run=good
  assert.equal((await f.request('/knowledge/semantic/reindex',{},'POST',f.extra)).status,200)
  await processSemanticSource(f.workerEnv,source.id)
  f.vectors.clear() // External index recreated/restored separately.
  await f.request('/knowledge/semantic/reindex',{},'POST',f.extra)
  const calls=f.stats.embeddingCalls
  await processSemanticSource(f.workerEnv,source.id)
  assert.equal(f.stats.embeddingCalls,calls+1);assert.equal(f.vectors.size,1)
})

test('an edit while embedding cannot publish the old revision as ready', async () => {
  const f=semanticFixture();const source=(await f.request('/knowledge/sources',{title:'Before',body:'Initial body'},'POST',f.extra)).json
  await enableSemantic(f)
  const good=f.extra.AI.run;let release,started
  const ready=new Promise(resolve=>{started=resolve})
  f.extra.AI.run=()=>{started();return new Promise(resolve=>{release=resolve})}
  const old=processSemanticSource(f.workerEnv,source.id);await ready
  await f.request('/knowledge/sources/'+source.id,{title:'After',body:'Updated body',base_revision:1},'PUT',f.extra)
  release({data:[[1,...Array(1023).fill(0)]]});assert.equal(await old,10)
  assert.equal(f.stats.upserts,0)
  f.extra.AI.run=good
  f.DB.db.exec('UPDATE knowledge_vector_jobs SET next_attempt_at=0')
  assert.equal(await processSemanticSource(f.workerEnv,source.id),null)
  assert.equal([...f.vectors.keys()][0],source.id+':r2:p0')
})

test('agent local never invokes cloud embeddings even with global semantic consent and bindings', async () => {
  const f=semanticFixture()
  await f.request('/knowledge/sources',{title:'Local source',body:'Local keyword marker'},'POST',f.extra)
  await enableSemantic(f)
  const previous=globalThis.fetch
  try {
    globalThis.fetch=async()=>Response.json({choices:[{message:{content:'{"action":"answer","answer":"Local response"}'}}]})
    const r=await f.request('/brain/run',{question:'Local marker',mode:'local'},'POST',{...f.extra,LOCAL_AI_URL:'http://127.0.0.1:11434/v1/chat/completions',LOCAL_AI_MODEL:'fixture'})
    assert.equal(r.status,200);assert.equal(f.stats.embeddingCalls,0)
    assert.equal(r.json.sources.length,1)
  } finally {globalThis.fetch=previous}
})

test('semantic recovery dispatches durable jobs and independent query/index allowances bound cloud usage', async () => {
  const f=semanticFixture();const source=(await f.request('/knowledge/sources',{title:'Budget',body:'Budget keyword'},'POST',f.extra)).json
  await enableSemantic(f);f.sent.length=0
  await recoverSemantic(f.workerEnv);assert.deepEqual(f.sent,[{vector_source_id:source.id}])
  const day=Math.floor((Date.now()+420*60000)/86400000)*86400000-420*60000
  f.DB.db.prepare('INSERT INTO chat_rate_limits(bucket,requests,updated_at) VALUES (?,2000000,1)').run('embedding-chars:'+day)
  assert.equal(await processSemanticSource(f.workerEnv,source.id),30);assert.equal(f.stats.embeddingCalls,0)
  f.DB.db.prepare('INSERT INTO chat_rate_limits(bucket,requests,updated_at) VALUES (?,30,1)').run('semantic-m:'+Math.floor(Date.now()/60000))
  assert.equal((await f.request('/knowledge/search?q=Budget',undefined,'GET',f.extra)).json[0].source_id,source.id)
  assert.equal(f.stats.embeddingCalls,0)
})

test('accepted vector writes remain queued until read-back visibility, without embedding the same revision twice', async () => {
  const f=semanticFixture(), source=(await f.request('/knowledge/sources',{title:'Visibility',body:'Delayed vector visibility'},'POST',f.extra)).json
  await enableSemantic(f)
  const query=f.extra.KNOWLEDGE_VECTORS.query
  f.extra.KNOWLEDGE_VECTORS.query=async()=>({matches:[],count:0})
  assert.equal(await processSemanticSource(f.workerEnv,source.id),10)
  assert.equal((await f.request('/knowledge/semantic/status',undefined,'GET',f.extra)).json.ready,0)
  const calls=f.stats.embeddingCalls
  f.DB.db.exec('UPDATE knowledge_vector_jobs SET next_attempt_at=0')
  f.extra.KNOWLEDGE_VECTORS.query=query
  assert.equal(await processSemanticSource(f.workerEnv,source.id),null)
  assert.equal(f.stats.embeddingCalls,calls)
  assert.equal((await f.request('/knowledge/semantic/status',undefined,'GET',f.extra)).json.ready,1)
})

test('an early queue retry is delayed rather than acknowledged while work is still pending', async () => {
  const f=semanticFixture(),source=(await f.request('/knowledge/sources',{title:'Early retry',body:'Retain pending work'},'POST',f.extra)).json
  await enableSemantic(f)
  f.DB.db.prepare('UPDATE knowledge_vector_jobs SET next_attempt_at=?').run(Date.now()+30000)
  const delay=await processSemanticSource(f.workerEnv,source.id)
  assert.ok(delay>=29 && delay<=30)
  assert.equal(f.stats.embeddingCalls,0)
})

test('enabling dispatches all initial sources beyond the cron batch, without requeuing empty tombstones', async () => {
  const f=semanticFixture()
  for(let i=0;i<12;i++) await f.request('/knowledge/sources',{title:'Bulk '+i,body:'Distinct bulk body '+i},'POST',f.extra)
  f.DB.db.exec("INSERT INTO knowledge_vector_jobs(source_id,state,updated_at) VALUES ('ks_0000000000000000','ready',0)")
  await enableSemantic(f)
  assert.equal(f.sent.length,12)
  assert.equal(f.DB.db.prepare("SELECT state FROM knowledge_vector_jobs WHERE source_id='ks_0000000000000000'").get().state,'ready')
})

test('deleting during a vector write cannot restore the source probe; completed cleanup drops the tombstone', async () => {
  const f=semanticFixture(),source=(await f.request('/knowledge/sources',{title:'Erase',body:'Delete this semantic source'},'POST',f.extra)).json
  await enableSemantic(f)
  let release,started;const ready=new Promise(resolve=>{started=resolve})
  const upsert=f.extra.KNOWLEDGE_VECTORS.upsert
  f.extra.KNOWLEDGE_VECTORS.upsert=async(items)=>{started();await new Promise(resolve=>{release=resolve});return upsert(items)}
  const processing=processSemanticSource(f.workerEnv,source.id);await ready
  await f.request('/knowledge/sources/'+source.id,undefined,'DELETE',f.extra)
  release();await processing
  assert.equal(f.DB.db.prepare('SELECT probe_vector FROM knowledge_vector_jobs WHERE source_id=?').get(source.id).probe_vector,null)
  assert.equal((await f.request('/knowledge/sources/'+source.id)).status,404)
  f.DB.db.exec('UPDATE knowledge_vector_ids SET retired_at=1;UPDATE knowledge_vector_jobs SET next_attempt_at=0')
  await processSemanticSource(f.workerEnv,source.id)
  assert.equal(f.DB.db.prepare('SELECT count(*) n FROM knowledge_vector_ids').get().n,0)
  assert.equal(f.DB.db.prepare('SELECT count(*) n FROM knowledge_vector_jobs').get().n,0)
})

test('retrying failed work preserves ready sources and does not re-embed healthy documents', async () => {
  const f=semanticFixture(),a=(await f.request('/knowledge/sources',{title:'Healthy',body:'Already indexed body'},'POST',f.extra)).json
  await enableSemantic(f);await processSemanticSource(f.workerEnv,a.id)
  const b=(await f.request('/knowledge/sources',{title:'Failed',body:'Needs a retry'},'POST',f.extra)).json
  const good=f.extra.AI.run;f.extra.AI.run=async()=>({data:[]})
  for(let i=0;i<3;i++){await processSemanticSource(f.workerEnv,b.id);f.DB.db.exec('UPDATE knowledge_vector_jobs SET next_attempt_at=0')}
  f.extra.AI.run=good;f.sent.length=0
  assert.equal((await f.request('/knowledge/semantic/retry',{},'POST',f.extra)).status,200)
  assert.deepEqual(f.sent,[{vector_source_id:b.id}])
  assert.equal(f.DB.db.prepare('SELECT visible_revision FROM knowledge_vector_jobs WHERE source_id=?').get(a.id).visible_revision,1)
  const calls=f.stats.embeddingCalls;await processSemanticSource(f.workerEnv,b.id)
  assert.equal(f.stats.embeddingCalls,calls+1)
})


test('D1 quota circuit expires, distinguishes real errors, and does not cross database bindings', () => {
  const env = { DB: {} }, other = { DB: {} }, now = Date.UTC(2026, 11, 6, 0, 0)
  assert.equal(pressure.isD1QuotaError(new Error("D1_ERROR: Your account has exceeded D1's free tier daily row write limit.")), true)
  assert.equal(pressure.isD1QuotaError(new Error('wrapped', { cause: new Error('D1 quota exceeded') })), true)
  assert.equal(pressure.isD1QuotaError(new Error('D1_ERROR: no such table: lessons')), false)
  assert.equal(pressure.isD1QuotaError(new Error('7500 internal server error')), false)
  pressure.noteD1Quota(env, now)
  assert.equal(pressure.storageState(env, now + 1000).retry_after, 59)
  assert.equal(pressure.storageState(env, now + 60000).quota_cooldown, false)
  assert.equal(pressure.storageState(other, now).quota_cooldown, false)
  assert.equal(pressure.quotaRetrySeconds(now), 3600)
  assert.equal(pressure.quotaRetrySeconds(now + 86400000 - 10000), 60)
})

test('application returns quota 503 without replay, then circuit bypasses D1 while health/status work', async () => {
  let calls = 0
  const env = { APP_TOKEN: 'test', DB: { prepare() { calls++; throw new Error("Your account has exceeded D1's free tier daily row read limit.") } } }
  const req = (path, method='GET') => application.request('http://test/api' + path, { method, headers: { Authorization: 'Bearer test' } }, env)
  const first = await req('/tracks')
  assert.equal(first.status, 503); assert.equal(first.headers.get('retry-after'), '60')
  assert.equal((await first.json()).code, 'D1_QUOTA_EXCEEDED')
  assert.equal((await req('/tracks', 'POST')).status, 503)
  assert.equal(calls, 1)
  assert.equal((await req('/health')).status, 200)
  assert.equal((await req('/storage/status')).status, 200)
  assert.equal(calls, 1)
})

test('operator read-only and background pause avoid D1 writes and preserve queued work', async () => {
  const f = fixture()
  const env = { ...f.env, APP_TOKEN: 'test', D1_WRITE_MODE: 'read-only' }
  const read = await application.request('http://test/api/tracks', { headers: { Authorization: 'Bearer test' } }, env)
  assert.equal(read.status, 200)
  const write = await application.request('http://test/api/tracks', { method:'POST', headers: { Authorization: 'Bearer test' } }, env)
  assert.equal(write.status, 503); assert.equal((await write.json()).code, 'D1_WRITES_PAUSED')
  let calls = 0; const delays = []
  const failing = { DB: { prepare() { calls++; throw new Error('D1 quota exceeded') } } }
  const message = () => ({ body: { job_id: 'ki_0123456789abcdef' }, ack() { assert.fail('must preserve job') }, retry(o) { delays.push(o.delaySeconds) } })
  await consumeKnowledgeQueue({ messages: [message(), message()] }, failing)
  assert.equal(calls, 1); assert.equal(delays.length, 2); assert.ok(delays.every(d => d >= 60 && d <= 3600))
  calls = 0
  await consumeKnowledgeQueue({ messages: [message()] }, { ...failing, D1_BACKGROUND_PAUSED: 'true' })
  assert.equal(calls, 0)
})


test('identical progress saves perform no additional writes and real advances still persist', async () => {
  const f = graphFixture()
  f.DB.db.exec("UPDATE learn_lessons SET steps=5; UPDATE lessons SET id='checkpoint' WHERE id='ai-eng/check'")
  const send = async (path, body) => {
    const r = await application.request('http://test/api'+path, {method:'PUT', headers:{Authorization:'Bearer test','Content-Type':'application/json'},body:JSON.stringify(body)}, {...f.env,APP_TOKEN:'test'})
    assert.equal(r.status,200,await r.text())
  }
  await send('/learn/ai-eng/lab/progress',{step:3,done:true,checked:[1],quiz_score:80})
  await send('/lessons/checkpoint/progress',{status:'mastered'})
  const before = f.DB.db.prepare('SELECT total_changes() n').get().n
  const timestamp = f.DB.db.prepare("SELECT mastered_at FROM lesson_progress WHERE lesson_id='checkpoint'").get().mastered_at
  for(let i=0;i<20;i++) {
    await send('/learn/ai-eng/lab/progress',{step:1,done:true,checked:[1],quiz_score:80})
    await send('/lessons/checkpoint/progress',{status:'mastered'})
  }
  assert.equal(f.DB.db.prepare('SELECT total_changes() n').get().n,before)
  assert.equal(f.DB.db.prepare("SELECT mastered_at FROM lesson_progress WHERE lesson_id='checkpoint'").get().mastered_at,timestamp)
  await send('/learn/ai-eng/lab/progress',{step:4})
  assert.equal(f.DB.db.prepare("SELECT step FROM learn_progress WHERE lesson_id='ai-eng/lab'").get().step,4)
  assert.equal(f.DB.db.prepare('SELECT total_changes() n').get().n,before+1)
})

test('completed semantic settings repeats do not requeue or write; unfinished transitions can resume', async () => {
  const f=semanticFixture()
  await f.request('/knowledge/sources',{title:'Stable',body:'Stable evidence'},'POST',f.extra)
  await enableSemantic(f)
  const before=f.DB.db.prepare('SELECT total_changes() n').get().n, sent=f.sent.length
  for(let i=0;i<20;i++) await enableSemantic(f)
  assert.equal(f.DB.db.prepare('SELECT total_changes() n').get().n,before)
  assert.equal(f.sent.length,sent)
  f.DB.db.exec("DELETE FROM settings WHERE key='knowledge_semantic_applied'")
  await enableSemantic(f)
  assert.equal(f.DB.db.prepare("SELECT value FROM settings WHERE key='knowledge_semantic_applied'").get().value,'true')
  assert.ok(f.sent.length>sent)
})


test('exhausted embedding budget rejects before AI without incrementing its counter', async () => {
  const f=semanticFixture()
  await enableSemantic(f)
  const source=(await f.request('/knowledge/sources',{title:'Budget guard',body:'Evidence to index'},'POST',f.extra)).json
  const { dayStart } = await import('../worker/util.ts')
  const key=`embedding-chars:${dayStart(f.workerEnv)}`
  f.DB.db.prepare('INSERT INTO chat_rate_limits(bucket,requests,updated_at) VALUES (?,2000000,1)').run(key)
  const calls=f.stats.embeddingCalls
  assert.equal(await processSemanticSource(f.workerEnv,source.id),30)
  assert.equal(f.stats.embeddingCalls,calls)
  assert.deepEqual({...f.DB.db.prepare('SELECT requests,updated_at FROM chat_rate_limits WHERE bucket=?').get(key)},{requests:2000000,updated_at:1})
})


test('D1 analytics thresholds and missing configuration never imply available quota', async () => {
  assert.equal(usageLevel(0,79000,5000000,100000),'normal')
  assert.equal(usageLevel(0,80000,5000000,100000),'warning')
  assert.equal(usageLevel(4750000,0,5000000,100000),'critical')
  assert.equal(usageLevel(0,140129,5000000,100000),'exceeded')
  const r=await d1Usage({DB:{prepare(){assert.fail('analytics must not query D1')}}})
  assert.equal(r.status,'unconfigured');assert.equal(r.writes,null);assert.equal(r.level,'unknown')
})

test('D1 account analytics deduplicates calls, retains stale warning and resets unknown across UTC day', async () => {
  const original=globalThis.fetch;let calls=0
  const env={DB:{prepare(){assert.fail('must not use D1')}},CF_ACCOUNT_ID:'account',CF_D1_ANALYTICS_TOKEN:'operator-secret'}
  const now=Date.UTC(2026,11,5,12)
  try{
    globalThis.fetch=async(url,init)=>{calls++;assert.equal(url,'https://api.cloudflare.com/client/v4/graphql');assert.equal(init.headers.Authorization,'Bearer operator-secret');assert.ok(!JSON.parse(init.body).query.includes('databaseId'));return Response.json({data:{viewer:{accounts:[{d1AnalyticsAdaptiveGroups:[{sum:{rowsRead:10,rowsWritten:80000}},{sum:{rowsRead:20,rowsWritten:15100}}]}]}}})}
    const results=await Promise.all([d1Usage(env,now),d1Usage(env,now)])
    assert.equal(calls,1);assert.equal(results[0].writes,95100);assert.equal(results[0].reads,30);assert.equal(results[0].level,'critical')
    await d1Usage(env,now+500000);assert.equal(calls,1)
    globalThis.fetch=()=>{calls++;throw Error('permission denied private provider detail')}
    const stale=await d1Usage(env,now+601000);assert.equal(stale.stale,true);assert.equal(stale.level,'critical');assert.equal(stale.status,'unavailable')
    assert.ok(!JSON.stringify(stale).includes('secret'));assert.ok(!JSON.stringify(stale).includes('permission'))
    const tomorrow=await d1Usage(env,now+86400000);assert.equal(tomorrow.writes,null);assert.equal(tomorrow.level,'unknown');assert.equal(tomorrow.day,'2026-12-06')
  }finally{globalThis.fetch=original}
})

test('scheduled D1 alerts log only rising account-wide threshold levels per warm Worker isolate/day', () => {
  const db = {}
  const usage = (day, level, status = 'ok') => ({ status, day, checked_at: 1, stale: status !== 'ok', reads: 0, writes: 80_000,
    read_limit: 5_000_000, write_limit: 100_000, level, reset_at: day + 'T00:00:00.000Z' })
  assert.equal(shouldLogD1UsageAlert(db, usage('2026-12-06', 'warning')), true)
  assert.equal(shouldLogD1UsageAlert(db, usage('2026-12-06', 'warning')), false)
  assert.equal(shouldLogD1UsageAlert(db, usage('2026-12-06', 'critical')), true)
  assert.equal(shouldLogD1UsageAlert(db, usage('2026-12-06', 'warning')), false)
  assert.equal(shouldLogD1UsageAlert(db, usage('2026-12-06', 'exceeded', 'unavailable')), false)
  assert.equal(shouldLogD1UsageAlert(db, usage('2026-12-07', 'warning')), true)
})

test('scheduled worker reads account analytics and logs a threshold without touching D1', async () => {
  const originalFetch = globalThis.fetch, originalWarn = console.warn
  const db = { prepare() { assert.fail('usage alerts and paused recovery must not write/query D1') } }
  const env = { DB: db, CF_ACCOUNT_ID: 'account', CF_D1_ANALYTICS_TOKEN: 'secret-test-token', D1_BACKGROUND_PAUSED: 'true' }
  let calls = 0, task
  const warnings = []
  try {
    globalThis.fetch = async (url, init) => {
      calls++; assert.equal(url, 'https://api.cloudflare.com/client/v4/graphql')
      assert.equal(init.headers.Authorization, 'Bearer secret-test-token')
      return Response.json({ data: { viewer: { accounts: [{ d1AnalyticsAdaptiveGroups: [{ sum: { rowsRead: 10, rowsWritten: 80_000 } }] }] } } })
    }
    console.warn = (...args) => warnings.push(args)
    worker.scheduled({ cron: '*/5 * * * *' }, env, { waitUntil(promise) { task = promise } })
    await task
    assert.equal(calls, 1)
    assert.equal(warnings.length, 1)
    assert.equal(warnings[0][0], 'd1_usage_threshold')
    assert.equal(warnings[0][1].level, 'warning')
    assert.equal(warnings[0][1].dedupe_scope, 'worker-isolate')
    worker.scheduled({ cron: '*/5 * * * *' }, env, { waitUntil(promise) { task = promise } })
    await task
    assert.equal(calls, 1)
    assert.equal(warnings.length, 1)
  } finally { globalThis.fetch = originalFetch; console.warn = originalWarn }
})

test('authenticated usage status stays readable without D1 during a quota circuit', async () => {
  const env={APP_TOKEN:'test',DB:{prepare(){throw Error('D1 quota exceeded')}}}
  const request=path=>application.request('http://test/api'+path,{headers:{Authorization:'Bearer test'}},env)
  assert.equal((await request('/tracks')).status,503)
  const response=await request('/storage/usage');assert.equal(response.status,200);assert.equal((await response.json()).status,'unconfigured')
  assert.equal((await application.request('http://test/api/storage/usage',{},env)).status,401)
})


function assessmentFixture() {
  const f=fixture()
  f.DB.db.exec(`INSERT INTO tracks(id,kind,name,created_at) VALUES ('scope-test','tech','Scope',1);
    INSERT INTO chapters(id,track_id,position,title) VALUES ('chapter','scope-test',1,'Prerequisites');
    INSERT INTO lessons(id,chapter_id,track_id,position,title) VALUES ('prerequisite','chapter','scope-test',1,'Read first');`)
  const rows=[]
  for(let i=1;i<=6;i++){
    const q={id:'s_'+String(i).padStart(16,'0'),domain:i<=3?'a':'b',type:'single',difficulty:1}
    rows.push(q)
    f.DB.db.prepare('INSERT INTO questions(id,track_id,domain,type,stem,options,answer,created_at,difficulty) VALUES (?,?,?,?,?,?,?,?,?)').run(q.id,'scope-test',q.domain,q.type,'Original '+i,'["yes","no"]','0',1,1)
  }
  const scope={id:'scope-test:gate',track_id:'scope-test',title:'Gate',stage:'B1',kind:'stage',lesson_id:'gate',optional:false,minutes:15,pass_pct:70,targets:{a:2,b:2},domain_pass_pct:{b:70},required_lessons:['prerequisite'],questions:rows}
  const master=()=>f.DB.db.exec("INSERT INTO lesson_progress(lesson_id,status,updated_at) VALUES ('prerequisite','mastered',1) ON CONFLICT(lesson_id) DO UPDATE SET status='mastered'")
  return {...f,scope,rows,master}
}

test('scoped selection rejects unfinished lessons and shortages without future-question fallback or writes',async()=>{
  const f=assessmentFixture()
  await assert.rejects(chooseScopedQuestions(f.env,'scope-test',f.scope.id,f.scope),e=>e.status===409)
  f.master()
  const narrow={...f.scope,questions:f.rows.filter(q=>q.domain==='a'||q.id.endsWith('4'))}
  await assert.rejects(chooseScopedQuestions(f.env,'scope-test',narrow.id,narrow),e=>e.status===422)
  assert.equal(f.DB.db.prepare('SELECT count(*) n FROM exams').get().n,0)
  assert.equal(assessAvailability(f.scope,{questions:f.rows,lessons:new Map()}).unpublished_lessons.length,1)
  const picked=await chooseScopedQuestions(f.env,'scope-test',f.scope.id,f.scope)
  assert.equal(new Set(picked.question_ids).size,4)
  assert.equal(picked.selected_questions.filter(q=>q.domain==='a').length,2)
  await assert.rejects(chooseScopedQuestions(f.env,'another-track',f.scope.id,f.scope),e=>e.status===404)
})

test('scoped exams freeze question versions, hide answers and ignore client count/domain overrides',async()=>{
  const f=assessmentFixture();f.master();assessmentScopes.push(f.scope)
  try{
    const {id}=await createExam(f.env,{track_id:'scope-test',scope_id:f.scope.id,count:50,domain:'future',mode:'short'})
    const before=await getExam(f.env,id)
    assert.equal(before.mode,'long');assert.equal(before.questions.length,4);assert.equal(before.time_limit_s,900)
    assert.ok(before.questions.every(q=>!('answer'in q)));assert.ok(!('question_snapshots'in before.scope))
    f.DB.db.exec("UPDATE questions SET stem='Changed after exam',answer='1',active=0")
    const during=await getExam(f.env,id);assert.ok(during.questions.every(q=>q.stem.startsWith('Original')))
    for(const q of during.questions)await saveAnswer(f.env,id,q.id,{response:0})
    const done=await submitExam(f.env,id);assert.equal(done.score,4);assert.equal(done.result.passed,true)
    assert.ok(done.questions.every(q=>q.answer===0))
  }finally{assessmentScopes.pop()}
})

test('unscoped long and short exams freeze grading payloads without publishing a scope',async()=>{
  const f=assessmentFixture()
  const {id:long}=await createExam(f.env,{track_id:'scope-test',mode:'long',count:5})
  const {id:short}=await createExam(f.env,{track_id:'scope-test',mode:'short',count:3})
  const row=f.DB.db.prepare('SELECT scope_json,question_snapshot_json FROM exams WHERE id=?').get(long)
  assert.equal(row.scope_json,null) // the previous Worker would render no public scope
  assert.ok(row.question_snapshot_json)
  assert.equal(f.DB.db.prepare("SELECT json_extract(scope_json,'$.stage') stage FROM exams WHERE id=?").get(long).stage,null)
  const before=await getExam(f.env,long)
  assert.equal(before.scope,null)
  assert.ok(before.questions.length>0)
  assert.ok(before.questions.every(q=>!('answer' in q)&&!('explanation' in q)))
  f.DB.db.exec(`UPDATE questions SET stem='Changed',options='["no","yes"]',answer='1',explanation='new answer',active=0`)
  const during=await getExam(f.env,long)
  assert.deepEqual(during.questions,before.questions)
  for (const q of during.questions) await saveAnswer(f.env,long,q.id,{response:0})
  const done=await submitExam(f.env,long)
  assert.equal(done.scope,null)
  assert.equal(done.score,before.questions.length)
  assert.ok(done.questions.every(q=>q.answer===0&&q.options[0]==='yes'))
  const quick=await getExam(f.env,short)
  assert.equal(quick.scope,null)
  assert.ok(quick.questions.every(q=>!('answer' in q)))
  const checked=await checkAnswer(f.env,short,quick.questions[0].id,0)
  assert.equal(checked.correct,true);assert.equal(checked.answer,0)
  const afterCheck=await getExam(f.env,short)
  assert.equal(afterCheck.questions[0].answer,0)
  assert.ok(afterCheck.questions.slice(1).every(q=>!('answer' in q)))
  f.DB.db.exec('UPDATE questions SET active=1')
  const {id:later}=await createExam(f.env,{track_id:'scope-test',mode:'short',count:3})
  const newView=await getExam(f.env,later)
  assert.ok(newView.questions.every(q=>q.stem==='Changed'&&q.options[0]==='no'))
  assert.ok(newView.questions.every(q=>!('answer' in q)))
  const newGrade=await checkAnswer(f.env,later,newView.questions[0].id,1)
  assert.equal(newGrade.correct,true);assert.equal(newGrade.answer,1)
})

test('unscoped writing retries freeze rubric; legacy exams retain fallback until source versions migrate',async()=>{
  const f=assessmentFixture()
  f.DB.db.prepare("INSERT INTO questions(id,track_id,domain,type,stem,answer,created_at) VALUES ('essay','scope-test','writing','essay','original essay','old rubric',1)").run()
  const {id:retry}=await createExam(f.env,{track_id:'scope-test',retry_question_id:'essay'})
  f.DB.db.exec("UPDATE questions SET stem='New essay',answer='new rubric' WHERE id='essay'")
  const retryView=await getExam(f.env,retry)
  assert.equal(retryView.scope,null);assert.equal(retryView.questions[0].stem,'original essay')
  assert.ok(!('answer' in retryView.questions[0]))
  const stored=f.DB.db.prepare('SELECT scope_json,question_snapshot_json FROM exams WHERE id=?').get(retry)
  assert.equal(stored.scope_json,null)
  const frozen=JSON.parse(stored.question_snapshot_json)
  assert.equal(frozen.question_snapshots[0].answer,'old rubric')
  const qid=f.rows[0].id
  f.DB.db.prepare("INSERT INTO exams(id,track_id,mode,title,question_ids,started_at) VALUES ('legacy','scope-test','short','Old',?,?)").run(JSON.stringify([qid]),Date.now())
  f.DB.db.prepare("UPDATE questions SET stem='Legacy current version' WHERE id=?").run(qid)
  const legacy=await getExam(f.env,'legacy')
  assert.equal(legacy.scope,null);assert.equal(legacy.questions[0].stem,'Legacy current version')
})

test('a corrupt new question snapshot fails closed before rendering or writing an answer',async()=>{
  const f=assessmentFixture()
  const {id}=await createExam(f.env,{track_id:'scope-test',mode:'short',count:3})
  const before=await getExam(f.env,id)
  const original=JSON.parse(f.DB.db.prepare('SELECT question_snapshot_json FROM exams WHERE id=?').get(id).question_snapshot_json)
  const malformed=[
    {...original,question_snapshots:[]},
    {...original,kind:'unknown'},
    {...original,question_snapshots:original.question_snapshots.map((q,i)=>i===0?{...q,answer:undefined}:q)},
  ]
  for (const value of malformed) {
    f.DB.db.prepare('UPDATE exams SET question_snapshot_json=? WHERE id=?').run(JSON.stringify(value),id)
    await assert.rejects(getExam(f.env,id),e=>e.status===500)
    await assert.rejects(saveAnswer(f.env,id,before.questions[0].id,{response:0}),e=>e.status===500)
    await assert.rejects(submitExam(f.env,id),e=>e.status===500)
    assert.equal(f.DB.db.prepare('SELECT count(*) n FROM exam_answers').get().n,0)
  }
  f.DB.db.prepare('UPDATE exams SET question_snapshot_json=?,scope_json=? WHERE id=?').run(JSON.stringify(original),JSON.stringify(original),id)
  await assert.rejects(getExam(f.env,id),e=>e.status===500)
})

test('additive exam snapshot migration preserves populated legacy and scoped records',()=>{
  const db=new DatabaseSync(':memory:')
  db.exec('PRAGMA foreign_keys=ON')
  const migration='0029_unscoped_exam_snapshot.sql'
  const files=readdirSync(new URL('../migrations/',import.meta.url)).filter(x=>x.endsWith('.sql')).sort()
  for(const f of files.filter(f=>f<migration))db.exec(readFileSync(new URL('../migrations/'+f,import.meta.url),'utf8'))
  db.exec(`INSERT INTO tracks(id,kind,name,created_at) VALUES ('migration','tech','Migration',1);
    INSERT INTO questions(id,track_id,domain,type,stem,answer,created_at) VALUES ('old','migration','a','single','Old','0',1);
    INSERT INTO exams(id,track_id,mode,title,question_ids,started_at,scope_json) VALUES
      ('legacy','migration','short','Legacy','["old"]',1,NULL),
      ('scoped','migration','long','Scoped','["old"]',1,'{"version":1,"kind":"stage","stage":"B1"}');
    INSERT INTO exam_answers(exam_id,question_id,response,score) VALUES ('legacy','old','0',1),('scoped','old','0',1);`)
  const oldColumns=db.prepare('PRAGMA table_info(exams)').all().map(r=>r.name).join(',')
  const before=db.prepare('SELECT '+oldColumns+' FROM exams ORDER BY id').all()
  const answers=db.prepare('SELECT * FROM exam_answers ORDER BY exam_id').all()
  db.exec(readFileSync(new URL('../migrations/'+migration,import.meta.url),'utf8'))
  assert.deepEqual(db.prepare('SELECT '+oldColumns+' FROM exams ORDER BY id').all(),before)
  assert.deepEqual(db.prepare('SELECT * FROM exam_answers ORDER BY exam_id').all(),answers)
  assert.ok(db.prepare('SELECT question_snapshot_json FROM exams').all().every(r=>r.question_snapshot_json===null))
  assert.deepEqual(db.prepare('PRAGMA foreign_key_check').all(),[])
  db.close()
})

test('authorized export and restore preserve the private unscoped snapshot and legacy public shape',async()=>{
  const f=assessmentFixture()
  const {id}=await createExam(f.env,{track_id:'scope-test',mode:'long',count:5})
  f.DB.db.exec(`UPDATE questions SET answer='1',options='["no","yes"]'`)
  const call=(DB,path,body,token='fixture-token')=>application.request('http://test/api'+path,{
    method:body===undefined?'GET':'POST',
    headers:{authorization:'Bearer '+token,'content-type':'application/json'},
    ...(body===undefined?{}:{body:JSON.stringify(body)}),
  },{...f.env,DB,APP_TOKEN:'fixture-token'})
  assert.equal((await call(f.DB,'/export',undefined,'wrong')).status,401)
  const response=await call(f.DB,'/export')
  assert.equal(response.status,200)
  const backup=await response.json()
  const row=backup.tables.exams.find(e=>e.id===id)
  assert.equal(row.scope_json,null);assert.ok(row.question_snapshot_json)
  const restored=fixture()
  assert.equal((await call(restored.DB,'/import',backup)).status,200)
  const before=await getExam(restored.env,id)
  assert.equal(before.scope,null)
  assert.ok(before.questions.every(q=>q.options[0]==='yes'&&!('answer' in q)))
  for(const q of before.questions) await saveAnswer(restored.env,id,q.id,{response:0})
  assert.equal((await submitExam(restored.env,id)).score,before.questions.length)
  assert.deepEqual(restored.DB.db.prepare('PRAGMA foreign_key_check').all(),[])
})

test('oversized unscoped question snapshots are rejected before writing exams',async()=>{
  const f=assessmentFixture()
  f.DB.db.prepare('UPDATE questions SET explanation=?').run('x'.repeat(600_000))
  await assert.rejects(createExam(f.env,{track_id:'scope-test',mode:'short',count:3}),e=>e.status===413)
  assert.equal(f.DB.db.prepare('SELECT count(*) n FROM exams').get().n,0)
})

test('domain checkpoint exams apply count, time, pass threshold, and never fall back outside the selected domain',async()=>{
  const f=assessmentFixture()
  f.DB.db.prepare('UPDATE tracks SET exam=? WHERE id=?').run(JSON.stringify({title:'System Design exam',questions:30,minutes:45,pass_pct:70,domains:[{id:'a',name:'Foundations',weight:1},{id:'b',name:'Scaling',weight:1}]}),'scope-test')
  for(let i=1;i<=12;i++){
    const id='s_a'+String(i).padStart(14,'0')
    f.DB.db.prepare('INSERT INTO questions(id,track_id,domain,type,stem,options,answer,created_at,difficulty) VALUES (?,?,?,?,?,?,?,?,?)').run(id,'scope-test','a','single','Checkpoint A '+i,'["yes","no"]','0',2,1)
  }
  const {id}=await createExam(f.env,{track_id:'scope-test',mode:'long',count:10,domain:'a',time_limit_s:600,pass_pct:80})
  const exam=await getExam(f.env,id)
  assert.equal(exam.title,'Checkpoint: Foundations')
  assert.equal(exam.questions.length,10)
  assert.ok(exam.questions.every(q=>q.domain==='a'))
  assert.equal(exam.time_limit_s,600)
  assert.equal(exam.pass_pct,80)
  for(const [i,q] of exam.questions.entries()) await saveAnswer(f.env,id,q.id,{response:i<8?0:1})
  const passed=await submitExam(f.env,id)
  assert.equal(passed.score,8);assert.equal(passed.max_score,10);assert.equal(passed.result.passed,true)
  const second=await createExam(f.env,{track_id:'scope-test',mode:'long',count:10,domain:'a',time_limit_s:600,pass_pct:80})
  const retake=await getExam(f.env,second.id)
  for(const [i,q] of retake.questions.entries()) await saveAnswer(f.env,second.id,q.id,{response:i<7?0:1})
  const failed=await submitExam(f.env,second.id)
  assert.equal(failed.score,7);assert.equal(failed.max_score,10);assert.equal(failed.result.passed,false)
})

test('scoped per-domain pass condition cannot be bypassed by a high overall score',async()=>{
  const f=assessmentFixture();f.master();const scope={...f.scope,targets:{a:3,b:1}};assessmentScopes.push(scope)
  try{
    const {id}=await createExam(f.env,{track_id:'scope-test',scope_id:scope.id})
    const exam=await getExam(f.env,id)
    for(const q of exam.questions)await saveAnswer(f.env,id,q.id,{response:q.domain==='a'?0:1})
    const done=await submitExam(f.env,id);assert.equal(done.result.pct,75);assert.equal(done.result.passed,false)
  }finally{assessmentScopes.pop()}
})

test('month scores exclude old, future-stage and unscoped mocks; absent measurements stay null',async()=>{
  const f=graphFixture();const start=Date.now()-3600000
  f.DB.db.prepare("INSERT INTO settings(key,value) VALUES ('month_start:ai-eng',?)").run(String(start))
  f.DB.db.prepare('INSERT INTO track_plans(track_id,data) VALUES (?,?)').run('ai-eng',JSON.stringify({title:'Month',targets:{words:10,mastered:5,lessons:2,quiz_pct:70,mock_pct:70,active_days:10}}))
  const add=(id,submitted,stage,score)=>f.DB.db.prepare('INSERT INTO exams(id,track_id,mode,title,question_ids,pass_pct,started_at,submitted_at,score,max_score,scope_json) VALUES (?,? ,?,?,?,?,?,?,?,?,?)').run(id,'ai-eng','long','Mock','[]',70,submitted-1000,submitted,score,10,stage?JSON.stringify({stage}):null)
  add('old',start-86400000,'B1',10);add('future',Date.now(),'B2',10);add('current',Date.now(),'B1',4);add('broad',Date.now(),null,10)
  const r=await application.request('http://test/api/tracks/ai-eng/month',{headers:{Authorization:'Bearer test'}},{...f.env,APP_TOKEN:'test'})
  assert.equal(r.status,200);const report=await r.json();assert.equal(report.assessment_stage,'B1');assert.equal(report.mock.count,1);assert.equal(report.mock.best,40)
  assert.equal(report.metrics.find(m=>m.key==='quiz_pct').actual,null)
  const b2=await application.request('http://test/api/tracks/ai-eng/month?stage=B2',{headers:{Authorization:'Bearer test'}},{...f.env,APP_TOKEN:'test'})
  assert.equal((await b2.json()).mock.best,100)
})

test('pasted card CSV is previewed as cards and rejects a row with no back',async()=>{
  const f=fixture()
  const request=async(content)=>{
    const res=await application.request('http://test/api/uploads/preview',{method:'POST',headers:{Authorization:'Bearer test','content-type':'application/json'},body:JSON.stringify({content,kind:'auto'})},{...f.env,APP_TOKEN:'test'})
    assert.equal(res.status,200)
    return res.json()
  }
  const invalid=await request('front,back\nQA audit question,')
  assert.equal(invalid.kind,'cards');assert.equal(invalid.format,'csv');assert.equal(invalid.valid,0)
  assert.ok(invalid.errors.some(x=>x.includes('front và back')))
  const valid=await request('front,back\nQA audit question,QA answer')
  assert.equal(valid.kind,'cards');assert.equal(valid.valid,1)
  const prose=await request('This is a short paragraph about learning.\n\nIt has no card header.')
  assert.equal(prose.kind,'article')
})

test('contextual vocabulary lookup stays a draft until the learner saves it',async()=>{
  const f=fixture()
  f.DB.db.exec("INSERT INTO tracks(id,kind,name,lang,created_at) VALUES ('en','language','IELTS','en-US',1)")
  let calls=0
  const env={...f.env,APP_TOKEN:'test',AI_PROVIDERS:'workers',AI:{async run(_model,payload){
    calls++;assert.ok(payload.messages.some(m=>m.content.includes('IELTS Writing Task 2')))
    return {response:JSON.stringify({back:'tăng đáng kể',reading:'/sɪɡˈnɪfɪkənt/',example:'A significant increase occurred. (Có sự gia tăng đáng kể.)',context_note:'Dùng cho biến động có độ lớn đáng kể.',common_mistake:'very significant increase → a significant increase',collocations:['significant increase','significant change']})}
  }}}
  const post=async(path,body)=>{
    const res=await application.request('http://test/api'+path,{method:'POST',headers:{Authorization:'Bearer test','content-type':'application/json'},body:JSON.stringify(body)},env)
    return {status:res.status,json:await res.json()}
  }
  const lookup=await post('/words/lookup',{track_id:'en',term:'significant',context:'writing2'})
  assert.equal(lookup.status,200);assert.equal(lookup.json.existing,null);assert.equal(calls,1)
  assert.equal(f.DB.db.prepare('SELECT count(*) AS n FROM cards').get().n,0)
  const saved=await post('/words',{track_id:'en',front:lookup.json.front,back:lookup.json.back,reading:lookup.json.reading,example:lookup.json.example,extra:lookup.json.extra})
  assert.equal(saved.status,200)
  assert.ok(JSON.parse(f.DB.db.prepare('SELECT extra FROM cards WHERE id=?').get(saved.json.id).extra).collocations.includes('significant increase'))
  const again=await post('/words/lookup',{track_id:'en',term:'significant',context:'writing2'})
  assert.equal(again.json.existing.id,saved.json.id)
})

test('vocabulary lookup supports German, French and Mandarin course contexts',async()=>{
  const f=fixture()
  f.DB.db.exec(`INSERT INTO tracks(id,kind,name,lang,created_at) VALUES
    ('de','language','Goethe A2','de-DE',1),('fr','language','Français B2','fr-FR',1),('zh','language','HSK 2','zh-CN',1)`)
  let prompt=''
  const env={...f.env,APP_TOKEN:'test',AI_PROVIDERS:'workers',AI:{async run(_model,payload){
    prompt=payload.messages.find(m=>m.role==='user').content
    return {response:JSON.stringify({back:'nghĩa tiếng Việt',reading:'xuéxí',han_viet:'HỌC TẬP',example:'学习很重要。 (Học rất quan trọng.)',context_note:'Dùng ở trình độ cơ bản.',common_mistake:'Sai → đúng',collocations:['学习汉语']})}
  }}}
  const post=async(track_id,term,context)=>{
    const res=await application.request('http://test/api/words/lookup',{method:'POST',headers:{Authorization:'Bearer test','content-type':'application/json'},body:JSON.stringify({track_id,term,context})},env)
    return {status:res.status,json:await res.json()}
  }
  const de=await post('de','Erfahrung','writing')
  assert.equal(de.status,200);assert.match(prompt,/German/);assert.match(prompt,/Goethe A1–A2/);assert.equal(de.json.han_viet,null)
  const fr=await post('fr','apprendre','speaking')
  assert.equal(fr.status,200);assert.match(prompt,/French/);assert.match(prompt,/gender or agreement/)
  const zh=await post('zh','学习','exam')
  assert.equal(zh.status,200);assert.match(prompt,/Mandarin Chinese/);assert.match(prompt,/HSK 1–2/);assert.equal(zh.json.han_viet,'HỌC TẬP')
  assert.equal((await post('zh','学习','writing2')).status,400)
  const save=await application.request('http://test/api/words',{method:'POST',headers:{Authorization:'Bearer test','content-type':'application/json'},body:JSON.stringify({track_id:'zh',front:zh.json.front,back:zh.json.back,reading:zh.json.reading,han_viet:zh.json.han_viet,example:zh.json.example,extra:zh.json.extra})},env)
  assert.equal(save.status,200)
  assert.equal(f.DB.db.prepare('SELECT han_viet FROM cards').get().han_viet,'HỌC TẬP')
  const auto=await application.request('http://test/api/words',{method:'POST',headers:{Authorization:'Bearer test','content-type':'application/json'},body:JSON.stringify({track_id:'zh',front:'朋友'})},env)
  assert.equal(auto.status,200)
  const autoId=(await auto.json()).id
  assert.equal(f.DB.db.prepare('SELECT han_viet FROM cards WHERE id=?').get(autoId).han_viet,'HỌC TẬP')
})

test('five-word session excludes mistake-question cards from language tracks', async () => {
  const f = fixture()
  f.DB.db.exec(`
    INSERT INTO tracks(id,kind,name,lang,created_at) VALUES ('en','language','IELTS','en-US',1);
    INSERT INTO decks(id,track_id,name,source,created_at) VALUES
      ('vocab','en','Vocabulary','seed',1),('mistakes-en','en','Câu làm sai','mistake',2);
    INSERT INTO cards(id,deck_id,front,back,source,created_at) VALUES
      ('word','vocab','significant','đáng kể','seed',1),
      ('m_question','mistakes-en','Which words could replace significant?\n\nA. considerable\nB. substantial','A and B','mistake',2);
  `)
  const response = await application.request('http://test/api/words?track=en', { headers: { Authorization: 'Bearer test' } }, { ...f.env, APP_TOKEN: 'test' })
  assert.equal(response.status, 200)
  const batch = await response.json()
  assert.deepEqual(batch.words.map((word) => word.id), ['word'])
  assert.equal(batch.new_total, 1)
})

test('grammar quiz keeps the requested difficulty without borrowing other levels',async()=>{
  const f=fixture()
  f.DB.db.exec(`
    INSERT INTO tracks(id,kind,name,created_at) VALUES ('en','language','IELTS',1);
    INSERT INTO questions(id,track_id,domain,type,stem,answer,difficulty,created_at) VALUES
      ('easy','en','grammar','single','Easy?','0',1,1),
      ('hard','en','grammar','single','Hard?','0',3,1),
      ('vocab','en','vocabulary','single','Word?','0',1,1);
  `)
  const {id}=await createExam(f.env,{track_id:'en',mode:'short',domain:'grammar',difficulty:1})
  const exam=await getExam(f.env,id)
  assert.deepEqual(exam.questions.map(q=>q.id),['easy'])
  assert.match(exam.title,/mức 1/)
  await assert.rejects(createExam(f.env,{track_id:'en',mode:'short',domain:'grammar',difficulty:2}),/Chưa có câu hỏi ở độ khó này/)
})

test('concept practice selects only directly linked active objective questions in the chosen track', async () => {
  const f = fixture()
  f.DB.db.exec(`
    INSERT INTO tracks(id,kind,name,created_at) VALUES ('practice','tech','Practice',1),('elsewhere','tech','Elsewhere',1);
    INSERT INTO concepts(id,title,kind,source,created_at) VALUES ('data/star-schema','Star schema','modeling','seed',1);
    INSERT INTO questions(id,track_id,domain,type,stem,answer,active,created_at) VALUES
      ('q1','practice','modeling','single','One?','0',1,1),
      ('q2','practice','modeling','single','Two?','0',1,1),
      ('unlinked','practice','modeling','single','Other?','0',1,1),
      ('essay','practice','modeling','essay','Write.','"rubric"',1,1),
      ('inactive','practice','modeling','single','Retired?','0',0,1),
      ('other-track','elsewhere','modeling','single','Elsewhere?','0',1,1);
    INSERT INTO content_concepts(content_type,content_id,concept_id) VALUES
      ('question','q1','data/star-schema'),('question','q2','data/star-schema'),
      ('question','essay','data/star-schema'),('question','inactive','data/star-schema'),
      ('question','other-track','data/star-schema');
  `)
  const { id } = await createExam(f.env, { track_id: 'practice', mode: 'short', concept_id: 'data/star-schema', count: 5 })
  const exam = await getExam(f.env, id)
  assert.deepEqual(exam.questions.map(q => q.id).sort(), ['q1', 'q2'])
  assert.match(exam.title, /Star schema/)
  assert.equal(exam.questions[0].concepts, undefined)
  const conceptResponse = await conceptsApi.request('http://test/concepts/data/star-schema', {}, f.env)
  assert.equal(conceptResponse.status, 200)
  assert.deepEqual((await conceptResponse.json()).practice, [
    { track_id: 'practice', track_name: 'Practice', questions: 2 },
    { track_id: 'elsewhere', track_name: 'Elsewhere', questions: 1 },
  ])
  const submitted = await submitExam(f.env, id)
  assert.deepEqual(submitted.questions[0].concepts, [{ id: 'data/star-schema', title: 'Star schema' }])
  await assert.rejects(createExam(f.env, { track_id: 'practice', mode: 'long', concept_id: 'data/star-schema' }), /chỉ hỗ trợ test ngắn/)
})

test('writing retry keeps the same active essay and returns submitted draft history', async () => {
  const f = fixture()
  f.DB.db.exec(`
    INSERT INTO tracks(id,kind,name,created_at) VALUES ('en','language','IELTS',1),('fr','language','French',1);
    INSERT INTO questions(id,track_id,domain,type,stem,answer,created_at) VALUES
      ('writing','en','writing','essay','Discuss both views.','"Rubric"',1),
      ('other','fr','writing','essay','Parlez.','"Rubric"',1);
    INSERT INTO exams(id,track_id,mode,title,question_ids,started_at,submitted_at) VALUES
      ('old','en','short','Old','["writing"]',1,10),
      ('draft','en','short','Draft','["writing"]',2,NULL);
    INSERT INTO exam_answers(exam_id,question_id,response,score) VALUES
      ('old','writing','"First draft"',0.65),('draft','writing','"Unsubmitted draft"',NULL);
  `)
  const { id } = await createExam(f.env, { track_id: 'en', mode: 'short', retry_question_id: 'writing' })
  const exam = await getExam(f.env, id)
  assert.deepEqual(exam.questions.map(q => q.id), ['writing'])
  assert.equal(exam.submitted_at, null)
  assert.deepEqual(await essayAttempts(f.env, 'writing'), [{ exam_id: 'old', submitted_at: 10, score: 0.65, response: 'First draft' }])
  const history = await application.request('http://test/api/questions/writing/attempts', { headers: { Authorization: 'Bearer test' } }, { ...f.env, APP_TOKEN: 'test' })
  assert.equal(history.status, 200, await history.clone().text())
  assert.deepEqual(await history.json(), [{ exam_id: 'old', submitted_at: 10, score: 0.65, response: 'First draft' }])
  await assert.rejects(createExam(f.env, { track_id: 'fr', retry_question_id: 'writing' }), /Không tìm thấy câu viết/)
})

test('weekly personal dashboard separates submitted objective answers from review ratings', async () => {
  const f = fixture()
  f.DB.db.exec(`
    INSERT INTO tracks(id,kind,name,created_at) VALUES ('demo','tech','Demo',1);
    INSERT INTO questions(id,track_id,domain,type,stem,answer,created_at) VALUES
      ('q1','demo','general','single','One?','0',1),('q2','demo','general','single','Two?','0',1),
      ('essay-week','demo','general','essay','Write.','"Rubric"',1);
    INSERT INTO decks(id,track_id,name,created_at) VALUES ('deck','demo','Deck',1);
    INSERT INTO cards(id,deck_id,front,back,created_at) VALUES ('card','deck','Front','Back',1);
  `)
  const now = Date.parse('2026-12-08T12:00:00Z')
  const prior = Date.parse('2026-12-01T12:00:00Z')
  f.DB.db.prepare("INSERT INTO exams(id,track_id,mode,title,question_ids,started_at,submitted_at) VALUES ('week','demo','short','Week','[\"q1\",\"q2\",\"essay-week\"]',?,?),('prior','demo','short','Prior','[\"q1\"]',?,?)").run(now, now, prior, prior)
  f.DB.db.prepare(`INSERT INTO exam_answers(exam_id,question_id,correct,score,answered_at) VALUES
    ('week','q1',1,1,?),('week','q2',0,0,?),('week','essay-week',1,0.8,?),('prior','q1',0,0,?)`).run(now, now, now, prior)
  f.DB.db.prepare("INSERT INTO review_log(card_id,rating,prev_state,next_due,revlog,reviewed_at) VALUES ('card',1,0,0,'{}',?),('card',4,0,0,'{}',?)").run(now, now)
  const response = await planApi.request('http://test/week?start=2026-12-07', {}, f.env)
  assert.equal(response.status, 200)
  const week = await response.json()
  assert.deepEqual(week.performance.current, { attempted: 2, correct: 1, review_passes: 1, review_lapses: 1 })
  assert.deepEqual(week.performance.previous, { attempted: 1, correct: 0, review_passes: 0, review_lapses: 0 })
})

test('open practice preserves revisions and rejects empty submissions', async () => {
  const f = fixture()
  f.DB.db.exec(`INSERT INTO tracks(id,kind,name,created_at) VALUES ('demo','tech','Demo',1);
    INSERT INTO learn_lessons(id,track_id,slug,chapter,title,summary,data,created_at)
    VALUES ('demo/lab','demo','lab','Basics','Lab','Practice','{"steps":[]}',1);`)
  const path = '/learn/demo/lab/attempts'
  assert.equal((await f.request(path, { response: '  ', self_scores: [0, 0, 0, 0] })).status, 400)
  assert.equal((await f.request(path, { response: 'No rubric' })).status, 400)
  assert.equal((await f.request(path, { response: 'Invalid rubric', self_scores: [0, 1, 2, 3] })).status, 400)
  const first = await f.request(path, { response: 'Version one', reflection: 'Need evidence', self_scores: [1, 0, 1, 1] })
  const second = await f.request(path, { response: 'Version two', reflection: 'Added evidence', self_scores: [2, 1, 2, 2] })
  assert.equal(first.status, 201)
  assert.equal(second.status, 201)
  const history = await f.request(path)
  assert.equal(history.status, 200)
  assert.deepEqual(history.json.map(a => a.response), ['Version two', 'Version one'])
  assert.deepEqual(history.json.map(a => a.self_scores), [[2, 1, 2, 2], [1, 0, 1, 1]])
})

// Full release audit: baseline and candidate must be emitted with --emit-sql from
// isolated source revisions. This optional test never contacts D1.
test('English versioned bank preserves historical exam and review evidence on upgrade', {
  skip: !process.env.EN_BASELINE_SQL || !process.env.EN_CANDIDATE_SQL || !process.env.EN_RAW_CANDIDATE_SQL,
}, async()=>{
  const f=fixture(), db=f.DB.db
  const seed=(path)=>db.exec(readFileSync(path,'utf8'))
  seed(process.env.EN_BASELINE_SQL)
  const manifest=JSON.parse(readFileSync(new URL('../content/identities/questions.json',import.meta.url),'utf8'))
  const replacements=manifest.retirements.filter(r=>r.track_id==='en')
  assert.equal(replacements.length,68)
  assert.equal(manifest.versions.filter(r=>r.track_id==='en').length,28)
  const oldIds=new Set(replacements.map(r=>r.id)), newIds=new Set(replacements.map(r=>r.replacement_id))
  assert.equal(oldIds.size,68);assert.equal(newIds.size,68)
  const payload=(id,d=db)=>d.prepare('SELECT id,track_id,domain,type,stem,options,answer,explanation,difficulty,source,created_at FROM questions WHERE id=?').get(id)
  const historicalRows=replacements.map(r=>payload(r.id))
  assert.ok(historicalRows.every(Boolean))
  const objective=historicalRows.filter(q=>q.type==='single'||q.type==='multi'||q.type==='text')
  const count=()=>db.prepare("SELECT count(*) n FROM questions WHERE active=1 AND track_id='en'").get().n
  const oldCount=count()
  const historicalLinks=db.prepare("SELECT * FROM content_concepts WHERE content_type='question' ORDER BY content_id,concept_id").all().filter(r=>oldIds.has(r.content_id))
  assert.ok(historicalLinks.length>0)
  db.exec("INSERT INTO card_state(card_id,due,state,fsrs,updated_at) SELECT id,123,2,'{}',1 FROM cards; INSERT INTO lesson_progress(lesson_id,status,updated_at) SELECT id,'mastered',1 FROM lessons; INSERT INTO learn_progress(lesson_id,step,done,checked,updated_at) SELECT id,1,1,'[]',1 FROM learn_lessons;")
  const legacy=(id)=>db.prepare("INSERT INTO exams(id,track_id,mode,title,question_ids,started_at) VALUES(?,'en','long','Legacy fixture',?,?)").run(id,JSON.stringify(objective.map(q=>q.id)),Date.now())
  legacy('legacy-active');legacy('legacy-submitted')
  const response=(q)=>{const a=JSON.parse(q.answer);return q.type==='text'?a[0]:a}
  const finish=async(id)=>{for(const q of (await getExam(f.env,id)).questions)await saveAnswer(f.env,id,q.id,{response:response(payload(q.id))});return submitExam(f.env,id)}
  const legacyDone=await finish('legacy-submitted'); assert.equal(legacyDone.score,objective.length)
  const mistakeOriginal=objective.find(q=>q.type==='single'&&JSON.parse(q.options).length>=2)
  const mistakeReplacement=replacements.find(r=>r.id===mistakeOriginal.id).replacement_id
  const mistakeId='m_'+mistakeOriginal.id
  const insertOne=(id,qid)=>db.prepare("INSERT INTO exams(id,track_id,mode,title,question_ids,started_at) VALUES(?,'en','long','Mistake fixture',?,?)").run(id,JSON.stringify([qid]),Date.now())
  const answerWrong=async(id,qid)=>{const q=payload(qid);await saveAnswer(f.env,id,qid,{response:(JSON.parse(q.answer)+1)%JSON.parse(q.options).length});return submitExam(f.env,id)}
  insertOne('old-mistake-before',mistakeOriginal.id);assert.equal((await answerWrong('old-mistake-before',mistakeOriginal.id)).result.mistakes_added,1)
  await reviewCard(f.env,mistakeId,2,null)
  insertOne('old-mistake-pending',mistakeOriginal.id)

  const {id:unscoped}=await createExam(f.env,{track_id:'en',mode:'long',count:200})
  const unscopedView=await getExam(f.env,unscoped); assert.ok(unscopedView.questions.some(q=>oldIds.has(q.id)))
  const {id:unscopedSubmitted}=await createExam(f.env,{track_id:'en',mode:'long',domain:'grammar',count:10})
  const submittedView=await getExam(f.env,unscopedSubmitted)
  assert.equal((await finish(unscopedSubmitted)).score,submittedView.questions.length)
  const scopedRows=objective.slice(0,6), targets={}
  for(const row of scopedRows)targets[row.domain]=(targets[row.domain]??0)+1
  const prerequisite=db.prepare("SELECT id FROM lessons WHERE track_id='en' LIMIT 1").get().id
  const scope={id:'en:version-audit',track_id:'en',title:'Version audit',stage:'B1',kind:'stage',lesson_id:prerequisite,optional:false,minutes:15,pass_pct:70,targets,domain_pass_pct:{},required_lessons:[prerequisite],questions:scopedRows.map(({id,domain,type,difficulty})=>({id,domain,type,difficulty}))}
  assessmentScopes.push(scope)
  try {
    const {id:scoped}=await createExam(f.env,{track_id:'en',scope_id:scope.id})
    const {id:scopedSubmitted}=await createExam(f.env,{track_id:'en',scope_id:scope.id})
    assert.equal((await finish(scopedSubmitted)).score,scopedRows.length)
    const ids=['legacy-active','legacy-submitted',unscoped,unscopedSubmitted,scoped,scopedSubmitted]
    const views=await Promise.all(ids.map(id=>getExam(f.env,id)))
    // Preserve both full attempt rows and all user progress through the seed.
    const tables=['exams','exam_answers','card_state','review_log','lesson_progress','learn_progress']
    const state=()=>Object.fromEntries(tables.map(t=>[t,db.prepare(`SELECT * FROM ${t} ORDER BY 1,2`).all()]))
    const before=state()
    const evidenceBefore=await loadConceptEvidence(f.env)
    seed(process.env.EN_CANDIDATE_SQL)
    assert.deepEqual(state(),before);assert.equal(count(),oldCount)
    assert.deepEqual(await loadConceptEvidence(f.env),evidenceBefore)
    for(let i=0;i<replacements.length;i++){
      const {id,replacement_id}=replacements[i]
      assert.deepEqual(payload(id),historicalRows[i]);assert.equal(db.prepare('SELECT active FROM questions WHERE id=?').get(id).active,0)
      assert.equal(db.prepare('SELECT active FROM questions WHERE id=?').get(replacement_id).active,1)
    }
    const retained=db.prepare("SELECT * FROM content_concepts WHERE content_type='question' ORDER BY content_id,concept_id").all().filter(r=>oldIds.has(r.content_id))
    assert.deepEqual(retained,historicalLinks)
    for(const conceptId of new Set(historicalLinks.map(r=>r.concept_id))){
      const result=await f.request('/concepts/'+conceptId+'/content')
      assert.equal(result.status,200)
      assert.ok(result.json.every(r=>r.content_type!=='question'||!oldIds.has(r.content_id)))
    }
    for(let i=0;i<ids.length;i++){
      const after=await getExam(f.env,ids[i]);assert.deepEqual(after.questions,views[i].questions);assert.deepEqual(after.scope,views[i].scope)
    }
    const raw=new D1();raw.db.exec(readFileSync(process.env.EN_RAW_CANDIDATE_SQL,'utf8'))
    for(const r of manifest.versions.filter(r=>r.track_id==='en')){
      const {id:_old,created_at:_t,...expected}=payload(r.base_id,raw.db)
      const {id:_new,created_at:_u,...actual}=payload(r.id)
      assert.deepEqual(actual,expected)
    }
    const versionMap=new Map(manifest.versions.filter(r=>r.track_id==='en').map(r=>[r.base_id,r.id]))
    const active=(d)=>d.prepare("SELECT id FROM questions WHERE track_id='en' AND active=1 ORDER BY id").all().map(q=>q.id)
    assert.deepEqual(active(db),active(raw.db).map(id=>versionMap.get(id)??id).sort())
    for(const id of active(raw.db)){
      const {id:_old,created_at:_t,...expected}=payload(id,raw.db)
      const {id:_new,created_at:_u,...actual}=payload(versionMap.get(id)??id)
      assert.deepEqual(actual,expected)
    }
    const forms=readFileSync(new URL('../content/tracks/en/assessment-map.md',import.meta.url),'utf8')
    const activeIds=new Set(active(db))
    for(const id of forms.match(/s_[a-f0-9]{16}/g)??[])assert.ok(activeIds.has(id),`stale assessment form ID: ${id}`)
    raw.db.close()
    const changes=()=>db.prepare('SELECT total_changes() n').get().n
    const n=changes();seed(process.env.EN_CANDIDATE_SQL);assert.equal(changes(),n)
    assert.deepEqual(db.prepare('PRAGMA foreign_key_check').all(),[])
    const mistakeState=db.prepare('SELECT * FROM card_state WHERE card_id=?').get(mistakeId)
    const mistakeReview=db.prepare('SELECT * FROM review_log WHERE card_id=?').all(mistakeId)
    assert.ok(mistakeState);assert.equal(mistakeReview.length,1)
    assert.equal(db.prepare('SELECT suspended FROM cards WHERE id=?').get(mistakeId).suspended,1)
    assert.equal((await answerWrong('old-mistake-pending',mistakeOriginal.id)).result.mistakes_added,0)
    assert.deepEqual(db.prepare('SELECT * FROM card_state WHERE card_id=?').get(mistakeId),mistakeState)
    assert.deepEqual(db.prepare('SELECT * FROM review_log WHERE card_id=?').all(mistakeId),mistakeReview)
    assert.equal(db.prepare('SELECT suspended FROM cards WHERE id=?').get(mistakeId).suspended,1)
    insertOne('replacement-mistake',mistakeReplacement)
    assert.equal((await answerWrong('replacement-mistake',mistakeReplacement)).result.mistakes_added,1)
    assert.equal(db.prepare('SELECT suspended FROM cards WHERE id=?').get('m_'+mistakeReplacement).suspended,0)
    assert.equal((await finish('legacy-active')).score,objective.length)
    assert.equal((await finish(scoped)).score,scopedRows.length)
    // New exams must not select any historical IDs, even though history still resolves them.
    const {id:next}=await createExam(f.env,{track_id:'en',mode:'long',count:200})
    const nextView=await getExam(f.env,next)
    assert.ok(nextView.questions.some(q=>newIds.has(q.id)))
    assert.ok(nextView.questions.every(q=>!oldIds.has(q.id)))
    assert.equal(db.prepare('SELECT scope_json FROM exams WHERE id=?').get(unscoped).scope_json,null)
  } finally {assessmentScopes.pop();db.close()}
})


// Full release audit: baseline and candidate must be emitted with --emit-sql from
// isolated source revisions. This optional test never contacts D1.
test('Chinese versioned bank preserves historical exam and review evidence on upgrade', {
  skip: !process.env.ZH_BASELINE_SQL || !process.env.ZH_CANDIDATE_SQL || !process.env.ZH_RAW_CANDIDATE_SQL,
}, async()=>{
  const f=fixture(), db=f.DB.db
  const seed=(path)=>db.exec(readFileSync(path,'utf8'))
  seed(process.env.ZH_BASELINE_SQL)
  const manifest=JSON.parse(readFileSync(new URL('../content/identities/questions.json',import.meta.url),'utf8'))
  const replacements=manifest.retirements.filter(r=>r.track_id==='zh')
  assert.equal(replacements.length,16)
  assert.equal(manifest.versions.filter(r=>r.track_id==='zh').length,16)
  const oldIds=new Set(replacements.map(r=>r.id)), newIds=new Set(replacements.map(r=>r.replacement_id))
  assert.equal(oldIds.size,16);assert.equal(newIds.size,16)
  const payload=(id,d=db)=>d.prepare('SELECT id,track_id,domain,type,stem,options,answer,explanation,difficulty,source,created_at FROM questions WHERE id=?').get(id)
  const unchangedBank=()=>db.prepare("SELECT * FROM questions WHERE track_id!='zh' ORDER BY id").all()
  const otherTracksBefore=unchangedBank()
  const historicalRows=replacements.map(r=>payload(r.id))
  assert.ok(historicalRows.every(Boolean))
  const objective=historicalRows.filter(q=>q.type==='single'||q.type==='multi'||q.type==='text')
  const count=()=>db.prepare("SELECT count(*) n FROM questions WHERE active=1 AND track_id='zh'").get().n
  const oldCount=count()
  const historicalLinks=db.prepare("SELECT * FROM content_concepts WHERE content_type='question' ORDER BY content_id,concept_id").all().filter(r=>oldIds.has(r.content_id))
  assert.ok(historicalLinks.length>0)
  db.exec("INSERT INTO card_state(card_id,due,state,fsrs,updated_at) SELECT id,123,2,'{}',1 FROM cards; INSERT INTO lesson_progress(lesson_id,status,updated_at) SELECT id,'mastered',1 FROM lessons; INSERT INTO learn_progress(lesson_id,step,done,checked,updated_at) SELECT id,1,1,'[]',1 FROM learn_lessons;")
  const legacy=(id)=>db.prepare("INSERT INTO exams(id,track_id,mode,title,question_ids,started_at) VALUES(?,'zh','long','Legacy fixture',?,?)").run(id,JSON.stringify(objective.map(q=>q.id)),Date.now())
  legacy('legacy-active');legacy('legacy-submitted')
  const response=(q)=>{const a=JSON.parse(q.answer);return q.type==='text'?a[0]:a}
  const finish=async(id)=>{for(const q of (await getExam(f.env,id)).questions)await saveAnswer(f.env,id,q.id,{response:response(payload(q.id))});return submitExam(f.env,id)}
  const legacyDone=await finish('legacy-submitted'); assert.equal(legacyDone.score,objective.length)
  const mistakeOriginal=objective.find(q=>q.type==='single'&&JSON.parse(q.options).length>=2)
  const mistakeReplacement=replacements.find(r=>r.id===mistakeOriginal.id).replacement_id
  const mistakeId='m_'+mistakeOriginal.id
  const insertOne=(id,qid)=>db.prepare("INSERT INTO exams(id,track_id,mode,title,question_ids,started_at) VALUES(?,'zh','long','Mistake fixture',?,?)").run(id,JSON.stringify([qid]),Date.now())
  const answerWrong=async(id,qid)=>{const q=payload(qid);await saveAnswer(f.env,id,qid,{response:(JSON.parse(q.answer)+1)%JSON.parse(q.options).length});return submitExam(f.env,id)}
  insertOne('old-mistake-before',mistakeOriginal.id);assert.equal((await answerWrong('old-mistake-before',mistakeOriginal.id)).result.mistakes_added,1)
  await reviewCard(f.env,mistakeId,2,null)
  insertOne('old-mistake-pending',mistakeOriginal.id)

  const {id:unscoped}=await createExam(f.env,{track_id:'zh',mode:'long',domain:'grammar',count:200})
  const unscopedView=await getExam(f.env,unscoped); assert.ok(unscopedView.questions.some(q=>oldIds.has(q.id)))
  const {id:unscopedSubmitted}=await createExam(f.env,{track_id:'zh',mode:'long',domain:'grammar',count:10})
  const submittedView=await getExam(f.env,unscopedSubmitted)
  assert.equal((await finish(unscopedSubmitted)).score,submittedView.questions.length)
  const scopedRows=objective.slice(0,6), targets={}
  for(const row of scopedRows)targets[row.domain]=(targets[row.domain]??0)+1
  const prerequisite=db.prepare("SELECT id FROM lessons WHERE track_id='zh' LIMIT 1").get().id
  const scope={id:'zh:version-audit',track_id:'zh',title:'Version audit',stage:'HSK1',kind:'stage',lesson_id:prerequisite,optional:false,minutes:15,pass_pct:70,targets,domain_pass_pct:{},required_lessons:[prerequisite],questions:scopedRows.map(({id,domain,type,difficulty})=>({id,domain,type,difficulty}))}
  assessmentScopes.push(scope)
  try {
    const {id:scoped}=await createExam(f.env,{track_id:'zh',scope_id:scope.id})
    const {id:scopedSubmitted}=await createExam(f.env,{track_id:'zh',scope_id:scope.id})
    assert.equal((await finish(scopedSubmitted)).score,scopedRows.length)
    const ids=['legacy-active','legacy-submitted',unscoped,unscopedSubmitted,scoped,scopedSubmitted]
    const views=await Promise.all(ids.map(id=>getExam(f.env,id)))
    // Preserve both full attempt rows and all user progress through the seed.
    const tables=['exams','exam_answers','card_state','review_log','lesson_progress','learn_progress']
    const state=()=>Object.fromEntries(tables.map(t=>[t,db.prepare(`SELECT * FROM ${t} ORDER BY 1,2`).all()]))
    const before=state()
    const evidenceBefore=await loadConceptEvidence(f.env)
    seed(process.env.ZH_CANDIDATE_SQL)
    assert.deepEqual(state(),before);assert.equal(count(),oldCount)
    assert.deepEqual(unchangedBank(),otherTracksBefore)
    assert.deepEqual(await loadConceptEvidence(f.env),evidenceBefore)
    for(let i=0;i<replacements.length;i++){
      const {id,replacement_id}=replacements[i]
      assert.deepEqual(payload(id),historicalRows[i]);assert.equal(db.prepare('SELECT active FROM questions WHERE id=?').get(id).active,0)
      assert.equal(db.prepare('SELECT active FROM questions WHERE id=?').get(replacement_id).active,1)
    }
    const retained=db.prepare("SELECT * FROM content_concepts WHERE content_type='question' ORDER BY content_id,concept_id").all().filter(r=>oldIds.has(r.content_id))
    assert.deepEqual(retained,historicalLinks)
    for(const conceptId of new Set(historicalLinks.map(r=>r.concept_id))){
      const result=await f.request('/concepts/'+conceptId+'/content')
      assert.equal(result.status,200)
      assert.ok(result.json.every(r=>r.content_type!=='question'||!oldIds.has(r.content_id)))
    }
    for(let i=0;i<ids.length;i++){
      const after=await getExam(f.env,ids[i]);assert.deepEqual(after.questions,views[i].questions);assert.deepEqual(after.scope,views[i].scope)
    }
    const raw=new D1();raw.db.exec(readFileSync(process.env.ZH_RAW_CANDIDATE_SQL,'utf8'))
    for(const r of manifest.versions.filter(r=>r.track_id==='zh')){
      const {id:_old,created_at:_t,...expected}=payload(r.base_id,raw.db)
      const {id:_new,created_at:_u,...actual}=payload(r.id)
      assert.deepEqual(actual,expected)
    }
    const versionMap=new Map(manifest.versions.filter(r=>r.track_id==='zh').map(r=>[r.base_id,r.id]))
    const active=(d)=>d.prepare("SELECT id FROM questions WHERE track_id='zh' AND active=1 ORDER BY id").all().map(q=>q.id)
    assert.deepEqual(active(db),active(raw.db).map(id=>versionMap.get(id)??id).sort())
    for(const id of active(raw.db)){
      const {id:_old,created_at:_t,...expected}=payload(id,raw.db)
      const {id:_new,created_at:_u,...actual}=payload(versionMap.get(id)??id)
      assert.deepEqual(actual,expected)
    }
    // Existing links for all four tone-sandhi questions must continue to resolve.
    const linked=(d)=>d.prepare("SELECT cc.content_id FROM content_concepts cc JOIN questions q ON q.id=cc.content_id WHERE cc.content_type='question' AND cc.concept_id='zh/tone-sandhi' AND q.active=1 ORDER BY cc.content_id").all().map(r=>r.content_id)
    const rawLinks=linked(raw.db)
    assert.equal(rawLinks.length,4)
    assert.deepEqual(linked(db),rawLinks.map(id=>versionMap.get(id)??id).sort())
    const zhLineages=manifest.mastery_lineages.filter(row=>row.track_id==='zh')
    assert.equal(zhLineages.length,16)
    for(const row of zhLineages){
      const v=versionMap.get(row.logical_id)
      assert.deepEqual(row.question_ids,[row.logical_id,v])
      const events=row.question_ids.map((id,i)=>({concept_id:'zh/tone-sandhi',source_type:'question',source_id:id,positive:1,observed_at:i+1}))
      const evidence=summarizeEvidence(events).get('zh/tone-sandhi')
      assert.equal(evidence.status,'developing');assert.equal(evidence.correct_questions,2)
    }
    raw.db.close()
    const changes=()=>db.prepare('SELECT total_changes() n').get().n
    const n=changes();seed(process.env.ZH_CANDIDATE_SQL);assert.equal(changes(),n)
    assert.deepEqual(db.prepare('PRAGMA foreign_key_check').all(),[])
    const mistakeState=db.prepare('SELECT * FROM card_state WHERE card_id=?').get(mistakeId)
    const mistakeReview=db.prepare('SELECT * FROM review_log WHERE card_id=?').all(mistakeId)
    assert.ok(mistakeState);assert.equal(mistakeReview.length,1)
    assert.equal(db.prepare('SELECT suspended FROM cards WHERE id=?').get(mistakeId).suspended,1)
    assert.equal((await answerWrong('old-mistake-pending',mistakeOriginal.id)).result.mistakes_added,0)
    assert.deepEqual(db.prepare('SELECT * FROM card_state WHERE card_id=?').get(mistakeId),mistakeState)
    assert.deepEqual(db.prepare('SELECT * FROM review_log WHERE card_id=?').all(mistakeId),mistakeReview)
    assert.equal(db.prepare('SELECT suspended FROM cards WHERE id=?').get(mistakeId).suspended,1)
    insertOne('replacement-mistake',mistakeReplacement)
    assert.equal((await answerWrong('replacement-mistake',mistakeReplacement)).result.mistakes_added,1)
    assert.equal(db.prepare('SELECT suspended FROM cards WHERE id=?').get('m_'+mistakeReplacement).suspended,0)
    assert.equal((await finish('legacy-active')).score,objective.length)
    assert.equal((await finish(scoped)).score,scopedRows.length)
    assert.equal((await finish(unscoped)).score,unscopedView.questions.length)
    // New exams must not select any historical IDs, even though history still resolves them.
    const {id:next}=await createExam(f.env,{track_id:'zh',mode:'long',count:200})
    const nextView=await getExam(f.env,next)
    assert.ok(nextView.questions.some(q=>newIds.has(q.id)))
    assert.ok(nextView.questions.every(q=>!oldIds.has(q.id)))
    assert.equal(db.prepare('SELECT scope_json FROM exams WHERE id=?').get(unscoped).scope_json,null)
  } finally {assessmentScopes.pop();db.close()}
})


test('question mastery counts same-item revisions once but preserves historical attempt counts',()=>{
  const identities=JSON.parse(readFileSync(new URL('../content/identities/questions.json',import.meta.url),'utf8'))
  const lineage=identities.mastery_lineages.find(r=>r.question_ids.includes(identities.versions[0].id))
  const [oldId,newId]=lineage.question_ids
  const event=(id,observed_at,positive=1)=>({concept_id:'en/contextual-paraphrase',source_type:'question',source_id:id,positive,observed_at})
  const summary=(rows)=>summarizeEvidence(rows).get('en/contextual-paraphrase')
  assert.equal(summary([event(oldId,1)]).status,'developing')
  const both=summary([event(oldId,1),event(newId,2)])
  assert.equal(both.status,'developing');assert.equal(both.correct_questions,2)
  const unrelated=summary([event(oldId,1),event(newId,2),event('independent-item',3)])
  assert.equal(unrelated.status,'demonstrated');assert.equal(unrelated.correct_questions,3)
  // A content replacement that tests a different item is not implicitly equivalent.
  const distinct=identities.retirements.find(r=>r.track_id==='en'&&!identities.mastery_lineages.some(l=>l.question_ids.includes(r.id)))
  assert.equal(summary([event(distinct.id,1),event(distinct.replacement_id,2)]).status,'demonstrated')
  const copyedit=identities.mastery_lineages.find(r=>!identities.versions.some(v=>r.question_ids.includes(v.id)))
  assert.equal(summary(copyedit.question_ids.map((id,i)=>event(id,i+1))).status,'developing')
  // Future versions extend the same explicit group; no graph traversal or heuristic needed.
  const thirdId='third-version'
  const chain=questionLineageMap([{logical_id:oldId,question_ids:[oldId,newId,thirdId]}])
  const triple=summarizeEvidence([event(oldId,1),event(newId,2),event(thirdId,3)],chain).get('en/contextual-paraphrase')
  assert.equal(triple.status,'developing');assert.equal(triple.correct_questions,3)
  const wrong=summary([event(oldId,1),event(newId,2,0),event(oldId,3)])
  assert.equal(wrong.status,'developing');assert.equal(wrong.wrong_questions,1);assert.equal(wrong.correct_questions,2)
})


test('retired historical grading cannot recreate mistakes or erase SRS history',async()=>{
  const f=assessmentFixture(),db=f.DB.db
  const [old,missing,collision,replacement]=f.rows.map(r=>r.id)
  const wrongExam=async(id,questionIds)=>{
    db.prepare("INSERT INTO exams(id,track_id,mode,title,question_ids,started_at) VALUES(?,'scope-test','long','Fixture',?,?)").run(id,JSON.stringify(questionIds),Date.now())
    for(const q of questionIds)await saveAnswer(f.env,id,q,{response:1})
    return submitExam(f.env,id)
  }
  const first=await wrongExam('initial',[old]);assert.equal(first.result.mistakes_added,1)
  const oldCard='m_'+old, userCard='m_'+collision
  await reviewCard(f.env,oldCard,2,null)
  db.prepare("INSERT INTO cards(id,deck_id,front,back,source,created_at) VALUES(?, 'mistakes-scope-test','Personal','Private','user',1)").run(userCard)
  db.prepare("INSERT INTO card_state(card_id,due,state,fsrs,updated_at) VALUES(?,9999999999999,2,'{}',1)").run(userCard)
  const state=()=>db.prepare('SELECT * FROM card_state ORDER BY card_id').all()
  const log=()=>db.prepare('SELECT * FROM review_log ORDER BY id').all()
  const beforeState=state(), beforeLog=log()
  // The seed's guarded mutation only changes the exact generated card's suspension.
  db.prepare('UPDATE questions SET active=0 WHERE id IN (?,?,?)').run(old,missing,collision)
  db.prepare('UPDATE cards SET suspended=1 WHERE id=?').run(oldCard)
  assert.equal((await wrongExam('historical',[old,missing,collision])).result.mistakes_added,0)
  assert.deepEqual(state(),beforeState);assert.deepEqual(log(),beforeLog)
  assert.equal(db.prepare('SELECT suspended FROM cards WHERE id=?').get(oldCard).suspended,1)
  assert.equal(db.prepare('SELECT count(*) n FROM cards WHERE id=?').get('m_'+missing).n,0)
  assert.equal(db.prepare('SELECT suspended FROM cards WHERE id=?').get(userCard).suspended,0)
  assert.equal(db.prepare('SELECT front FROM cards WHERE id=?').get(userCard).front,'Personal')
  await assert.rejects(reviewCard(f.env,oldCard,3,null),e=>e.status===409)
  await assert.rejects(resetCard(f.env,oldCard),e=>e.status===409)
  assert.deepEqual(state(),beforeState);assert.deepEqual(log(),beforeLog)
  assert.ok(!(await buildQueue(f.env,{deck:'mistakes-scope-test',limit:20})).cards.some(c=>c.id===oldCard))
  assert.ok(!(await reviewRecommendations(f.env)).some(c=>c.id===oldCard))
  const newCard='m_'+replacement
  assert.equal((await wrongExam('replacement',[replacement])).result.mistakes_added,1)
  assert.equal(db.prepare('SELECT suspended FROM cards WHERE id=?').get(newCard).suspended,0)
  await reviewCard(f.env,newCard,2,null)
  assert.ok(db.prepare('SELECT 1 FROM card_state WHERE card_id=?').get(newCard))
  assert.equal((await wrongExam('replacement-repeat',[replacement])).result.mistakes_added,1)
  assert.equal(db.prepare('SELECT 1 FROM card_state WHERE card_id=?').get(newCard),undefined)
  assert.ok(db.prepare('SELECT 1 FROM review_log WHERE card_id=?').get(newCard))
  assert.deepEqual(db.prepare('SELECT * FROM card_state WHERE card_id IN (?,?) ORDER BY card_id').all(oldCard,userCard),beforeState)
})


test('active selectors exclude proven retired generated mistakes even when an older unmapped card is unsuspended',async()=>{
  const f=assessmentFixture(),db=f.DB.db
  const [retired,personal,active,wrongDeck]=f.rows.map(r=>r.id)
  const deck='mistakes-scope-test', otherDeck='other-mistake-deck'
  db.prepare("INSERT INTO decks(id,track_id,name,source,created_at) VALUES(?, 'scope-test','Mistakes','mistake',1)").run(deck)
  db.prepare("INSERT INTO decks(id,track_id,name,source,created_at) VALUES(?, 'scope-test','Other','mistake',1)").run(otherDeck)
  const card=(id,source='mistake',d=deck)=>db.prepare("INSERT INTO cards(id,deck_id,front,back,source,created_at) VALUES(?,?,?,'Answer',?,1)").run(id,d,id,source)
  const historical='m_'+retired, user='m_'+personal, current='m_'+active, wrong='m_'+wrongDeck, missing='m_missing-question'
  card(historical);card(user,'user');card(current);card(wrong,'mistake',otherDeck);card(missing)
  await reviewCard(f.env,historical,2,null)
  await reviewCard(f.env,user,2,null)
  await reviewCard(f.env,wrong,2,null)
  await reviewCard(f.env,missing,2,null)
  db.prepare('UPDATE questions SET active=0 WHERE id IN (?,?,?)').run(retired,personal,wrongDeck)
  assert.equal(db.prepare('SELECT suspended FROM cards WHERE id=?').get(historical).suspended,0)
  db.prepare('UPDATE card_state SET due=0').run()
  const state=db.prepare('SELECT * FROM card_state ORDER BY card_id').all(), logs=db.prepare('SELECT * FROM review_log ORDER BY id').all()
  const queue=await buildQueue(f.env,{track:'scope-test',limit:20,extraNew:20})
  assert.deepEqual(new Set(queue.cards.map(c=>c.id)),new Set([user,current,wrong,missing]))
  assert.equal(queue.due_total,3)
  const recommendations=await reviewRecommendations(f.env)
  assert.ok(!recommendations.some(c=>c.id===historical))
  assert.ok(recommendations.some(c=>c.id===user));assert.ok(recommendations.some(c=>c.id===missing));assert.ok(recommendations.some(c=>c.id===wrong))
  assert.deepEqual(await reviewRecommendations(f.env,historical),[])
  const call=async(path)=>{
    const r=await application.request('http://test/api'+path,{headers:{authorization:'Bearer fixture-token'}},{...f.env,APP_TOKEN:'fixture-token'})
    assert.equal(r.status,200);return r.json()
  }
  const tracks=await call('/tracks'), summary=tracks.find(t=>t.id==='scope-test')
  assert.equal(summary.cards,4);assert.equal(summary.due,3);assert.equal(summary.new_available,1)
  const detail=await call('/tracks/scope-test')
  assert.equal(detail.decks.find(d=>d.id===deck).cards,3)
  assert.equal(detail.decks.find(d=>d.id===otherDeck).cards,1)
  const deckView=await call('/decks/'+deck)
  assert.deepEqual(new Set(deckView.cards.map(c=>c.id)),new Set([user,current,missing]))
  const month=await call('/tracks/scope-test/month')
  assert.equal(month.decks.find(d=>d.id===deck).cards,3)
  assert.equal(month.decks.find(d=>d.id===otherDeck).cards,1)
  const today=await call('/today'), review=today.plan.find(s=>s.kind==='review')
  assert.equal(review.due,3);assert.equal(review.new_cards,1)

  await assert.rejects(reviewCard(f.env,historical,3,null),e=>e.status===409)
  await assert.rejects(resetCard(f.env,historical),e=>e.status===409)
  assert.deepEqual(db.prepare('SELECT * FROM card_state ORDER BY card_id').all(),state)
  assert.deepEqual(db.prepare('SELECT * FROM review_log ORDER BY id').all(),logs)
})
test('restoring a D1 backup does not restore external vector readiness or cloud consent', async () => {
  const source = semanticFixture()
  const doc = (await source.request('/knowledge/sources', {title:'Restore vector fixture',body:'Synthetic lexical evidence about databases'}, 'POST', source.extra)).json
  await enableSemantic(source)
  assert.equal(await processSemanticSource(source.workerEnv, doc.id), null)
  assert.equal((await source.request('/knowledge/semantic/status',undefined,'GET',source.extra)).json.ready,1)
  assert.ok(source.vectors.size > 0)
  await source.request('/knowledge/sources',{title:'Queued source',body:'Separate queued synthetic text'},'POST',source.extra)
  const auth = {authorization:'Bearer synthetic-test','content-type':'application/json'}
  const call = (f,path,body,extra={}) => application.request('http://test/api/'+path,{method:body?'POST':'GET',headers:auth,body:body?JSON.stringify(body):undefined},{...f.workerEnv,APP_TOKEN:'synthetic-test',...extra})
  const backup=await (await call(source,'export')).json()
  assert.ok(backup.tables.knowledge_vector_ids.length)
  assert.ok(backup.tables.knowledge_vector_jobs.some(j=>j.visible_revision===1))
  assert.ok(backup.tables.knowledge_vector_jobs.some(j=>j.state==='queued'))
  for(const policy of ['off','strict']){
    const target=semanticFixture()
    const restored=await call(target,'import',backup,{KNOWLEDGE_CONTENT_POLICY:policy})
    assert.equal(restored.status,200)
    assert.equal(target.vectors.size,0)
    assert.deepEqual(target.DB.db.prepare('SELECT * FROM knowledge_sources').all(),source.DB.db.prepare('SELECT * FROM knowledge_sources').all())
    assert.deepEqual(target.DB.db.prepare('SELECT * FROM knowledge_revisions').all(),source.DB.db.prepare('SELECT * FROM knowledge_revisions').all())
    const status=await (await call(target,'knowledge/semantic/status')).json()
    assert.equal(status.enabled,false)
    assert.equal(status.ready,0)
    assert.equal(target.DB.db.prepare('SELECT count(*) n FROM knowledge_vector_ids').get().n,0)
    assert.equal(target.DB.db.prepare('SELECT count(*) n FROM knowledge_vector_jobs').get().n,0)
    await recoverSemantic(target.workerEnv)
    assert.equal(target.sent.length,0)
    const hits=await (await call(target,'knowledge/search?q=databases',undefined,{KNOWLEDGE_CONTENT_POLICY:policy})).json()
    assert.equal(hits.length,policy==='off'?1:0)
    assert.equal(target.stats.embeddingCalls,0)
    assert.equal(target.stats.queries,0)
    assert.deepEqual(target.DB.db.prepare('PRAGMA foreign_key_check').all(),[])
    const receipt=await restored.json()
    assert.equal(receipt.semantic_reset,true)
    assert.equal(receipt.rows,Object.values(backup.tables).flat().length-backup.tables.knowledge_vector_ids.length-backup.tables.knowledge_vector_jobs.length-2)
    await enableSemantic(target)
    assert.ok(target.sent.length>0,'opting in again queues a rebuild')
  }
})

test('new cards follow the learning path, then decks outside it, and carry their extra examples',async()=>{
  const f=assessmentFixture(),db=f.DB.db
  // Created first and first by name, but outside the path: this is what used to come up first.
  const deck=(id,at)=>db.prepare("INSERT INTO decks(id,track_id,name,source,created_at) VALUES(?,'scope-test',?,'seed',?)").run(id,id,at)
  deck('a-adjectives',1);deck('b-late',2);deck('z-first',3)
  const card=(id,d,pos,extra=null)=>db.prepare("INSERT INTO cards(id,deck_id,front,back,position,source,created_at,extra) VALUES(?,?,?,'x',?,'seed',1,?)").run(id,d,id,pos,extra)
  card('adj','a-adjectives',0);card('late','b-late',0);card('hello-2','z-first',1);card('hello-1','z-first',0,JSON.stringify({use:'chào',literal:'từng chữ',examples:['Hallo! (Chào!)'],junk:1}))
  const lesson=(id,pos,d)=>db.prepare("INSERT INTO lessons(id,chapter_id,track_id,position,title,deck_id) VALUES(?,'chapter','scope-test',?,?,?)").run(id,pos,id,d)
  lesson('l2',2,'z-first');lesson('l3',3,'b-late');lesson('l4',4,'z-first')
  const {cards}=await buildQueue(f.env,{track:'scope-test',limit:20,extraNew:20})
  assert.deepEqual(cards.map(c=>c.id),['hello-1','hello-2','late','adj'])
  assert.deepEqual(cards[0].extra,{use:'chào',literal:'từng chữ',examples:['Hallo! (Chào!)']})
  assert.equal(cards[1].extra,null)
})
