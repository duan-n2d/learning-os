import { useMemo } from 'react'
import type { LearnEdge, LearnNode, LearnStep } from '../../shared/types'

/** A long label is split over two lines at the space nearest its middle. */
function lines(label: string): string[] {
  if (label.length <= 11 || !label.includes(' ')) return [label]
  const mid = label.length / 2
  let best = -1
  let bd = Infinity
  for (let i = 0; i < label.length; i++) if (label[i] === ' ' && Math.abs(i - mid) < bd) ((bd = Math.abs(i - mid)), (best = i))
  return [label.slice(0, best), label.slice(best + 1)]
}
const widthOf = (label: string) => Math.max(10, Math.max(...lines(label).map((s) => s.length)) * 1.2 + 4)
const heightOf = (label: string) => (lines(label).length > 1 ? 9.5 : 6.5)
/** Nodes placed close to an edge are nudged inwards so the box is never cut off. */
const place = (n: LearnNode): LearnNode => {
  const w = widthOf(n.label)
  return { ...n, x: Math.min(100 - w / 2 - 0.5, Math.max(w / 2 + 0.5, n.x)) }
}
const reduced = () => typeof window !== 'undefined' && !!window.matchMedia?.('(prefers-reduced-motion: reduce)').matches

/** Node ids visible at step i: a step without `show` keeps the previous set; the first such step shows everything. */
export function visibleAt(steps: LearnStep[], nodes: LearnNode[], i: number): Set<string> {
  let cur: string[] | null = null
  for (let k = 0; k <= i && k < steps.length; k++) if (steps[k].show) cur = steps[k].show
  return new Set(cur ?? nodes.map((n) => n.id))
}

/** Point where the line from a rect's centre towards (tx, ty) leaves the rect, pushed out by `gap`. */
function edgePoint(n: LearnNode, w: number, tx: number, ty: number, gap: number) {
  const H = heightOf(n.label)
  const dx = tx - n.x
  const dy = ty - n.y
  const hw = w / 2 + gap
  const hh = H / 2 + gap
  const t = Math.min(dx === 0 ? Infinity : hw / Math.abs(dx), dy === 0 ? Infinity : hh / Math.abs(dy))
  return { x: n.x + dx * t, y: n.y + dy * t }
}

interface Props {
  nodes: LearnNode[]
  edges: LearnEdge[]
  show: Set<string>
  flow: string[]
  focus: string[]
  label: string
}

