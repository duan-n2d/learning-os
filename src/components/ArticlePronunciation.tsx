import { useEffect, useRef, useState } from 'react'
import { readAloud, stopReading } from '../lib/read-aloud'
import { speechLang, speechSegments } from '../lib/speech'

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
  const [recording, setRecording] = useState(false)
  const [recordingUrl, setRecordingUrl] = useState('')
  const recorder = useRef<MediaRecorder | null>(null)
  const stream = useRef<MediaStream | null>(null)
  const url = useRef('')
  const owner = useRef(Symbol('article-pronunciation')).current
  const mounted = useRef(true)
  useEffect(() => () => stopReading(owner), [articleId, owner])
  useEffect(() => {
    mounted.current = true
    return () => {
    mounted.current = false
    recorder.current?.stop()
    stream.current?.getTracks().forEach((track) => track.stop())
    if (url.current) URL.revokeObjectURL(url.current)
    }
  }, [])
  const lang = languages[trackId]
  if (!lang) return null
  const samples = examples[articleId] ?? []

  function playSegments(segments: ReturnType<typeof speechSegments>) {
    setError(readAloud(owner, segments, (e) => { if (e && mounted.current) setError(e) }).note)
  }

  function play(text: string) {
    const language = speechLang(lang)
    if (language) playSegments([{ text, lang: language }])
  }

  function playSelection() {
    playSegments(speechSegments([{ text: selection }], speechLang(trackId)))
  }

  async function startRecording() {
    if (!navigator.mediaDevices?.getUserMedia || typeof MediaRecorder === 'undefined') {
      setError('Trình duyệt này không hỗ trợ ghi âm. Bạn vẫn có thể nghe mẫu và luyện đọc.')
      return
    }
    try {
      const microphone = await navigator.mediaDevices.getUserMedia({ audio: true })
      stream.current = microphone
      const chunks: BlobPart[] = []
      const next = new MediaRecorder(microphone)
      next.ondataavailable = (event) => { if (event.data.size) chunks.push(event.data) }
      next.onstop = () => {
        microphone.getTracks().forEach((track) => track.stop())
        stream.current = null
        if (!mounted.current) return
        if (url.current) URL.revokeObjectURL(url.current)
        url.current = URL.createObjectURL(new Blob(chunks, { type: next.mimeType || 'audio/webm' }))
        setRecordingUrl(url.current)
        setRecording(false)
      }
      recorder.current = next
      next.start()
      setError('')
      setRecording(true)
    } catch {
      setError('Chưa truy cập được micro. Hãy kiểm tra quyền micro trong trình duyệt.')
    }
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
        <button type="button" className="btn" disabled={!selection} onClick={playSelection}>Nghe đoạn đã chọn</button>
      </div>
      <div className="article-pronunciation__selection">
        <span className="small">Tự ghi âm, nghe lại và so với mẫu. Bản ghi chỉ ở thiết bị này, không được tải lên hay chấm điểm.</span>
        <button type="button" className="btn" onClick={() => recording ? recorder.current?.stop() : void startRecording()} aria-pressed={recording}>
          {recording ? 'Dừng ghi âm' : 'Ghi âm để tự đối chiếu'}
        </button>
        {recordingUrl && <audio controls src={recordingUrl} aria-label="Nghe lại bản ghi của bạn" />}
      </div>
      {error && <p className="small" role="alert">{error}</p>}
    </section>
  )
}
