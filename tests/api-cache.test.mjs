import assert from 'node:assert/strict'
import { readFile } from 'node:fs/promises'
import { stripTypeScriptTypes } from 'node:module'
import { test } from 'node:test'
const cacheUrl = new URL('../src/lib/request-cache.ts', import.meta.url).href
const source = (await readFile(new URL('../src/lib/api.ts', import.meta.url), 'utf8')).replace("'./request-cache'", JSON.stringify(cacheUrl))
const { api, setToken, invalidateApiCache, setUnauthorizedHandler, getToken } = await import('data:text/javascript;base64,' + Buffer.from(stripTypeScriptTypes(source)).toString('base64'))
const storage = new Map()
globalThis.localStorage = { getItem: k => storage.get(k) ?? null, setItem: (k,v) => storage.set(k,v), removeItem: k => storage.delete(k) }

test('GET cache deduplicates network calls and a successful write refreshes progress', async () => {
  invalidateApiCache(); let calls = 0, progress = 0
  globalThis.fetch = async (_, init) => { calls++; if (init.method === 'PUT') progress++; return Response.json({ progress }) }
  const init = { cacheMs: 15000 }
  const [a,b] = await Promise.all([api('/learn', init), api('/learn', init)])
  assert.equal(calls, 1); assert.deepEqual(a,b)
  await api('/learn/x/progress', { method:'PUT', body:{} })
  assert.equal((await api('/learn', init)).progress, 1); assert.equal(calls, 3)
})
test('logout/login and explicit identity tokens cannot reuse another identity response', async () => {
  globalThis.fetch = async (_, init) => Response.json({ identity: init.headers.Authorization })
  setToken('alice'); assert.equal((await api('/tracks',{cacheMs:1000})).identity,'Bearer alice')
  setToken(null); setToken('bob'); assert.equal((await api('/tracks',{cacheMs:1000})).identity,'Bearer bob')
  assert.equal((await api('/tracks',{cacheMs:1000,token:'alice'})).identity,'Bearer alice')
})
test('aborting a caller cannot cancel another request', async () => {
  invalidateApiCache(); let calls=0
  globalThis.fetch = async (_, init) => { calls++; if(init.signal?.aborted) throw Error('aborted'); return Response.json({ok:true}) }
  const controller = new AbortController();controller.abort()
  const result = await Promise.allSettled([api('/learn',{cacheMs:1000,signal:controller.signal}),api('/learn',{cacheMs:1000})])
  assert.equal(result[0].status,'rejected');assert.equal(result[1].status,'fulfilled');assert.equal(calls,2)
})
test('error responses are not cached', async () => {
  invalidateApiCache(); let calls=0
  globalThis.fetch = async () => ++calls===1 ? Response.json({error:'retry'},{status:503}) : Response.json({ok:true})
  await assert.rejects(api('/learn',{cacheMs:1000}))
  assert.deepEqual(await api('/learn',{cacheMs:1000}),{ok:true});assert.equal(calls,2)
})


test('a late 401 from a prior login does not log out the current session', async () => {
  let notifications = 0
  setUnauthorizedHandler(() => { notifications++; setToken(null) })
  let finish
  globalThis.fetch = () => new Promise(resolve => { finish = resolve })
  setToken('old')
  const old = api('/learn')
  setToken('new')
  finish(Response.json({error:'expired'},{status:401}))
  await assert.rejects(old, e => e.status === 401)
  assert.equal(notifications,0)
  assert.equal(getToken(),'new')
})

test('a late 401 cannot log out a new session with the same token', async () => {
  let notifications = 0
  setUnauthorizedHandler(() => { notifications++; setToken(null) })
  let finish
  globalThis.fetch = () => new Promise(resolve => { finish = resolve })
  setToken('same')
  const old = api('/learn')
  setToken(null)
  setToken('same')
  finish(Response.json({error:'expired'},{status:401}))
  await assert.rejects(old, e => e.status === 401)
  assert.equal(notifications,0)
  assert.equal(getToken(),'same')
})

