import assert from 'node:assert/strict'
import { readFile } from 'node:fs/promises'
import { stripTypeScriptTypes } from 'node:module'
import { test } from 'node:test'
const cacheUrl = new URL('../src/lib/request-cache.ts', import.meta.url).href
const source = (await readFile(new URL('../src/lib/api.ts', import.meta.url), 'utf8')).replace("'./request-cache'", JSON.stringify(cacheUrl))
const { api, setToken, invalidateApiCache } = await import('data:text/javascript;base64,' + Buffer.from(stripTypeScriptTypes(source)).toString('base64'))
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
