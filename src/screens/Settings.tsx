import { D1UsageNotice } from '../components/D1UsageNotice'
import { useEffect, useState, type FormEvent } from 'react'
import type { AiStatus, Settings, Theme } from '../../shared/types'
import { Page, Row } from '../components/Page'
import { Failure, InlineError, Loading } from '../components/bits'
import { AiProviders } from '../components/AiProviders'
import { api, errMsg, getToken } from '../lib/api'
import { lsGet, useApi, useTitle } from '../lib/hooks'
import { applyTextSize, applyTheme, type TextSize } from '../lib/theme'

const THEMES: { v: Theme; label: string; hint: string }[] = [
  { v: 'system', label: 'Theo máy', hint: 'Sáng ban ngày, giấy than khi máy chuyển chế độ tối.' },
  { v: 'light', label: 'Sáng', hint: 'Giấy vở trắng.' },
  { v: 'dark', label: 'Tối', hint: 'Giấy than xanh tím.' },
]

export function SettingsScreen({ onLogout }: { onLogout: () => void }) {
  useTitle('Cài đặt')
  const { data, error, loading, reload, setData } = useApi<Settings>('/settings')
  const ai = useApi<AiStatus>('/ai/status')
  const [form, setForm] = useState<Settings | null>(null)
  const [save, setSave] = useState<{ kind: 'idle' | 'saving' | 'saved' | 'error'; msg?: string }>({ kind: 'idle' })
  const [exportState, setExportState] = useState<{ busy: boolean; err: string | null }>({ busy: false, err: null })
  const [textSize, setTextSize] = useState<TextSize>(() => {
    const stored = lsGet<string>('text-size', 'normal')
    return stored === 'large' || stored === 'extra-large' ? stored : 'normal'
  })

  useEffect(() => {
    if (data && !form) setForm(data)
  }, [data, form])

  async function submit(e: FormEvent) {
    e.preventDefault()
    if (!form) return
    setSave({ kind: 'saving' })
    try {
      const s = await api<Settings>('/settings', { method: 'PUT', body: form })
      setData(s)
      setForm(s)
      setSave({ kind: 'saved' })
    } catch (e2) {
      setSave({ kind: 'error', msg: errMsg(e2) })
    }
  }

  async function setTheme(t: Theme) {
    if (!form) return
    applyTheme(t)
    setForm({ ...form, theme: t })
    try {
      await api('/settings', { method: 'PUT', body: { theme: t } })
    } catch (e2) {
      setSave({ kind: 'error', msg: `Đã đổi giao diện trên máy này nhưng chưa lưu lên máy chủ: ${errMsg(e2)}` })
    }
  }

  async function download() {
    setExportState({ busy: true, err: null })
    try {
      const res = await fetch('/api/export', { headers: { Authorization: `Bearer ${getToken() ?? ''}` } })
      if (!res.ok) throw new Error(`Máy chủ trả lỗi ${res.status} khi xuất dữ liệu. Thử lại sau ít phút.`)
      const blob = await res.blob()
      const url = URL.createObjectURL(blob)
      const a = document.createElement('a')
      a.href = url
      a.download = `learning-os-${new Date().toISOString().slice(0, 10)}.json`
      a.click()
      URL.revokeObjectURL(url)
      setExportState({ busy: false, err: null })
    } catch (e2) {
      setExportState({ busy: false, err: errMsg(e2) })
    }
  }

  if (loading && !data) {
    return (
      <Page>
      <Row><D1UsageNotice /></Row>
        <Loading>Đang mở cài đặt…</Loading>
      </Page>
    )
  }
  if (error || !form) {
    return (
      <Page>
      <Row><D1UsageNotice /></Row>
        <Failure error={error ?? 'Chưa lấy được cài đặt.'} retry={reload} />
      </Page>
    )
  }

  const changed = data && (form.new_per_day !== data.new_per_day || form.session_minutes !== data.session_minutes || form.desired_retention !== data.desired_retention)

  return (
    <Page>
      <Row><D1UsageNotice /></Row>
      <Row>
        <h1>Cài đặt</h1>
      </Row>

      <Row gap m="giao diện">
        <fieldset className="stack measure plain-fieldset">
          <legend className="visually-hidden">Giao diện</legend>
          {THEMES.map((t) => (
            <label key={t.v} className="check">
              <input type="radio" name="theme" checked={form.theme === t.v} onChange={() => setTheme(t.v)} />
              <span>
                {t.label}
                <br />
                <span className="small muted">{t.hint}</span>
              </span>
            </label>
          ))}
          <label className="field">
            <span>Cỡ chữ trên thiết bị này</span>
            <select className="select" value={textSize} onChange={(e) => {
              const size = e.target.value as TextSize
              setTextSize(size)
              applyTextSize(size)
            }}>
              <option value="normal">Mặc định</option>
              <option value="large">Lớn</option>
              <option value="extra-large">Rất lớn</option>
            </select>
          </label>
        </fieldset>
      </Row>

      <Row gap m="nhịp học">
        <form className="stack-lg measure" onSubmit={submit}>
          <label className="field">
            <span>Độ dài một phiên học (phút)</span>
            <input
              className="input input--short"
              type="number"
              min={5}
              max={180}
              value={form.session_minutes}
              onChange={(e) => {
                setForm({ ...form, session_minutes: Number(e.target.value) })
                setSave({ kind: 'idle' })
              }}
            />
          </label>
          <label className="field">
            <span>Thẻ mới mỗi ngày</span>
            <input
              className="input input--short"
              type="number"
              min={0}
              max={500}
              value={form.new_per_day}
              onChange={(e) => {
                setForm({ ...form, new_per_day: Number(e.target.value) })
                setSave({ kind: 'idle' })
              }}
            />
            <small>Thẻ đến hạn luôn được ôn trước; số này chỉ giới hạn thẻ chưa học.</small>
          </label>
          <label className="field">
            <span>Muốn nhớ được bao nhiêu phần trăm khi ôn</span>
            <input
              className="input input--short"
              type="number"
              min={70}
              max={97}
              value={Math.round(form.desired_retention * 100)}
              onChange={(e) => {
                setForm({ ...form, desired_retention: Number(e.target.value) / 100 })
                setSave({ kind: 'idle' })
              }}
            />
            <small>90% là mức cân bằng. Cao hơn thì ôn dày hơn.</small>
          </label>
          <div className="inline">
            <button className="btn btn--primary" type="submit" disabled={save.kind === 'saving' || (!changed && save.kind === 'saved')}>
              {save.kind === 'saving' ? 'Đang lưu…' : save.kind === 'saved' && !changed ? 'Đã lưu cài đặt' : 'Lưu cài đặt'}
            </button>
          </div>
          {save.kind === 'error' && <InlineError error={save.msg ?? null} />}
        </form>
      </Row>

      {ai.loading && !ai.data && <Loading>Đang hỏi trạng thái AI…</Loading>}
      {ai.error && <Failure error={ai.error} retry={ai.reload} />}
      {ai.data && <AiProviders status={ai.data} onChange={ai.setData} />}

      <Row gap m="sao lưu">
        <div className="stack measure">
          <p className="ui">Tải toàn bộ thẻ, lịch sử ôn, ghi chú và bài làm về máy dưới dạng một file JSON.</p>
          <div className="inline">
            <button type="button" className="btn" onClick={download} disabled={exportState.busy}>
              {exportState.busy ? 'Đang xuất dữ liệu…' : 'Tải file sao lưu'}
            </button>
          </div>
          <InlineError error={exportState.err} />
        </div>
      </Row>

      <Row gap m="mã truy cập">
        <TokenForm onLogout={onLogout} />
      </Row>
    </Page>
  )
}

function TokenForm({ onLogout }: { onLogout: () => void }) {
  const [confirm, setConfirm] = useState(false)
  return (
    <div className="stack measure">
      <p className="ui">Đổi APP_TOKEN trên Worker thì nhập lại mã mới ở đây. Thẻ và ghi chú không mất.</p>
      {confirm ? (
        <div className="inline">
          <button type="button" className="btn" onClick={onLogout}>
            Quên mã trên máy này và nhập mã mới
          </button>
          <button type="button" className="btn btn--quiet" onClick={() => setConfirm(false)}>
            Thôi
          </button>
        </div>
      ) : (
        <div className="inline">
          <button type="button" className="btn" onClick={() => setConfirm(true)}>
            Đổi mã truy cập
          </button>
        </div>
      )}
    </div>
  )
}
