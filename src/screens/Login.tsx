import { useState, type FormEvent } from 'react'
import { api, ApiError, errMsg } from '../lib/api'
import { useTitle } from '../lib/hooks'
import { Row } from '../components/Page'

export function Login({ error, onDone }: { error: string | null; onDone: (token: string) => void }) {
  useTitle('Mở vở')
  const [value, setValue] = useState('')
  const [busy, setBusy] = useState(false)
  const [err, setErr] = useState<string | null>(error)

  async function submit(e: FormEvent) {
    e.preventDefault()
    const t = value.trim()
    if (!t) {
      setErr('Chưa nhập mã truy cập. Mã này là secret APP_TOKEN của Worker.')
      return
    }
    setBusy(true)
    setErr(null)
    try {
      await api('/auth/check', { token: t })
      onDone(t)
    } catch (e2) {
      setErr(e2 instanceof ApiError && e2.status === 401 ? 'Mã truy cập không đúng. Kiểm tra APP_TOKEN trong cài đặt Worker rồi nhập lại.' : errMsg(e2))
    } finally {
      setBusy(false)
    }
  }

  return (
    <div className="page">
      <div className="page__line" aria-hidden="true" />
      <main id="main" className="login">
        <Row m={err ? 'Lỗi' : null} mClass="m--red">
          <form className="stack-lg measure" onSubmit={submit}>
            <h1>Mở vở học</h1>
            <p className="muted">Vở này chỉ của bạn. Nhập mã truy cập (APP_TOKEN) một lần, trình duyệt sẽ nhớ.</p>
            <label className="field">
              <span>Mã truy cập</span>
              <input
                className="input"
                type="password"
                autoComplete="current-password"
                value={value}
                onChange={(e) => setValue(e.target.value)}
                aria-invalid={!!err}
                aria-describedby={err ? 'login-err' : undefined}
                autoFocus
              />
            </label>
            {err && (
              <p id="login-err" className="red ui" role="alert">
                {err}
              </p>
            )}
            <button className="btn btn--primary" type="submit" disabled={busy}>
              {busy ? 'Đang kiểm tra mã…' : 'Mở vở'}
            </button>
          </form>
        </Row>
      </main>
    </div>
  )
}
