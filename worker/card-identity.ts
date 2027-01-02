import registry from '../content/identities/cards.json' with { type: 'json' }
import { type Env, HttpError } from './util'

export const retiredSeedCards = registry.retirements.map(row => row.id)
if (retiredSeedCards.some(id => !/^s_[a-f0-9]{16}$/.test(id))) throw Error('Invalid retired seed card ID')
export const retiredSeedCardPredicate = `NOT (c.source='seed' AND c.id IN (${retiredSeedCards.map(id => `'${id}'`).join(',')}))`
export const retiredSeedCardsJson = JSON.stringify(retiredSeedCards)
// Alias c is the selected card. Only a generated mistake with a real inactive
// question and its exact generated deck is excluded, even if not yet suspended.
// A missing question, wrong-deck or user-owned ID collision is not proof of retirement.
export const activeGeneratedMistakePredicate = `NOT (c.source='mistake' AND EXISTS(
  SELECT 1 FROM questions retired_q JOIN decks retired_d ON retired_d.id=c.deck_id
  WHERE retired_q.id=substr(c.id,3) AND c.id='m_'||retired_q.id AND retired_q.active=0
    AND retired_d.id='mistakes-'||retired_q.track_id AND retired_d.track_id=retired_q.track_id AND retired_d.source='mistake'
))`
export const activeCardIdentityPredicate = `(${retiredSeedCardPredicate}) AND (${activeGeneratedMistakePredicate})`

export async function assertCardNotRetired(env: Env, id: string) {
  if (id.startsWith('m_')) {
    const retiredMistake = await env.DB.prepare(`SELECT 1 FROM cards c WHERE c.id=?1 AND NOT (${activeGeneratedMistakePredicate})`).bind(id).first()
    if (retiredMistake) throw new HttpError(409, 'This historical mistake card is archived; its review history is retained.')
  }

  const mapping = registry.retirements.find(row => row.id === id)
  if (!mapping) return
  const card = await env.DB.prepare('SELECT source FROM cards WHERE id=?1').bind(id).first<{ source: string }>()
  if (card?.source === 'seed') throw new HttpError(409, `Thẻ này đã được lưu trữ để giữ lịch sử. Học thẻ chuẩn ${mapping.canonical_id}; không gộp hoặc đặt lại lịch ôn cũ.`)
}

/** New cards follow the learning path: a deck comes up at the first lesson that uses it, decks outside the path last. */
export const DECK_ORDER_JOIN = `LEFT JOIN (
           SELECT l.deck_id, min(ch.position * 1000 + l.position) AS pos
           FROM lessons l JOIN chapters ch ON ch.id = l.chapter_id WHERE l.deck_id IS NOT NULL GROUP BY l.deck_id
         ) o ON o.deck_id = d.id`
