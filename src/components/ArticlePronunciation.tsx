import { useState } from 'react'
import { speak } from './bits'

type Example = { text: string; ipa?: string; note: string }

const languages: Record<string, string> = { en: 'en-US', fr: 'fr-FR', de: 'de-DE', zh: 'zh-CN' }

const examples: Record<string, Example[]> = {
  'fr/prononciation-liaison-nasales': [
    { text: 'petit', ipa: '/pə.ti/', note: 't cuối câm' },
    { text: 'petite', ipa: '/pə.tit/', note: 't cuối được đọc' },
    { text: 'vin', ipa: '/vɛ̃/', note: 'âm mũi /ɛ̃/' },
    { text: 'vent', ipa: '/vɑ̃/', note: 'âm mũi /ɑ̃/' },
    { text: 'vont', ipa: '/vɔ̃/', note: 'âm mũi /ɔ̃/' },
    { text: 'bon', ipa: '/bɔ̃/', note: 'âm mũi' },
    { text: 'bonne', ipa: '/bɔn/', note: 'âm miệng và /n/' },
    { text: 'tu', ipa: '/ty/', note: 'môi tròn, lưỡi phía trước' },
    { text: 'tout', ipa: '/tu/', note: 'đối chiếu với tu' },
  ],
  'fr/liaison-enchainement-et-pratique-a1': [
    { text: 'les amis', ipa: '/le.za.mi/', note: 'liaison /z/' },
    { text: 'nous avons', ipa: '/nu.za.vɔ̃/', note: 'liaison /z/' },
    { text: 'vous avez', ipa: '/vu.za.ve/', note: 'liaison /z/' },
    { text: 'il a', ipa: '/i.la/', note: 'enchaînement /l/' },
    { text: 'une amie', ipa: '/y.na.mi/', note: 'enchaînement /n/' },
    { text: 'un ami', ipa: '/œ̃.na.mi/', note: 'liaison /n/' },
  ],
  'de/pronunciation-spelling': [
    { text: 'schon', note: 'không có Umlaut' },
    { text: 'schön', note: 'nghe âm ö' },
    { text: 'Stadt', ipa: '/ʃtat/', note: 'a ngắn' },
    { text: 'Staat', ipa: '/ʃtaːt/', note: 'a dài' },
    { text: 'ich', ipa: '/ɪç/', note: 'âm ch' },
    { text: 'Tag', ipa: '/taːk/', note: 'phụ âm cuối' },
  ],
  'zh/tones-and-tone-change': [
    { text: '妈', ipa: 'mā', note: 'thanh 1' },
    { text: '麻', ipa: 'má', note: 'thanh 2' },
    { text: '马', ipa: 'mǎ', note: 'thanh 3' },
    { text: '骂', ipa: 'mà', note: 'thanh 4' },
    { text: '你好', ipa: 'nǐ hǎo', note: 'nghe biến điệu khi đọc liền' },
  ],
}

export function ArticlePronunciation({ articleId, trackId, selection }: { articleId: string; trackId: string; selection: string }) {
  const [error, setError] = useState('')
  const lang = languages[trackId]
  if (!lang) return null
  const samples = examples[articleId] ?? []

  function play(text: string) {
    setError(speak(text, lang) ? '' : 'Trình duyệt này không hỗ trợ đọc văn bản. Hãy thử trình duyệt có Speech Synthesis.')
  }

  return (
    <section className="article-pronunciation" aria-label="Luyện nghe và phát âm">
      <h2>Luyện nghe và phát âm</h2>
      <p className="small muted">Nghe giọng tổng hợp của thiết bị, đọc theo rồi so với IPA trong bài. Giọng đọc có thể khác nhau theo trình duyệt và không chấm phát âm của bạn.</p>
      {samples.length > 0 && (
        <div className="article-pronunciation__samples">
          {samples.map((sample) => (
            <button key={sample.text} type="button" className="article-pronunciation__sample" onClick={() => play(sample.text)} aria-label={`Nghe phát âm ${sample.text}`}>
              <span aria-hidden="true">🔊</span> <strong lang={lang}>{sample.text}</strong>
              {sample.ipa && <span className="small">{sample.ipa}</span>}
              <span className="small muted">{sample.note}</span>
            </button>
          ))}
        </div>
      )}
      <div className="article-pronunciation__selection">
        <span className="small">{selection ? `Đã chọn: ${selection}` : 'Bôi đen một từ hoặc cụm từ trong bài để nghe thêm.'}</span>
        <button type="button" className="btn" disabled={!selection} onClick={() => play(selection)}>Nghe đoạn đã chọn</button>
      </div>
      {error && <p className="small" role="alert">{error}</p>}
    </section>
  )
}
