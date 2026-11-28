import { useEffect, useRef, useState, type DragEvent } from 'react'
import { Link } from 'react-router'
import type { ImportRecord, TrackDetail, TrackSummary, UploadKind, UploadPreview } from '../../shared/types'
import { Card, Page, PageHeader } from '../components/Page'
import { Failure, InlineError } from '../components/bits'
import { api, errMsg } from '../lib/api'
import { useApi, useTitle } from '../lib/hooks'
import { agoText } from '../lib/format'

const KIND_LABEL: Record<UploadKind, string> = { cards: 'Thẻ ghi nhớ', questions: 'Câu hỏi', article: 'Bài đọc' }

const TEMPLATES: { file: string; label: string; text: string }[] = [
  {
    file: 'mau-the.csv',
    label: 'Mẫu thẻ (CSV)',
    text:
      'front,back,reading,han_viet,example,tags,deck\n' +
      'der Tisch,"cái bàn · Pl.: die Tische",/tɪʃ/,,"Der Tisch ist neu. (Cái bàn mới.)","noun;a1",Từ vựng của tôi\n' +
      '学习,học tập,xuéxí,HỌC TẬP,"我每天学习汉语。(Mỗi ngày tôi học tiếng Trung.)",hsk2,Từ vựng của tôi\n',
  },
  {
    file: 'mau-cau-hoi.yaml',
    label: 'Mẫu câu hỏi (YAML)',
    text:
      'domain: grammar\n' +
      'questions:\n' +
      '  - type: single\n' +
      '    difficulty: 2\n' +
      '    stem: She ___ in Hanoi since 2019.\n' +
      '    options: [lives, has lived, is living, lived]\n' +
      '    answer: 1\n' +
      '    explanation: "since + mốc thời gian nên dùng hiện tại hoàn thành."\n' +
      '  - type: text\n' +
      "    stem: \"Past participle of 'write': ___\"\n" +
      '    answer: [written]\n' +
      '    explanation: "write, wrote, written."\n',
  },
  {
    file: 'mau-bai-doc.md',
    label: 'Mẫu bài đọc (Markdown)',
    text:
      '---\n' +
      'title: Ghi chú về thì hiện tại hoàn thành\n' +
      'summary: Một câu tóm tắt hiện trong danh sách.\n' +
      'category: Ngữ pháp\n' +
      'level: B1\n' +
      'tags: [thì, ngữ pháp]\n' +
      '---\n\n' +
      '# Thì hiện tại hoàn thành\n\n' +
      'Nội dung viết bằng Markdown: tiêu đề, danh sách, bảng, khối code.\n\n' +
      '## Khi nào dùng\n\n- Hành động bắt đầu trong quá khứ và còn liên quan hiện tại.\n',
  },
]

function download(name: string, text: string) {
  const url = URL.createObjectURL(new Blob([text], { type: 'text/plain;charset=utf-8' }))
  const a = document.createElement('a')
  a.href = url
  a.download = name
  a.click()
  URL.revokeObjectURL(url)
}

