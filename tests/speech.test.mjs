import assert from 'node:assert/strict'
import { test } from 'node:test'
import { pickVoice, speechLang, speechSegments } from '../src/lib/speech.ts'

const read = (text, hint = null, marked = false) => speechSegments([{ text, marked }], hint).map((s) => [s.lang, s.text])
const langs = (text, hint, marked) => read(text, hint, marked).map(([lang]) => lang)

test('a whole passage in one language is read in that language', () => {
  assert.deepEqual(langs('Leider ist das Licht kaputt, aber ich habe schon ein neues gekauft.', 'de-DE'), ['de-DE'])
  assert.deepEqual(langs("On se retrouve à 18 h devant l'entrée.", 'fr-FR'), ['fr-FR'])
  assert.deepEqual(langs('Bạn đã mượn xe đạp của anh hàng xóm.', 'de-DE'), ['vi-VN'])
  assert.deepEqual(langs('The library is closed on Monday.', 'en-US'), ['en-US'])
  assert.deepEqual(langs('她在睡觉。', 'zh-CN'), ['zh-CN'])
})

test('single words follow the course language unless they are plain Vietnamese', () => {
  assert.deepEqual(langs('Fahrrad', 'de-DE'), ['de-DE'])
  assert.deepEqual(langs('Fermée', 'fr-FR'), ['fr-FR'])
  assert.deepEqual(langs('ba tranh', 'fr-FR'), ['vi-VN'])
  // "bis" also fits a Vietnamese syllable; emphasis in the lesson marks it as the taught word.
  assert.deepEqual(langs('nach', 'de-DE', true), ['de-DE'])
  assert.deepEqual(langs('latency', null), ['en-US'])
})

test('mixed selections switch voice at the right place', () => {
  assert.deepEqual(read('Hallo Felix, wann bist du zu Hause?\nChào Felix, khi nào cậu ở nhà?', 'de-DE'), [
    ['de-DE', 'Hallo Felix, wann bist du zu Hause?'],
    ['vi-VN', 'Chào Felix, khi nào cậu ở nhà?'],
  ])
  assert.deepEqual(speechSegments([{ text: 'Chữ ' }, { text: 'Leider', marked: true }, { text: ' (tiếc là) nối hai ý.' }], 'de-DE').map((s) => s.lang), ['vi-VN', 'de-DE', 'vi-VN'])
  assert.deepEqual(langs('Fermée le dimanche (đóng cửa Chủ nhật)', 'fr-FR'), ['fr-FR', 'vi-VN'])
})

test('Chinese is read from the characters; pinyin beside them is skipped', () => {
  assert.deepEqual(read('喝茶 (hē chá).', 'zh-CN'), [['zh-CN', '喝茶.']])
  assert.deepEqual(read('她在睡觉。(Tā zài shuìjiào.) Cô ấy đang ngủ.', 'zh-CN'), [['zh-CN', '她在睡觉。'], ['vi-VN', 'Cô ấy đang ngủ.']])
  assert.deepEqual(langs('茶 (trà)', 'zh-CN'), ['zh-CN', 'vi-VN'])
  assert.deepEqual(langs('hē chá', 'zh-CN'), ['zh-CN'])
})

test('clear evidence beats a wrong course hint', () => {
  assert.deepEqual(langs('Nous avons le livre et la table est dans la maison.', 'de-DE'), ['fr-FR'])
})

test('nothing readable gives no segment, and long text is cut below the online voice limit', () => {
  assert.deepEqual(read('— 12:30 …', 'de-DE'), [])
  const long = 'Ich habe heute keine Zeit, aber morgen komme ich gern. '.repeat(20)
  const parts = speechSegments([{ text: long }], 'de-DE')
  assert.ok(parts.length > 1 && parts.every((p) => p.text.length <= 180 && p.lang === 'de-DE'))
  assert.equal(parts.map((p) => p.text).join(' '), long.trim())
})

test('a voice of another language never stands in', () => {
  const voices = [
    { lang: 'en-US', name: 'Microsoft David', default: true, localService: true },
    { lang: 'zh-HK', name: 'Google 粤語（香港）', default: false, localService: true },
    { lang: 'zh-CN', name: 'Google 普通话（中国大陆）', default: false, localService: true },
    { lang: 'de_DE', name: 'Anna', default: false, localService: true },
  ]
  assert.equal(pickVoice(voices, 'vi-VN'), null)
  assert.equal(pickVoice(voices, 'de-DE').name, 'Anna')
  assert.equal(pickVoice(voices, 'zh-CN').lang, 'zh-CN')
  assert.equal(pickVoice(voices.slice(0, 2), 'zh-CN'), null)
  assert.equal(speechLang('zh-Hans'), 'zh-CN')
  assert.equal(speechLang('ai-eng'), null)
})
