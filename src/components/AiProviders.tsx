import { useState } from 'react'
import type { AiProvider, AiStatus, AiTestResult } from '../../shared/types'
import { api, errMsg } from '../lib/api'
import { Row } from './Page'
import { InlineError } from './bits'

type Msg = { kind: 'ok' | 'err'; text: string; raw?: string } | null

/** Settings section: free AI keys, models and try-order. The key is never shown again after saving. */
export function AiProviders({ status, onChange }: { status: AiStatus; onChange: (s: AiStatus) => void }) {
  const [orderErr, setOrderErr] = useState<string | null>(null)
  const [moving, setMoving] = useState(false)
  const ids = status.providers.map((p) => p.id)
  const none = status.providers.every((p) => !p.configured)

  async function move(id: string, dir: -1 | 1) {
    const i = ids.indexOf(id)
    const j = i + dir
    if (j < 0 || j >= ids.length) return
    const order = [...ids]
    ;[order[i], order[j]] = [order[j], order[i]]
    setMoving(true)
    setOrderErr(null)
    try {
      onChange(await api<AiStatus>('/ai/order', { method: 'PUT', body: { order } }))
    } catch (e) {
      setOrderErr(`Chưa đổi được thứ tự: ${errMsg(e)}`)
    } finally {
      setMoving(false)
    }
  }

  return (
    <>
      <Row gap m="AI">
        <div className="stack measure">
          <h2>Nhà cung cấp AI</h2>
          <p className="ui">
            AI soạn thẻ, soạn câu hỏi, giải thích và chấm bài viết. App thử lần lượt từ trên xuống; nhà nào lỗi hoặc chưa có key thì chuyển sang nhà tiếp theo. Key được mã hoá
            trong cơ sở dữ liệu và không hiện lại sau khi lưu.
          </p>
          <p className="small muted">
            Hôm nay: {status.calls_today} lần gọi, {status.errors_today} lỗi.
            {none ? ' Chưa có nhà nào dùng được: dán ít nhất một key miễn phí bên dưới (Groq hoặc Gemini lấy key nhanh nhất).' : ''}
          </p>
          <InlineError error={orderErr} />
        </div>
      </Row>
      <ol>
        {status.providers.map((p, i) => (
          <ProviderRow
            key={p.id}
            p={p}
            pos={i}
            last={i === ids.length - 1}
            workersAvailable={status.workers_available}
            moving={moving}
            onMove={(d) => move(p.id, d)}
            onChange={onChange}
          />
        ))}
      </ol>
    </>
  )
}