export function UploadsScreen() {
  useTitle('Nhập nội dung')
  const tracks = useApi<TrackSummary[]>('/tracks')
  const history = useApi<ImportRecord[]>('/uploads')
  const fileInput = useRef<HTMLInputElement>(null)
  const [filename, setFilename] = useState('')
  const [content, setContent] = useState('')
  const [kind, setKind] = useState<'auto' | UploadKind>('auto')
  const [trackId, setTrackId] = useState('')
  const [deckId, setDeckId] = useState('')
  const [newDeck, setNewDeck] = useState('')
  const [domain, setDomain] = useState('')
  const [pv, setPv] = useState<UploadPreview | null>(null)
  const [pvErr, setPvErr] = useState<string | null>(null)
  const [busy, setBusy] = useState(false)
  const [done, setDone] = useState<string | null>(null)
  const [err, setErr] = useState<string | null>(null)
  const [drag, setDrag] = useState(false)
  const detail = useApi<TrackDetail>(trackId ? `/tracks/${trackId}` : null)

  const payload = { filename: filename || 'dán-văn-bản.txt', content, kind: kind === 'auto' ? '' : kind, track_id: trackId, deck_id: deckId, new_deck: newDeck, domain }

  // Preview whenever the file or the target changes.
  useEffect(() => {
    if (!content.trim()) {
      setPv(null)
      return
    }
    let live = true
    const t = setTimeout(() => {
      api<UploadPreview>('/uploads/preview', { body: payload })
        .then((r) => {
          if (live) {
            setPv(r)
            setPvErr(null)
          }
        })
        .catch((e) => live && setPvErr(errMsg(e)))
    }, 350)
    return () => {
      live = false
      clearTimeout(t)
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [content, filename, kind, trackId, deckId, newDeck, domain])

  async function readFile(f: File | undefined) {
    if (!f) return
    setDone(null)
    setErr(null)
    if (f.size > 1_000_000) {
      setErr('File lớn hơn 1 MB. Hãy chia nhỏ file rồi nhập từng phần.')
      return
    }
    setFilename(f.name)
    setContent(await f.text())
  }

  function onDrop(e: DragEvent) {
    e.preventDefault()
    setDrag(false)
    void readFile(e.dataTransfer.files?.[0])
  }

  const effKind = pv?.kind ?? null
  const missing =
    !trackId
      ? 'Chọn lộ trình ở bên dưới.'
      : effKind === 'cards' && pv?.needs.deck && !deckId && !newDeck.trim()
        ? 'Chọn bộ thẻ có sẵn hoặc đặt tên cho bộ thẻ mới.'
        : effKind === 'questions' && pv?.needs.domain && !domain.trim()
          ? 'Nhập tên phần thi cho các câu hỏi.'
          : null
  const canSend = !!pv && pv.errors.length === 0 && pv.valid > 0 && !missing && !busy

  async function commit() {
    setBusy(true)
    setErr(null)
    setDone(null)
    try {
      const r = await api<{ counts: ImportRecord['counts'] }>('/uploads', { body: payload })
      setDone(`Đã thêm ${r.counts.added ?? 0} mục${r.counts.skipped ? `, bỏ qua ${r.counts.skipped} mục trùng hoặc lỗi` : ''}.`)
      setContent('')
      setFilename('')
      setPv(null)
      history.reload()
    } catch (e) {
      setErr(errMsg(e))
    } finally {
      setBusy(false)
    }
  }

  async function remove(r: ImportRecord) {
    if (!window.confirm(`Xoá lần nhập "${r.filename}"? Các mục đã thêm từ file này sẽ bị gỡ khỏi app.`)) return
    try {
      await api(`/uploads/${r.id}`, { method: 'DELETE' })
      history.reload()
    } catch (e) {
      setErr(errMsg(e))
    }
  }

  const rail = (
    <>
      <Card>
        <h2 className="section-title" style={{ margin: 0 }}>
          File mẫu
        </h2>
        <div className="mini-list">
          {TEMPLATES.map((t) => (
            <button key={t.file} type="button" className="btn" onClick={() => download(t.file, t.text)}>
              {t.label}
            </button>
          ))}
        </div>
      </Card>
      <Card>
        <h2 className="section-title" style={{ margin: 0 }}>
          Định dạng nhận được
        </h2>
        <ul className="small muted fmt-list">
          <li>
            <strong>CSV, TSV</strong>: thẻ. Cột front và back bắt buộc; thêm reading, han_viet, example, tags, deck nếu có.
          </li>
          <li>
            <strong>YAML, JSON</strong>: thẻ (khoá cards) hoặc câu hỏi (khoá questions), cùng cấu trúc với thư mục content.
          </li>
          <li>
            <strong>Markdown, TXT</strong>: bài đọc. Có thể có front matter (title, category, level, tags).
          </li>
          <li>PDF hoặc Word: mở file, copy văn bản rồi dán vào ô bên cạnh.</li>
          <li>Tối đa 1 MB mỗi lần, 3000 thẻ hoặc 800 câu hỏi mỗi file.</li>
        </ul>
        <p className="small muted" style={{ marginTop: 'var(--s2)' }}>
          App lưu nội dung đã đọc vào cơ sở dữ liệu, không lưu file gốc. Dữ liệu này nằm trong bản sao lưu ở trang Cài đặt.
        </p>
      </Card>
    </>
  )

  return (
    <Page rail={rail}>
      <PageHeader title="Nhập nội dung" sub="Thêm thẻ, câu hỏi hoặc bài đọc của riêng bạn bằng file" />

      <div
        className={'dropzone' + (drag ? ' dropzone--on' : '')}
        onDragOver={(e) => {
          e.preventDefault()
          setDrag(true)
        }}
        onDragLeave={() => setDrag(false)}
        onDrop={onDrop}
      >
        <p>{filename ? <strong>{filename}</strong> : 'Kéo file vào đây'}</p>
        <button type="button" className="btn" onClick={() => fileInput.current?.click()}>
          {filename ? 'Chọn file khác' : 'Chọn file từ máy'}
        </button>
        <input ref={fileInput} type="file" hidden accept=".csv,.tsv,.json,.yaml,.yml,.md,.markdown,.txt" onChange={(e) => void readFile(e.target.files?.[0])} />
      </div>

      <label className="field upload-paste">
        <span>Hoặc dán văn bản</span>
        <textarea
          className="textarea"
          value={content}
          onChange={(e) => {
            setContent(e.target.value)
            if (!filename || filename === 'dán-văn-bản.txt') setFilename('')
          }}
          placeholder="Dán nội dung CSV, YAML hoặc Markdown ở đây"
          rows={6}
        />
      </label>

      {content.trim() && (
        <div className="upload-form">
          <label className="field">
            <span>Loại nội dung</span>
            <select className="select" value={kind} onChange={(e) => setKind(e.target.value as 'auto' | UploadKind)}>
              <option value="auto">Tự nhận biết{pv ? `: ${KIND_LABEL[pv.kind]}` : ''}</option>
              <option value="cards">Thẻ ghi nhớ</option>
              <option value="questions">Câu hỏi</option>
              <option value="article">Bài đọc</option>
            </select>
          </label>
          <label className="field">
            <span>Thuộc lộ trình</span>
            <select className="select" value={trackId} onChange={(e) => (setTrackId(e.target.value), setDeckId(''), setDomain(''))}>
              <option value="">Chọn lộ trình…</option>
              {(tracks.data ?? []).map((t) => (
                <option key={t.id} value={t.id}>
                  {t.name}
                </option>
              ))}
            </select>
          </label>
          {effKind === 'cards' && pv?.needs.deck && (
            <>
              <label className="field">
                <span>Thêm vào bộ thẻ</span>
                <select className="select" value={deckId} onChange={(e) => setDeckId(e.target.value)} disabled={!trackId}>
                  <option value="">Không chọn (tạo bộ mới)</option>
                  {(detail.data?.decks ?? []).map((d) => (
                    <option key={d.id} value={d.id}>
                      {d.name}
                    </option>
                  ))}
                </select>
              </label>
              {!deckId && (
                <label className="field">
                  <span>Tên bộ thẻ mới</span>
                  <input className="input" value={newDeck} onChange={(e) => setNewDeck(e.target.value)} placeholder="Ví dụ: Từ vựng chủ đề du lịch" />
                </label>
              )}
            </>
          )}
          {effKind === 'questions' && pv?.needs.domain && (
            <label className="field">
              <span>Phần thi</span>
              <input className="input" list="domains" value={domain} onChange={(e) => setDomain(e.target.value)} placeholder="Ví dụ: grammar" />
              <datalist id="domains">
                {(detail.data?.domains ?? []).map((d) => (
                  <option key={d.id} value={d.id}>
                    {d.name}
                  </option>
                ))}
              </datalist>
            </label>
          )}
        </div>
      )}

      {pvErr && <InlineError error={pvErr} />}
      {pv && (
        <Card className="preview">
          <h2 className="section-title" style={{ margin: 0 }}>
            Xem trước: {KIND_LABEL[pv.kind]} từ file {pv.format.toUpperCase()}
          </h2>
          {pv.errors.length > 0 ? (
            <ul className="stack ui red" role="alert" style={{ marginTop: 'var(--s2)' }}>
              {pv.errors.map((m) => (
                <li key={m}>{m}</li>
              ))}
            </ul>
          ) : (
            <p style={{ marginTop: 'var(--s2)' }}>
              Tìm thấy <strong>{pv.total}</strong> mục, sẽ thêm <strong>{pv.valid}</strong>
              {pv.duplicates > 0 ? `, ${pv.duplicates} mục đã có trong lộ trình này sẽ bị bỏ qua` : ''}.
            </p>
          )}
          {pv.warnings.length > 0 && (
            <ul className="small muted stack" style={{ marginTop: 'var(--s2)' }}>
              {pv.warnings.map((m) => (
                <li key={m}>{m}</li>
              ))}
            </ul>
          )}
          {pv.sample.length > 0 && !pv.errors.length && (
            <div className="tbl-wrap" style={{ marginTop: 'var(--s3)' }}>
              <table className="tbl">
                <tbody>
                  {pv.sample.map((s, i) => (
                    <tr key={i}>
                      <td>{s.title}</td>
                      <td className="muted">{s.detail}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
          {missing && !pv.errors.length && <p className="small" style={{ marginTop: 'var(--s3)' }}>{missing}</p>}
          <div className="inline" style={{ marginTop: 'var(--s3)' }}>
            <button type="button" className="btn btn--primary" onClick={commit} disabled={!canSend}>
              {busy ? 'Đang nhập…' : `Nhập ${pv.valid} mục`}
            </button>
            <button
              type="button"
              className="btn btn--quiet"
              onClick={() => {
                setContent('')
                setFilename('')
                setPv(null)
              }}
            >
              Bỏ file này
            </button>
          </div>
        </Card>
      )}
      <InlineError error={err} />
      {done && (
        <p className="tim" role="status" style={{ marginTop: 'var(--s3)' }}>
          {done} Xem ở <Link to="/library">Thư viện</Link>, <Link to="/tracks">Lộ trình</Link> hoặc <Link to="/review">Ôn tập</Link>.
        </p>
      )}

      <h2 className="section-title">Đã nhập</h2>
      {history.error && <Failure error={history.error} retry={history.reload} />}
      {history.data && history.data.length === 0 && <p className="muted ui">Chưa có lần nhập nào. File bạn nhập sẽ hiện ở đây để xoá lại khi cần.</p>}
      {history.data && history.data.length > 0 && (
        <ul className="track-list">
          {history.data.map((r) => (
            <li key={r.id} className="article-row">
              <div>
                <span className="track-row__name">{r.filename}</span>
                <div className="track-row__meta">
                  {KIND_LABEL[r.kind]}, thêm {r.counts.added ?? 0} mục
                  {r.counts.skipped ? `, bỏ qua ${r.counts.skipped}` : ''}
                  {r.counts.decks_created ? `, tạo ${r.counts.decks_created} bộ thẻ mới` : ''}, {agoText(r.created_at)}
                </div>
              </div>
              <button type="button" className="btn btn--danger" onClick={() => remove(r)}>
                Xoá lần nhập này
              </button>
            </li>
          ))}
        </ul>
      )}
    </Page>
  )
}
