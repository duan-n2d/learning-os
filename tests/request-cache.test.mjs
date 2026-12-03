import assert from 'node:assert/strict'
import { test } from 'node:test'
import { createRequestCache } from '../src/lib/request-cache.ts'

test('concurrent GETs share one load and cached values cannot be mutated by callers', async () => {
  const cache = createRequestCache(); let calls = 0
  const load = async () => { calls++; return { rows: [1] } }
  const [a, b] = await Promise.all([cache.get('a', load, 1000), cache.get('a', load, 1000)])
  a.rows.push(2)
  assert.deepEqual(b.rows, [1]); assert.equal(calls, 1)
  assert.deepEqual((await cache.get('a', load, 1000)).rows, [1])
})
test('expiry and explicit invalidation request fresh values', async () => {
  let now = 0, calls = 0; const cache = createRequestCache(100, () => now)
  const load = async () => ++calls
  assert.equal(await cache.get('a', load, 10), 1)
  now = 10; assert.equal(await cache.get('a', load, 10), 2)
  cache.clear(); assert.equal(await cache.get('a', load, 10), 3)
})
test('request that started before invalidation cannot populate the new cache', async () => {
  const cache = createRequestCache(); let release
  const old = cache.get('a', () => new Promise(r => { release = r }), 1000)
  await Promise.resolve(); cache.clear()
  assert.equal(await cache.get('a', async () => 'fresh', 1000), 'fresh')
  release('old'); assert.equal(await old, 'old')
  assert.equal(await cache.get('a', async () => 'wrong', 1000), 'fresh')
})
test('failed requests are retried, bounded eviction and identity keys stay separate', async () => {
  const cache = createRequestCache(1)
  await assert.rejects(cache.get('a', async () => { throw Error('offline') }, 1000))
  assert.equal(await cache.get('a', async () => 'A', 1000), 'A')
  assert.equal(await cache.get('b', async () => 'B', 1000), 'B')
  assert.equal(await cache.get('a', async () => 'new A', 1000), 'new A')
})
