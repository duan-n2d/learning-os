import registry from '../content/identities/cards.json' with { type: 'json' }
import { type Env, HttpError } from './util'

export const retiredSeedCards = registry.retirements.map(row => row.id)
if (retiredSeedCards.some(id => !/^s_[a-f0-9]{16}$/.test(id))) throw Error('Invalid retired seed card ID')
export const retiredSeedCardPredicate = `NOT (c.source='seed' AND c.id IN (${retiredSeedCards.map(id => `'${id}'`).join(',')}))`
export const retiredSeedCardsJson = JSON.stringify(retiredSeedCards)
export async function assertCardNotRetired(env: Env, id: string) {
  if (id.startsWith('m_')) {
    const retiredMistake = await env.DB.prepare(`SELECT 1 FROM cards c JOIN decks d ON d.id=c.deck_id JOIN questions q ON q.id=substr(c.id,3)
      WHERE c.id=?1 AND c.source='mistake' AND d.source='mistake' AND d.id='mistakes-'||q.track_id AND d.track_id=q.track_id AND q.active=0`).bind(id).first()
    if (retiredMistake) throw new HttpError(409, 'This historical mistake card is archived; its review history is retained.')
  }

  const mapping = registry.retirements.find(row => row.id === id)
  if (!mapping) return
  const card = await env.DB.prepare('SELECT source FROM cards WHERE id=?1').bind(id).first<{ source: string }>()
  if (card?.source === 'seed') throw new HttpError(409, `Thẻ này đã được lưu trữ để giữ lịch sử. Học thẻ chuẩn ${mapping.canonical_id}; không gộp hoặc đặt lại lịch ôn cũ.`)
}
