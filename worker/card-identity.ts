import registry from '../content/identities/cards.json' with { type: 'json' }
import { type Env, HttpError } from './util'

export const retiredSeedCards = registry.retirements.map(row => row.id)
if (retiredSeedCards.some(id => !/^s_[a-f0-9]{16}$/.test(id))) throw Error('Invalid retired seed card ID')
export const retiredSeedCardPredicate = `NOT (c.source='seed' AND c.id IN (${retiredSeedCards.map(id => `'${id}'`).join(',')}))`
export const retiredSeedCardsJson = JSON.stringify(retiredSeedCards)
export async function assertCardNotRetired(env: Env, id: string) {
  const mapping = registry.retirements.find(row => row.id === id)
  if (!mapping) return
  const card = await env.DB.prepare('SELECT source FROM cards WHERE id=?1').bind(id).first<{ source: string }>()
  if (card?.source === 'seed') throw new HttpError(409, `Thẻ này đã được lưu trữ để giữ lịch sử. Học thẻ chuẩn ${mapping.canonical_id}; không gộp hoặc đặt lại lịch ôn cũ.`)
}
