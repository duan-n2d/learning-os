import assert from 'node:assert/strict'
import { test } from 'node:test'
import { readAloud, stopReading, stopAllReading } from '../src/lib/read-aloud.ts'
import { pickVoice } from '../src/lib/speech.ts'

const local = { lang: 'de-DE', name: 'Device', default: false, localService: true }
const cloud = { lang: 'de-DE', name: 'Google Natural', default: true, localService: false }
const unknown = { lang: 'de-DE', name: 'Unknown', default: true }
const vi = { lang: 'vi-VN', name: 'Local VI', default: false, localService: true }
const a = Symbol('selection'), b = Symbol('article')
const chunk = (text = 'synthetic only', lang = 'de-DE') => ({ text, lang })
function mock(voices) {
  const spoken = [], created = []
  let cancel = 0
  globalThis.SpeechSynthesisUtterance = class {
    constructor(text) { this.text = text; this.voice = null; created.push(this) }
  }
  globalThis.window = { speechSynthesis: {
    getVoices: () => voices,
    speak: (u) => spoken.push(u),
    cancel: () => { cancel++; for (const u of spoken) u.onerror?.({ error: 'canceled' }) },
  } }
  return { spoken, created, cancels: () => cancel }
}
test('no remote, unknown, or browser-default voice; no utterance constructed for protected text', () => {
  stopAllReading()
  assert.equal(pickVoice([cloud, unknown, local], 'de-DE'), local)
  assert.equal(pickVoice([{...local, lang:'zh-MO'}, {...local, lang:'zh-Hant-HK'}, {...local, lang:'zh-CN', name:'Cantonese'}], 'zh-CN'), null)
  for (const voices of [[], [cloud], [unknown], [vi]]) {
    const m = mock(voices)
    const result = readAloud(a, [chunk()])
    assert.equal(result.started, false)
    assert.ok(result.note)
    assert.equal(m.created.length, 0)
    assert.equal(m.spoken.length, 0)
    assert.equal(m.cancels(), 0)
  }
})
test('mixed missing languages never create an utterance with default voice', () => {
  stopAllReading()
  const m = mock([cloud, local])
  let done = 0
  const result = readAloud(a, [chunk('de'), chunk('private', 'vi-VN')], () => done++)
  assert.equal(result.started, true)
  assert.ok(result.note)
  assert.deepEqual(m.created.map(u => [u.text, u.voice]), [['de', local]])
  m.spoken[0].onend()
  assert.equal(done, 1)
})
test('selection close cannot cancel article, or cancel active owner without notifying', () => {
  stopAllReading()
  const m = mock([local])
  let article = 0
  readAloud(b, [chunk()], () => article++)
  stopReading(a)
  assert.equal(m.cancels(), 0)
  assert.equal(article, 0)
  stopReading(b)
  assert.equal(m.cancels(), 1)
  assert.equal(article, 1)
  m.spoken[0].onerror({ error: 'interrupted' })
  assert.equal(article, 1)
})
test('starting another owner settles old run once, and late canceled/end events cannot touch new run', () => {
  stopAllReading()
  const m = mock([local])
  let toolbar = 0, article = 0
  readAloud(a, [chunk('first')], () => toolbar++)
  const first = m.spoken[0]
  readAloud(b, [chunk('second')], () => article++)
  assert.equal(toolbar, 1)
  assert.equal(article, 0)
  first.onerror({ error: 'canceled' })
  first.onend()
  stopReading(a)
  assert.equal(article, 0)
  m.spoken[1].onend()
  assert.equal(article, 1)
  assert.equal(toolbar, 1)
})
test('same owner restart and external interruption always settle once; route cleanup stops active run', () => {
  stopAllReading()
  const m = mock([local])
  let first = 0, second = 0, third = 0
  readAloud(a, [chunk('first')], () => first++)
  readAloud(a, [chunk('second')], () => second++)
  assert.equal(first, 1)
  m.spoken[1].onerror({error:'interrupted'})
  assert.equal(second, 1)
  m.spoken[1].onend()
  assert.equal(second, 1)
  readAloud(b, [chunk('third')], () => third++)
  stopAllReading()
  assert.equal(third, 1)
})
test('missing local voice does not interrupt another owner', () => {
  stopAllReading()
  const m = mock([local])
  let done = 0
  readAloud(b, [chunk()], () => done++)
  assert.equal(readAloud(a,[chunk('private','vi-VN')]).started,false)
  assert.equal(done,0)
  assert.equal(m.cancels(),0)
  stopReading(b)
})
