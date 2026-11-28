import { useState } from 'react'
import { Link, useParams, useSearchParams } from 'react-router'
import type { BankQuestion, TrackDetail } from '../../shared/types'
import { Page, Row } from '../components/Page'
import { Failure, InlineError, Loading, Markdown } from '../components/bits'
import { api, errMsg } from '../lib/api'
import { useApi, useTitle } from '../lib/hooks'
import { contentLang } from '../lib/format'

const DIFF = ['', 'dễ', 'vừa', 'khó']
const TYPE: Record<BankQuestion['type'], string> = { single: 'một đáp án', multi: 'nhiều đáp án', text: 'điền', essay: 'viết' }

export function QuestionBankScreen() {
  const { id = '' } = useParams()
  const [params, setParams] = useSearchParams()
  const domain = params.get('domain') ?? ''
  const detail = useApi<TrackDetail>(`/tracks/${id}`)
  const bank = useApi<BankQuestion[]>(`/tracks/${id}/questions${domain ? `?domain=${encodeURIComponent(domain)}` : ''}`)
  useTitle('Ngân hàng câu hỏi')
  const [open, setOpen] = useState<Set<string>>(new Set())
  const [err, setErr] = useState<string | null>(null)

  const names: Record<string, string> = {}
  for (const d of detail.data?.domains ?? []) names[d.id] = d.name
  const lang = contentLang(detail.data?.track.lang)

  async function remove(q: BankQuestion) {
    if (!window.confirm('Xoá câu hỏi này khỏi ngân hàng? Các bài đã làm vẫn giữ điểm.')) return
    setErr(null)
    try {
      await api(`/questions/${q.id}`, { method: 'DELETE' })
      bank.reload()
    } catch (e) {
      setErr(errMsg(e))
    }
  }

  return (
    <Page>
      <Row m={detail.data ? <Link to={`/tracks/${id}`}>{detail.data.track.name}</Link> : null}>
        <div className="stack measure">
          <h1>Ngân hàng câu hỏi</h1>
          <label className="field">
            <span>Phần</span>
            <select
              className="select"
              value={domain}
              onChange={(e) => {
                const p = new URLSearchParams()
                if (e.target.value) p.set('domain', e.target.value)
                setParams(p)
              }}
            >
              <option value="">Tất cả các phần</option>
              {(detail.data?.domains ?? []).map((d) => (
                <option key={d.id} value={d.id}>
                  {d.name} ({d.questions})
                </option>
              ))}
            </select>
          </label>
        </div>
      </Row>
      {err && (
        <Row m="Lỗi" mClass="m--red">
          <InlineError error={err} />
        </Row>
      )}
      {bank.loading && !bank.data && <Loading>Đang lấy câu hỏi…</Loading>}
      {bank.error && <Failure error={bank.error} retry={bank.reload} />}
      {bank.data && bank.data.length === 0 && (
        <Row gap>
          <p className="measure">
            Phần này chưa có câu hỏi. <Link to={`/tracks/${id}#ai`}>Nhờ AI soạn vài câu</Link>.
          </p>
        </Row>
      )}
      <ol>
        {bank.data?.map((q, i) => {
          const isOpen = open.has(q.id)
          const ans = q.answer
          return (
            <Row
              as="li"
              key={q.id}
              gap={i === 0}
              m={
                <span>
                  {names[q.domain] ?? q.domain}
                  <br />
                  {TYPE[q.type]}, {DIFF[q.difficulty] ?? ''}
                  <br />
                  {q.attempts ? `đúng ${q.correct}/${q.attempts}` : 'chưa làm'}
                </span>
              }
            >
              <div className="stack measure bank-q">
                <div lang={lang}>
                  <Markdown text={q.stem} />
                </div>
                {q.options && (
                  <ol className="opts-plain" lang={lang}>
                    {q.options.map((o, k) => {
                      const right = isOpen && (Array.isArray(ans) ? (ans as number[]).includes(k) : ans === k)
                      return (
                        <li key={k} className={right ? 'tim' : undefined}>
                          {String.fromCharCode(65 + k)}. {o}
                          {right ? ' (đáp án)' : ''}
                        </li>
                      )
                    })}
                  </ol>
                )}
                {isOpen && (
                  <div className="stack">
                    {!q.options && (
                      <p className="tim">
                        {q.type === 'essay' ? 'Tiêu chí chấm: ' : 'Đáp án chấp nhận: '}
                        {Array.isArray(ans) ? (ans as string[]).join(' / ') : String(ans)}
                      </p>
                    )}
                    {q.explanation && <Markdown text={q.explanation} />}
                  </div>
                )}
                <div className="inline small">
                  <button
                    type="button"
                    className="btn btn--quiet"
                    aria-expanded={isOpen}
                    onClick={() => {
                      const n = new Set(open)
                      if (isOpen) n.delete(q.id)
                      else n.add(q.id)
                      setOpen(n)
                    }}
                  >
                    {isOpen ? 'Ẩn đáp án' : 'Xem đáp án'}
                  </button>
                  <button type="button" className="btn btn--danger" onClick={() => remove(q)}>
                    Xoá câu hỏi
                  </button>
                </div>
              </div>
            </Row>
          )
        })}
      </ol>
    </Page>
  )
}
