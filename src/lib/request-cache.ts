/** Bounded, memory-only GET cache. Epochs keep old requests from repopulating it after writes/logout. */
export function createRequestCache(maxEntries = 100, clock = Date.now) {
  let epoch = 0
  const entries = new Map<string, { expires: number; value: unknown }>()
  const pending = new Map<string, Promise<unknown>>()
  return {
    clear() {
      epoch++
      entries.clear()
      pending.clear()
    },
    async get<T>(key: string, load: () => Promise<T>, ttl: number): Promise<T> {
      const hit = entries.get(key)
      if (hit && hit.expires > clock()) return structuredClone(hit.value) as T
      entries.delete(key)
      let job = pending.get(key) as Promise<T> | undefined
      if (!job) {
        const started = epoch
        job = Promise.resolve().then(load).then((value) => {
          if (epoch === started && ttl > 0) {
            if (entries.size >= maxEntries) entries.delete(entries.keys().next().value!)
            entries.set(key, { value: structuredClone(value), expires: clock() + ttl })
          }
          return value
        }).finally(() => {
          if (pending.get(key) === job) pending.delete(key)
        })
        pending.set(key, job)
      }
      return structuredClone(await job)
    },
  }
}
