/**
 * Cache leve Stale-While-Revalidate (SWR) em memória + sessionStorage.
 * Permite que /painel, /admin e demais telas abram em 0ms ao navegar entre abas,
 * atualizando silenciosamente em segundo plano.
 */

interface CacheEntry<T> {
  ts: number;
  data: T;
}

const memCache = new Map<string, CacheEntry<unknown>>();

export function swrGet<T>(key: string, maxAgeMs: number = 120_000): T | null {
  const now = Date.now();
  const inMem = memCache.get(key);
  if (inMem && now - inMem.ts < maxAgeMs) {
    return inMem.data as T;
  }
  if (typeof window !== "undefined") {
    try {
      const raw = sessionStorage.getItem(`po_swr_${key}`);
      if (raw) {
        const parsed = JSON.parse(raw) as CacheEntry<T>;
        if (parsed && now - parsed.ts < maxAgeMs) {
          memCache.set(key, parsed);
          return parsed.data;
        }
      }
    } catch {}
  }
  return null;
}

export function swrSet<T>(key: string, data: T): void {
  const entry: CacheEntry<T> = { ts: Date.now(), data };
  memCache.set(key, entry);
  if (typeof window !== "undefined") {
    try {
      sessionStorage.setItem(`po_swr_${key}`, JSON.stringify(entry));
    } catch {}
  }
}

export function swrInvalidate(keyPrefix?: string): void {
  if (!keyPrefix) {
    memCache.clear();
    return;
  }
  for (const k of Array.from(memCache.keys())) {
    if (k.startsWith(keyPrefix)) memCache.delete(k);
  }
  if (typeof window !== "undefined") {
    try {
      for (let i = sessionStorage.length - 1; i >= 0; i--) {
        const k = sessionStorage.key(i);
        if (k && k.startsWith(`po_swr_${keyPrefix}`)) {
          sessionStorage.removeItem(k);
        }
      }
    } catch {}
  }
}
