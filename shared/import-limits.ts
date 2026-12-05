export const IMPORT_BODY_MAX_CHARS = 60_000
export const DEFAULT_PAGE_MAX_BYTES = 512_000
export const PAGE_MAX_BYTES_BY_HOST: Record<string, number> = { 'www.baeldung.com': 1_024_000 }
export function pageMaxBytes(host: string) { return PAGE_MAX_BYTES_BY_HOST[host.toLowerCase()] ?? DEFAULT_PAGE_MAX_BYTES }
export function formatKB(bytes: number) { return `${(bytes / 1000).toLocaleString('vi-VN', { maximumFractionDigits: 1 })} KB` }
