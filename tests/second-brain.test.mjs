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
const { knowledgeApi, splitKnowledge, searchExpression } = await import('../worker/knowledge.ts')
const { brainApi, parseBrainAction } = await import('../worker/brain.ts')
const { Hono } = await import('hono')
const { HttpError } = await import('../worker/util.ts')
const { chatApi } = await import('../worker/chat.ts')
const { default: application } = await import('../worker/index.ts')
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
      bind(...args) { bindings = args; return this },
      async all() { return { results: db.prepare(sql).all(params()) } },
      async first() { return db.prepare(sql).get(params()) ?? null },
      async run() { const out=db.prepare(sql).run(params()); return { meta: {last_row_id:Number(out.lastInsertRowid),changes:Number(out.changes)} } },
    }
  }
  async batch(statements) {
    this.db.exec('BEGIN')
    try { const out = []; for (const s of statements) out.push(await s.run()); this.db.exec('COMMIT'); return out }
    catch (e) { this.db.exec('ROLLBACK'); throw e }
  }
}
function fixture() {
  const DB = new D1()
  const app = new Hono()
  app.onError((e,c) => c.json({ error: e.message }, e instanceof HttpError ? e.status : 500))
  app.route('/', knowledgeApi); app.route('/', brainApi); app.route('/', chatApi)
  const env = { DB }
  const request = async (path, body, method = body === undefined ? 'GET' : 'POST', extra = {}) => {
    const res = await app.request('http://test' + path, { method, headers: { 'content-type':'application/json' }, ...(body === undefined ? {} : { body: JSON.stringify(body) }) }, { ...env, ...extra })
    return { status: res.status, json: await res.json() }
  }
  return { DB, env, request }
}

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
  const env={DB,APP_TOKEN:'test-secret'}
  const req=async (path,body,token='test-secret') => {
    const r=await application.request('http://test/api'+path,{method:body===undefined?'GET':'POST',headers:{authorization:'Bearer '+token,'content-type':'application/json'},...(body===undefined?{}:{body:JSON.stringify(body)})},env)
    return {status:r.status,json:await r.json()}
  }
  assert.equal((await req('/knowledge',undefined,'wrong')).status,401)
  assert.equal((await req('/brain/run',{question:'x',mode:'cloud'},'wrong')).status,401)
  await req('/knowledge/sources',{title:'Backup knowledge',body:'Knowledge restore evidence'})
  DB.db.exec("INSERT INTO settings(key,value) VALUES ('ai_key_groq','private-key');")
  const backup=await req('/export')
  assert.equal(backup.status,200)
  assert.equal(backup.json.tables.knowledge_sources.length,1)
  assert.equal(backup.json.tables.knowledge_revisions.length,1)
  assert.ok(!JSON.stringify(backup.json).includes('private-key'))
  // Restore into the same DB twice to exercise FTS trigger behavior under replacement.
  for (let i=0;i<2;i++) {
    assert.equal((await req('/import',backup.json)).status,200)
    assert.equal((await req('/knowledge/search?q=restore')).json.length,1)
    assert.deepEqual(DB.db.prepare('PRAGMA foreign_key_check').all(),[])
    DB.db.exec("INSERT INTO knowledge_fts(knowledge_fts,rank) VALUES ('integrity-check',1)")
  }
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
})
