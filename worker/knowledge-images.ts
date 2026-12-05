import { Hono } from 'hono'
import { imageUrl } from './knowledge-fetch'
import { type Env, HttpError } from './util'

export const knowledgeImagesApi = new Hono<{ Bindings: Env }>()
let windowAt = 0, requests = 0

/** Header/dimension validation; no SVG/HTML/animation and no decoding in the Worker. */
export function imageInfo(bytes: Uint8Array): { type: string; width: number; height: number } {
  const view = new DataView(bytes.buffer, bytes.byteOffset, bytes.byteLength)
  let type = '', width = 0, height = 0
  if (bytes.length >= 33 && [137,80,78,71,13,10,26,10].every((v, i) => bytes[i] === v) && String.fromCharCode(...bytes.slice(12, 16)) === 'IHDR') {
    type = 'image/png'; width = view.getUint32(16); height = view.getUint32(20)
    let p = 8, chunks = 0, data = false, end = false
    if (view.getUint32(8) !== 13) throw new HttpError(415, 'Header PNG không hợp lệ.')
    for (; p + 12 <= bytes.length;) {
      const length = view.getUint32(p), name = String.fromCharCode(...bytes.slice(p + 4, p + 8))
      if (++chunks > 4096) throw new HttpError(415, 'Ảnh PNG có quá nhiều khối dữ liệu.')
      if (name === 'acTL') throw new HttpError(415, 'Chưa nhận ảnh động.')
      if (length > bytes.length - p - 12) throw new HttpError(415, 'Ảnh PNG bị thiếu dữ liệu.')
      if (name === 'IDAT' && length > 0) data = true
      if (name === 'IEND' && length === 0) end = true
      p += length + 12
      if (end) break
    }
    if (!data || !end || p !== bytes.length) throw new HttpError(415, 'Ảnh PNG bị thiếu hoặc thừa dữ liệu.')
  } else if (bytes[0] === 255 && bytes[1] === 216) {
    type = 'image/jpeg'
    for (let p = 2; p + 4 <= bytes.length;) {
      if (bytes[p++] !== 255) break
      while (bytes[p] === 255) p++
      const marker = bytes[p++]
      if (marker === 217 || marker === 218) break
      if (marker === 0 || marker === 1 || (marker >= 208 && marker <= 215)) continue
      if (p + 2 > bytes.length) break
      const length = view.getUint16(p)
      if (length < 2 || p + length > bytes.length) break
      if ([192,193,194,195,197,198,199,201,202,203,205,206,207].includes(marker) && length >= 7) { height = view.getUint16(p + 3); width = view.getUint16(p + 5); break }
      p += length
    }
  } else if (bytes.length >= 30 && String.fromCharCode(...bytes.slice(0,4)) === 'RIFF' && String.fromCharCode(...bytes.slice(8,12)) === 'WEBP') {
    if (view.getUint32(4, true) + 8 !== bytes.length) throw new HttpError(415, 'Ảnh WebP bị thiếu dữ liệu.')
    type = 'image/webp'
    const kind = String.fromCharCode(...bytes.slice(12,16))
    if (kind === 'VP8X') {
      if (bytes[20] & 2) throw new HttpError(415, 'Chưa nhận ảnh động.')
      width = 1 + bytes[24] + (bytes[25] << 8) + (bytes[26] << 16); height = 1 + bytes[27] + (bytes[28] << 8) + (bytes[29] << 16)
    } else if (kind === 'VP8L' && bytes[20] === 47) {
      width = 1 + bytes[21] + ((bytes[22] & 63) << 8); height = 1 + (bytes[22] >> 6) + (bytes[23] << 2) + ((bytes[24] & 15) << 10)
    } else if (kind === 'VP8 ') {
      for (let p = 20; p + 7 <= Math.min(bytes.length, 100); p++) if (bytes[p] === 157 && bytes[p + 1] === 1 && bytes[p + 2] === 42) { width = view.getUint16(p + 3, true) & 16383; height = view.getUint16(p + 5, true) & 16383; break }
    }
  }
  if (!type || !width || !height || width > 12000 || height > 12000 || width * height > 12000000) throw new HttpError(415, 'Ảnh không hợp lệ hoặc vượt 12 triệu pixel.')
  return { type, width, height }
}

export async function fetchKnowledgeImage(raw: string, env: Env) {
  let url = imageUrl(raw, env)
  const abort = new AbortController(), timer = setTimeout(() => abort.abort(), 10000)
  try {
    for (let hop = 0; hop <= 3; hop++) {
      const res = await fetch(url.href, { redirect: 'manual', signal: abort.signal, headers: { Accept: 'image/png,image/jpeg,image/webp', 'User-Agent': 'LearningOS-ImageProxy/1.0' } })
      if ([301,302,303,307,308].includes(res.status)) {
        const location = res.headers.get('location'); await res.body?.cancel()
        if (!location || hop === 3) throw new HttpError(400, 'Ảnh chuyển hướng quá nhiều.')
        url = imageUrl(new URL(location, url).href, env); continue
      }
      const declared = res.headers.get('content-type')?.split(';')[0].trim().toLowerCase()
      if (!res.ok || !['image/png','image/jpeg','image/webp'].includes(declared ?? '')) { await res.body?.cancel(); throw new HttpError(415, 'Nguồn ảnh không trả PNG/JPEG/WebP hợp lệ.') }
      if (Number(res.headers.get('content-length')) > 2000000) { await res.body?.cancel(); throw new HttpError(413, 'Ảnh vượt 2 MB.') }
      const reader = res.body?.getReader()
      if (!reader) throw new HttpError(415, 'Ảnh không có dữ liệu.')
      let size = 0; const chunks: Uint8Array[] = []
      try { for (;;) { const { done, value } = await reader.read(); if (done) break; size += value.length; if (size > 2000000) { await reader.cancel(); throw new HttpError(413, 'Ảnh vượt 2 MB.') } chunks.push(value) } } finally { reader.releaseLock() }
      const bytes = new Uint8Array(size); let p = 0
      for (const chunk of chunks) { bytes.set(chunk, p); p += chunk.length }
      const info = imageInfo(bytes)
      if (info.type !== declared) throw new HttpError(415, 'Loại dữ liệu ảnh không khớp nội dung.')
      return { bytes, ...info }
    }
    throw new HttpError(400, 'Không tải được ảnh.')
  } catch (e) { if (e instanceof HttpError) throw e; throw new HttpError(502, 'Không tải được ảnh hoặc đã hết 10 giây.') }
  finally { clearTimeout(timer) }
}
knowledgeImagesApi.get('/knowledge/image', async (c) => {
  const url = c.req.query('url') ?? ''
  imageUrl(url, c.env)
  const now = Math.floor(Date.now() / 60000)
  if (windowAt !== now) { windowAt = now; requests = 0 }
  if (++requests > 20) throw new HttpError(429, 'Tạm giới hạn tải ảnh. Thử lại sau một phút.')
  const result = await fetchKnowledgeImage(url, c.env)
  return new Response(result.bytes, { headers: { 'Content-Type': result.type, 'X-Content-Type-Options': 'nosniff', 'Cache-Control': 'private, max-age=300', Vary: 'Authorization', 'Cross-Origin-Resource-Policy': 'same-origin', 'Content-Security-Policy': "default-src 'none'; sandbox" } })
})
