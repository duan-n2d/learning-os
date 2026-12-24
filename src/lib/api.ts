import { createRequestCache } from './request-cache'

const getCache = createRequestCache()
export const invalidateApiCache = () => getCache.clear()

const TOKEN_KEY = 'token'
let sessionEpoch = 0

export class ApiError extends Error {
  status: number
  constructor(status: number, message: string) {
    super(message)
    this.status = status
  }
}

let onUnauthorized: (msg: string) => void = () => {}
export function setUnauthorizedHandler(fn: (msg: string) => void) {
  onUnauthorized = fn
}

export function getToken(): string | null {
  try {
    return localStorage.getItem(TOKEN_KEY)
  } catch {
    return null
  }
}

export function setToken(t: string | null) {
  sessionEpoch++
  invalidateApiCache()
  try {
    if (t) localStorage.setItem(TOKEN_KEY, t)
    else localStorage.removeItem(TOKEN_KEY)
  } catch {
    /* private mode: token lives only for this tab */
  }
}

type ApiInit = { method?: string; body?: unknown; token?: string; signal?: AbortSignal; cacheMs?: number }

export async function api<T>(path: string, init: ApiInit = {}): Promise<T> {
  // Bind the wire credential and auth side-effects to the initiating session.
  const session = { token: init.token ?? getToken(), explicit: init.token !== undefined, epoch: sessionEpoch }
  const method = (init.method ?? (init.body === undefined ? 'GET' : 'POST')).toUpperCase()
  if (method === 'GET') {
    // Abortable callers own their request; never share another caller's cancellation.
    if (!init.signal && (init.cacheMs ?? 0) > 0) {
      return getCache.get(JSON.stringify([session.token, session.explicit, path]), () => request<T>(path, init, session), init.cacheMs!)
    }
    return request<T>(path, init, session)
  }
  invalidateApiCache()
  try { return await request<T>(path, init, session) }
  finally { invalidateApiCache() }
}

async function request<T>(path: string, init: ApiInit, session: { token: string | null; explicit: boolean; epoch: number }): Promise<T> {
  const { token } = session
  let res: Response
  try {
    res = await fetch('/api' + path, {
      method: init.method ?? (init.body === undefined ? 'GET' : 'POST'),
      headers: {
        ...(token ? { Authorization: `Bearer ${token}` } : {}),
        ...(init.body === undefined ? {} : { 'Content-Type': 'application/json' }),
      },
      body: init.body === undefined ? undefined : JSON.stringify(init.body),
      signal: init.signal,
    })
  } catch {
    throw new ApiError(0, 'Không kết nối được tới máy chủ. Kiểm tra mạng rồi thử lại.')
  }
  let data: unknown = null
  const text = await res.text()
  if (text) {
    try {
      data = JSON.parse(text)
    } catch {
      data = null
    }
  }
  if (!res.ok) {
    const msg =
      (data && typeof data === 'object' && 'error' in data && typeof (data as { error: unknown }).error === 'string'
        ? (data as { error: string }).error
        : null) ?? `Máy chủ trả lỗi ${res.status}. Thử lại sau ít phút.`
    if (res.status === 401 && !session.explicit && session.epoch === sessionEpoch && token === getToken()) {
      invalidateApiCache()
      onUnauthorized('Mã truy cập không đúng hoặc đã đổi. Nhập lại mã APP_TOKEN của Worker.')
    }
    throw new ApiError(res.status, msg)
  }
  return data as T
}

export const errMsg = (e: unknown) => (e instanceof Error ? e.message : 'Có lỗi không rõ. Tải lại trang rồi thử lại.')