test('cached requests use the identity captured when invoked, not a later login', async () => {
  setToken('old')
  const credentials = []
  globalThis.fetch = async (_, init) => { credentials.push(init.headers.Authorization); return Response.json({identity:init.headers.Authorization}) }
  const old = api('/learn',{cacheMs:1000})
  setToken('new')
  await assert.rejects(old, e => e.status === 0)
  assert.equal((await api('/learn',{cacheMs:1000})).identity,'Bearer new')
  assert.deepEqual(credentials,['Bearer old','Bearer new'])
})

test('current implicit 401 notifies, explicit credential checks do not', async () => {
  let notifications = 0
  setUnauthorizedHandler(() => { notifications++; setToken(null) })
  setToken('current')
  globalThis.fetch = async () => Response.json({error:'expired'},{status:401})
  await assert.rejects(api('/auth/check',{token:'candidate'}), e => e.status === 401)
  assert.equal(notifications,0)
  assert.equal(getToken(),'current')
  await assert.rejects(api('/auth/check',{token:''}), e => e.status === 401)
  assert.equal(notifications,0)
  await assert.rejects(api('/learn'), e => e.status === 401)
  assert.equal(notifications,1)
  assert.equal(getToken(),null)
})

test('explicit and implicit cached calls with the same token have separate auth behavior', async () => {
  let calls = 0, notifications = 0
  setUnauthorizedHandler(() => { notifications++; setToken(null) })
  setToken('shared')
  globalThis.fetch = async () => { calls++; return Response.json({error:'expired'},{status:401}) }
  const results = await Promise.allSettled([
    api('/learn',{cacheMs:1000,token:'shared'}),
    api('/learn',{cacheMs:1000}),
  ])
  assert.equal(calls,2)
  assert.deepEqual(results.map(r => r.status),['rejected','rejected'])
  assert.equal(notifications,1)
  assert.equal(getToken(),null)
})

test('late settings success cannot apply a prior session theme', async () => {
  let finish
  let theme = 'new'
  globalThis.fetch = () => new Promise(resolve => { finish = resolve })
  setToken('old')
  const effect = api('/settings').then(s => { theme = s.theme })
  setToken(null)
  setToken('new')
  finish(Response.json({theme:'old'}))
  await assert.rejects(effect, e => e.status === 0)
  assert.equal(theme,'new')
})

test('late chat create cannot continue a multi-step mutation with the next login', async () => {
  let finish, calls = 0
  globalThis.fetch = () => {
    calls++
    return new Promise(resolve => { finish = resolve })
  }
  setToken('same')
  const send = api('/chat/threads',{body:{track_id:'x'}})
    .then(thread => api('/chat/threads/'+thread.id+'/messages',{body:{content:'old question'}}))
  setToken(null)
  setToken('same')
  globalThis.fetch = async () => { calls++; return Response.json({ok:true}) }
  finish(Response.json({id:'old-thread'}))
  await assert.rejects(send, e => e.status === 0)
  assert.equal(calls,1)
})

test('explicit credential checks remain independent of local login changes', async () => {
  let finish
  globalThis.fetch = () => new Promise(resolve => { finish=resolve })
  setToken('old')
  const check = api('/auth/check',{token:'candidate'})
  setToken('new')
  finish(Response.json({ok:true}))
  assert.deepEqual(await check,{ok:true})
})


test('late write rejects its continuation but invalidates the shared backend cache', async () => {
  let finish, progress = 0, calls = 0
  globalThis.fetch = async (_, init) => {
    if (init.method === 'PUT') return new Promise(resolve => { finish = resolve })
    calls++
    return Response.json({progress})
  }
  setToken('old')
  const pending = api('/learn/progress',{method:'PUT',body:{}})
  setToken('new')
  assert.equal((await api('/learn',{cacheMs:1000})).progress,0)
  progress=1
  finish(Response.json({progress}))
  await assert.rejects(pending,e => e.status === 0)
  assert.equal((await api('/learn',{cacheMs:1000})).progress,1)
  assert.equal(calls,2)
})