function ProviderRow({
  p,
  pos,
  last,
  workersAvailable,
  moving,
  onMove,
  onChange,
}: {
  p: AiProvider
  pos: number
  last: boolean
  workersAvailable: boolean
  moving: boolean
  onMove: (d: -1 | 1) => void
  onChange: (s: AiStatus) => void
}) {
  const isWorkers = p.id === 'workers'
  const [key, setKey] = useState('')
  const [model, setModel] = useState(p.model === p.default_model ? '' : p.model)
  const [busy, setBusy] = useState<string | null>(null)
  const [msg, setMsg] = useState<Msg>(null)
  const modelChanged = model.trim() !== (p.model === p.default_model ? '' : p.model)
  const fid = `ai-${p.id}`

  async function save() {
    setBusy('save')
    setMsg(null)
    const body: Record<string, unknown> = {}
    if (key.trim()) body.api_key = key.trim()
    if (modelChanged) body.model = model.trim()
    try {
      onChange(await api<AiStatus>(`/ai/providers/${p.id}`, { method: 'PUT', body }))
      setKey('')
      setMsg({ kind: 'ok', text: body.api_key ? `Đã lưu key ${p.label}. Bấm Kiểm tra để thử một câu.` : `Đã lưu model cho ${p.label}.` })
    } catch (e) {
      setMsg({ kind: 'err', text: `Chưa lưu được: ${errMsg(e)}` })
    } finally {
      setBusy(null)
    }
  }

  async function clear() {
    if (!window.confirm(`Xoá key ${p.label} đã nhập trong app?`)) return
    setBusy('clear')
    setMsg(null)
    try {
      onChange(await api<AiStatus>(`/ai/providers/${p.id}`, { method: 'PUT', body: { clear_key: true } }))
      setMsg({ kind: 'ok', text: `Đã xoá key ${p.label}.` })
    } catch (e) {
      setMsg({ kind: 'err', text: `Chưa xoá được key: ${errMsg(e)}` })
    } finally {
      setBusy(null)
    }
  }

  async function test() {
    setBusy('test')
    setMsg(null)
    try {
      const r = await api<AiTestResult>(`/ai/providers/${p.id}/test`, { body: {} })
      if (r.ok) setMsg({ kind: 'ok', text: `${p.label} trả lời sau ${r.ms} ms với model ${r.model}.${r.reply ? ` Câu trả lời: “${r.reply}”` : ''}` })
      else
        setMsg({
          kind: 'err',
          text: `${p.label} báo lỗi khi gọi model ${r.model || 'mặc định'}. Kiểm tra key và tên model rồi thử lại. Lỗi gốc:`,
          raw: r.error ?? 'không có nội dung lỗi',
        })
    } catch (e) {
      setMsg({ kind: 'err', text: `Chưa kiểm tra được: ${errMsg(e)}` })
    } finally {
      setBusy(null)
    }
  }

  const statusText = isWorkers
    ? workersAvailable
      ? 'sẵn sàng, không cần key'
      : 'chỉ chạy trên bản đã deploy'
    : p.configured
      ? 'sẵn sàng'
      : p.key_source
        ? 'có key, thiếu model'
        : 'chưa có key'

  return (
    <Row
      as="li"
      m={
        <span>
          thử thứ {pos + 1}
          <br />
          <span className={p.configured ? 'tim' : undefined}>{statusText}</span>
        </span>
      }
      className="ai-row"
    >
      <div className="stack measure">
        <div className="inline ai-row__head">
          <h3>{p.label}</h3>
          <a href={p.signup_url} target="_blank" rel="noreferrer" className="small">
            {isWorkers ? 'Tài liệu Workers AI' : 'Lấy key miễn phí'}
          </a>
        </div>

        {isWorkers ? (
          <p className="small muted">
            Không cần key: Worker dùng binding AI của Cloudflare. Workers AI chỉ chạy trên app đã deploy, không chạy khi dev ở máy (wrangler dev --env local).
          </p>
        ) : (
          <>
            <p className="small muted" id={`${fid}-hint`}>
              {p.key_source ? `Đang dùng key ${p.key_hint ?? ''} (${p.key_source === 'app' ? 'nhập trong app' : 'từ biến môi trường'}).` : 'Chưa có key.'}
              {p.key_source === 'env' ? ' Dán key mới ở đây để dùng key khác.' : ''}
            </p>
            <label className="field">
              <span>Dán key</span>
              <input
                className="input"
                type="password"
                autoComplete="off"
                spellCheck={false}
                value={key}
                onChange={(e) => setKey(e.target.value)}
                aria-describedby={`${fid}-hint`}
                placeholder={p.key_source ? 'Để trống nếu giữ key hiện tại' : ''}
              />
            </label>
          </>
        )}

        <label className="field">
          <span>Model</span>
          <input className="input" value={model} onChange={(e) => setModel(e.target.value)} placeholder={p.default_model || 'chưa có model mặc định, cần nhập'} spellCheck={false} />
          <small>Để trống để dùng model mặc định{p.default_model ? ` (${p.default_model})` : ''}.</small>
        </label>

        <div className="inline">
          <button type="button" className="btn" onClick={save} disabled={busy !== null || (!key.trim() && !modelChanged)}>
            {busy === 'save' ? 'Đang lưu…' : key.trim() || (!modelChanged && !isWorkers) ? 'Lưu key' : 'Lưu model'}
          </button>
          <button type="button" className="btn" onClick={test} disabled={busy !== null}>
            {busy === 'test' ? 'Đang gọi thử…' : 'Kiểm tra'}
          </button>
          {p.key_source === 'app' && (
            <button type="button" className="btn btn--danger" onClick={clear} disabled={busy !== null}>
              Xoá key
            </button>
          )}
        </div>

        {msg && (
          <div role="status" className="stack">
            <p className={msg.kind === 'ok' ? 'tim ui' : 'red ui'}>{msg.text}</p>
            {msg.raw && <pre className="ai-raw">{msg.raw}</pre>}
          </div>
        )}

        <div className="inline small ai-row__order">
          <button type="button" className="btn btn--quiet" onClick={() => onMove(-1)} disabled={moving || pos === 0}>
            Thử trước
          </button>
          <button type="button" className="btn btn--quiet" onClick={() => onMove(1)} disabled={moving || last}>
            Thử sau
          </button>
        </div>
      </div>
    </Row>
  )
}