/** A small animated architecture diagram: nodes fade in as steps reveal them, flowing edges carry a moving dot. */
export function Diagram({ nodes, edges, show, flow, focus, label }: Props) {
  const byId = useMemo(() => new Map(nodes.map((n) => [n.id, place(n)])), [nodes])
  const still = reduced()
  const flowSet = new Set(flow)
  const focusSet = new Set(focus)
  const maxY = Math.max(...nodes.map((n) => n.y), 40) + 8

  // Edge labels sit in a top layer; one that would land on another label is moved up or down until it is clear.
  const tagPlaces = useMemo(() => {
    const out: { id: string; label: string; cx: number; cy: number; lw: number }[] = []
    for (const e of edges) {
      const a = byId.get(e.from)
      const b = byId.get(e.to)
      if (!e.label || !a || !b || !show.has(a.id) || !show.has(b.id)) continue
      const p = edgePoint(a, widthOf(a.label), b.x, b.y, 0.8)
      const q = edgePoint(b, widthOf(b.label), a.x, a.y, 1.2)
      const lw = e.label.length * 1.15 + 2.4
      const len = Math.hypot(q.x - p.x, q.y - p.y)
      const vertical = Math.abs(q.y - p.y) > Math.abs(q.x - p.x)
      const clampX = (x: number) => Math.min(100 - lw / 2 - 0.5, Math.max(lw / 2 + 0.5, x))
      const clash = (x: number, y: number) => out.some((o) => Math.abs(o.cx - x) < (o.lw + lw) / 2 + 0.5 && Math.abs(o.cy - y) < 4)
      let cx = clampX((p.x + q.x) / 2)
      let cy = (p.y + q.y) / 2
      if (vertical && len < 9) cx = clampX(cx + lw / 2 + 2.5)
      else if (!vertical && len < lw + 3) cy = Math.min(a.y - heightOf(a.label) / 2, b.y - heightOf(b.label) / 2) - 3
      else if (clash(cx, cy)) {
        // slide the label along its own arrow to a free spot
        for (const t of [0.7, 0.3, 0.85, 0.15]) {
          const x = clampX(p.x + (q.x - p.x) * t)
          const y = p.y + (q.y - p.y) * t
          if (!clash(x, y)) {
            cx = x
            cy = y
            break
          }
        }
      }
      for (let k = 0; k < 6 && clash(cx, cy); k++) cy += k % 2 === 0 ? -4.2 * (k + 1) : 4.2 * (k + 1)
      out.push({ id: e.id, label: e.label, cx, cy, lw })
    }
    return out
  }, [edges, byId, show])

  return (
    <svg className="diagram" viewBox={`0 0 100 ${Math.min(60, Math.max(40, maxY))}`} role="img" aria-label={label} preserveAspectRatio="xMidYMid meet">
      <defs>
        <marker id="dg-arrow" viewBox="0 0 6 6" refX="5" refY="3" markerWidth="3.4" markerHeight="3.4" orient="auto-start-reverse">
          <path d="M0 0.5 6 3 0 5.5Z" className="diagram__head" />
        </marker>
        <marker id="dg-arrow-on" viewBox="0 0 6 6" refX="5" refY="3" markerWidth="3.4" markerHeight="3.4" orient="auto-start-reverse">
          <path d="M0 0.5 6 3 0 5.5Z" className="diagram__head diagram__head--on" />
        </marker>
      </defs>

      {edges.map((e) => {
        const a = byId.get(e.from)
        const b = byId.get(e.to)
        if (!a || !b || !show.has(a.id) || !show.has(b.id)) return null
        const wa = widthOf(a.label)
        const wb = widthOf(b.label)
        const p = edgePoint(a, wa, b.x, b.y, 0.8)
        const q = edgePoint(b, wb, a.x, a.y, 1.2)
        const on = flowSet.has(e.id)
        const d = `M${p.x.toFixed(2)} ${p.y.toFixed(2)} L${q.x.toFixed(2)} ${q.y.toFixed(2)}`
        return (
          <g key={e.id} className={'diagram__edge' + (on ? ' diagram__edge--on' : '')}>
            <path d={d} className="diagram__line" markerEnd={on ? 'url(#dg-arrow-on)' : 'url(#dg-arrow)'} />
            {on && !still && (
              <circle r="1" className="diagram__dot">
                <animateMotion dur="1.6s" repeatCount="indefinite" path={d} />
              </circle>
            )}
          </g>
        )
      })}

      {[...byId.values()].map((n) => {
        if (!show.has(n.id)) return null
        const w = widthOf(n.label)
        const H = heightOf(n.label)
        const ls = lines(n.label)
        const on = focusSet.has(n.id)
        return (
          <g key={n.id} className={'diagram__node' + (on ? ' diagram__node--on' : '')} transform={`translate(${n.x - w / 2} ${n.y - H / 2})`}>
            <rect width={w} height={H} rx="1.8" className="diagram__box" style={{ fill: `var(--k-${n.kind ?? 'generic'}, var(--k-generic))` }} />
            <text x={w / 2} y={H / 2 + (ls.length > 1 ? -0.85 : 0.8)} className="diagram__label" textAnchor="middle">
              {ls.map((t, i) => (
                <tspan key={i} x={w / 2} dy={i ? 2.7 : 0}>
                  {t}
                </tspan>
              ))}
            </text>
          </g>
        )
      })}

      {tagPlaces.map((t) => (
        <g key={'t' + t.id} className="diagram__tagbox">
          <rect x={t.cx - t.lw / 2} y={t.cy - 2.3} width={t.lw} height={3.6} rx="1" className="diagram__tagbg" />
          <text x={t.cx} y={t.cy + 0.2} className="diagram__tag" textAnchor="middle">
            {t.label}
          </text>
        </g>
      ))}
    </svg>
  )
}
