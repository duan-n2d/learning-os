import { useCallback, useEffect, useRef, useState } from 'react'
import { api, errMsg, invalidateApiCache } from './api'

export interface Loaded<T> {
  data: T | null
  error: string | null
  loading: boolean
  reload: () => void
  setData: (d: T | null | ((prev: T | null) => T | null)) => void
}

/** GET a resource; `path = null` means "do not load yet". */
export function useApi<T>(path: string | null): Loaded<T> {
  const [data, setData] = useState<T | null>(null)
  const [error, setError] = useState<string | null>(null)
  const [loading, setLoading] = useState(path !== null)
  const [n, setN] = useState(0)

  useEffect(() => {
    if (path === null) return
    let live = true
    setLoading(true)
    setError(null)
    api<T>(path, { cacheMs: 15_000 })
      .then((d) => {
        if (live) setData(d)
      })
      .catch((e) => {
        if (live) setError(errMsg(e))
      })
      .finally(() => {
        if (live) setLoading(false)
      })
    return () => {
      live = false
    }
  }, [path, n])

  const reload = useCallback(() => { invalidateApiCache(); setN((x) => x + 1) }, [])
  return { data, error, loading, reload, setData }
}

/** Current time, re-rendered every `ms`. `offset` = server clock − local clock. */
export function useNow(ms: number, offset = 0) {
  const [now, setNow] = useState(() => Date.now() + offset)
  useEffect(() => {
    setNow(Date.now() + offset)
    const t = setInterval(() => setNow(Date.now() + offset), ms)
    return () => clearInterval(t)
  }, [ms, offset])
  return now
}

export function useTitle(title: string) {
  useEffect(() => {
    document.title = title ? `${title} | learning-os` : 'learning-os'
  }, [title])
}

/** Debounced autosave. Returns a function to queue a save, plus flush on unmount. */
export function useDebounced(fn: () => void, ms: number) {
  const timer = useRef<ReturnType<typeof setTimeout> | null>(null)
  const fnRef = useRef(fn)
  fnRef.current = fn
  const flush = useCallback(() => {
    if (timer.current) {
      clearTimeout(timer.current)
      timer.current = null
      fnRef.current()
    }
  }, [])
  useEffect(() => flush, [flush])
  const queue = useCallback(() => {
    if (timer.current) clearTimeout(timer.current)
    timer.current = setTimeout(() => {
      timer.current = null
      fnRef.current()
    }, ms)
  }, [ms])
  return { queue, flush }
}

export function lsGet<T>(key: string, fallback: T): T {
  try {
    const v = localStorage.getItem(key)
    return v ? (JSON.parse(v) as T) : fallback
  } catch {
    return fallback
  }
}

export function lsSet(key: string, value: unknown) {
  try {
    localStorage.setItem(key, JSON.stringify(value))
  } catch {
    /* storage unavailable: preference lasts for this visit only */
  }
}
