import { useEffect, useRef, useState } from "react";
import type { Atlas, DivanIndex, GhazalFull, PoemView, PoetsList } from "./types";

export class ApiError extends Error {
  status: number;
  constructor(message: string, status: number) {
    super(message);
    this.status = status;
  }
}

async function request<T>(url: string, init?: RequestInit): Promise<T> {
  let res: Response;
  try {
    res = await fetch(url, init);
  } catch {
    throw new ApiError("Could not reach the Aruuz server. Is it running?", 0);
  }
  let body: unknown = null;
  try {
    body = await res.json();
  } catch {
    /* non-JSON error page */
  }
  if (!res.ok) {
    const msg = (body as { error?: string } | null)?.error ?? `Request failed (${res.status})`;
    throw new ApiError(msg, res.status);
  }
  return body as T;
}

// GET responses are cached for the session: the atlas and the divan do not
// change while the page is open, and revisiting a ghazal should be instant.
const cache = new Map<string, Promise<unknown>>();

function cachedGet<T>(url: string): Promise<T> {
  let p = cache.get(url) as Promise<T> | undefined;
  if (!p) {
    p = request<T>(url);
    cache.set(url, p);
    p.catch(() => cache.delete(url)); // let a failed request be retried
  }
  return p;
}

const ghazalUrl = (n: number, poet?: string) =>
  poet && poet !== "ghalib"
    ? `/api/poets/ghazal?p=${encodeURIComponent(poet)}&n=${n}`
    : `/api/ghalib/ghazal?n=${n}`;

/** where a poet's pages live in the studio */
export const poetBase = (poet?: string) => (poet && poet !== "ghalib" ? `/poets/${poet}` : "/ghalib");

export const api = {
  atlas: () => cachedGet<Atlas>("/api/atlas"),
  /** a poet's ghazal index; no slug (or "ghalib") is Ghalib's divan */
  divan: (poet?: string) =>
    cachedGet<DivanIndex>(poet && poet !== "ghalib" ? `/api/poets/index?p=${encodeURIComponent(poet)}` : "/api/ghalib/index"),
  ghazal: (n: number, poet?: string) => cachedGet<GhazalFull>(ghazalUrl(n, poet)),
  prefetchGhazal: (n: number, poet?: string) => {
    void cachedGet<GhazalFull>(ghazalUrl(n, poet)).catch(() => undefined);
  },
  poets: () => cachedGet<PoetsList>("/api/poets"),
  /** readers' verdicts on guesses, keyed "poet:ghazal:line:word:kind" */
  feedback: (poet: string, ghazal: number) =>
    request<{ tallies: Record<string, { right?: number; wrong?: number }> }>(
      `/api/feedback?poet=${encodeURIComponent(poet)}&ghazal=${ghazal}`,
    ),
  sendFeedback: (body: { poet: string; ghazal: number; line: number; word: number; kind: string; verdict: "right" | "wrong"; text?: string }) =>
    request<{ ok: boolean; tally: { right?: number; wrong?: number } }>("/api/feedback", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body),
    }),
  taqti: (text: string, signal?: AbortSignal) =>
    request<PoemView>("/api/taqti", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ text }),
      signal,
    }),
};

export interface Loadable<T> {
  data: T | null;
  error: string | null;
  loading: boolean;
  retry: () => void;
}

/** Load a cached GET; re-runs when `key` changes. */
export function useLoad<T>(load: () => Promise<T>, key: unknown): Loadable<T> {
  const [state, setState] = useState<{ data: T | null; error: string | null; loading: boolean }>({
    data: null,
    error: null,
    loading: true,
  });
  const [attempt, setAttempt] = useState(0);
  const lastKey = useRef<unknown>(key);
  useEffect(() => {
    let alive = true;
    // a new key drops the old data (no ghazal N shown under N+1); a retry keeps it
    const sameKey = Object.is(lastKey.current, key);
    lastKey.current = key;
    setState((s) => ({ data: sameKey ? s.data : null, error: null, loading: true }));
    load().then(
      (data) => alive && setState({ data, error: null, loading: false }),
      (e: unknown) =>
        alive && setState({ data: null, error: e instanceof Error ? e.message : String(e), loading: false }),
    );
    return () => {
      alive = false;
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [key, attempt]);
  return { ...state, retry: () => setAttempt((a) => a + 1) };
}
