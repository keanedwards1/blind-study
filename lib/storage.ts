"use client";

import { useEffect, useRef, useState, useSyncExternalStore } from "react";

const PREFIX = "drill:v1:";
const listeners = new Set<() => void>();
const cache = new Map<string, { raw: string | null; value: unknown }>();

function readRaw(key: string): string | null {
  try {
    return window.localStorage.getItem(PREFIX + key);
  } catch {
    return null;
  }
}

export function load<T>(key: string, fallback: T): T {
  if (typeof window === "undefined") return fallback;
  const raw = readRaw(key);
  const hit = cache.get(key);
  if (hit && hit.raw === raw) return (hit.value ?? fallback) as T;
  let value: unknown = fallback;
  if (raw !== null) {
    try {
      value = JSON.parse(raw);
    } catch {
      value = fallback;
    }
  }
  cache.set(key, { raw, value: raw === null ? null : value });
  return value as T;
}

export function save(key: string, value: unknown) {
  try {
    if (value === undefined) window.localStorage.removeItem(PREFIX + key);
    else window.localStorage.setItem(PREFIX + key, JSON.stringify(value));
  } catch {
    /* storage unavailable (private mode / quota) — progress just won't persist */
  }
  listeners.forEach((l) => l());
}

function subscribe(cb: () => void) {
  listeners.add(cb);
  const onStorage = (e: StorageEvent) => e.key?.startsWith(PREFIX) && cb();
  window.addEventListener("storage", onStorage);
  return () => {
    listeners.delete(cb);
    window.removeEventListener("storage", onStorage);
  };
}

/** Reactive localStorage value. Returns `fallback` during SSR / before hydration. */
export function useStored<T>(key: string, fallback: T): T {
  return useSyncExternalStore(
    subscribe,
    () => load(key, fallback),
    () => fallback,
  );
}

// ---- code drafts
// A problem's code is kept while you work on it, and for DRAFT_TTL_MS after you leave it (navigate away, close or hide the
// tab). Come back later and you start from the starter code again, so a retry is a real retry.
export const DRAFT_TTL_MS = 3 * 60_000;
type Draft = { code: string; at: number };
const draftKey = (slug: string) => `code:${slug}`;

/** The saved code for a problem, or null when there is none or it expired. (Older plain-string saves count as expired.) */
export function loadDraft(slug: string): string | null {
  const d = load<Draft | string | null>(draftKey(slug), null);
  if (!d || typeof d !== "object" || typeof d.code !== "string") return null;
  return Date.now() - d.at > DRAFT_TTL_MS ? null : d.code;
}
export function saveDraft(slug: string, code: string) {
  save(draftKey(slug), { code, at: Date.now() } satisfies Draft);
}
export function clearDraft(slug: string) {
  save(draftKey(slug), undefined);
}

/**
 * Editor code for a problem, saved as you type. When you leave the problem the draft is stamped with the time, and it is
 * dropped DRAFT_TTL_MS later. Returns the code, a setter (saves after a short pause) and `saveNow` (saves immediately).
 */
export function useDraft(slug: string, starter: string) {
  const [code, setCodeState] = useState<string>(() => loadDraft(slug) ?? starter);
  const latest = useRef(code);
  const dirty = useRef(false);
  const timer = useRef<ReturnType<typeof setTimeout> | undefined>(undefined);

  const flush = (slug: string, starter: string) => {
    clearTimeout(timer.current);
    dirty.current = false;
    if (latest.current === starter) clearDraft(slug);
    else saveDraft(slug, latest.current);
  };
  const saveNow = () => flush(slug, starter);

  useEffect(() => {
    // On leaving, restart the clock from now. Skip it when nothing is stored and nothing changed, so a draft that was
    // cleared on purpose (Replay) isn't brought back.
    const leave = () => {
      if (dirty.current || loadDraft(slug) !== null) flush(slug, starter);
    };
    const onHidden = () => document.visibilityState === "hidden" && leave();
    window.addEventListener("pagehide", leave);
    document.addEventListener("visibilitychange", onHidden);
    return () => {
      window.removeEventListener("pagehide", leave);
      document.removeEventListener("visibilitychange", onHidden);
      leave();
    };
  }, [slug, starter]);

  const setCode = (v: string) => {
    setCodeState(v);
    latest.current = v;
    dirty.current = true;
    clearTimeout(timer.current);
    timer.current = setTimeout(saveNow, 400);
  };

  return { code, setCode, saveNow };
}

// ---- progress helpers
export type Progress = Record<string, number>; // slug -> timestamp

const EMPTY: Progress = {};

export function useSolved() {
  return useStored<Progress>("solved", EMPTY);
}
export function useAttempted() {
  return useStored<Progress>("attempted", EMPTY);
}

export function markSolved(slug: string) {
  save("solved", { ...load<Progress>("solved", {}), [slug]: Date.now() });
}
/** Clears a problem's solved status. It stays in "attempted" so it still shows up as worked on. */
export function markUnsolved(slug: string) {
  const { [slug]: solvedAt, ...rest } = load<Progress>("solved", {});
  if (solvedAt === undefined) return;
  save("solved", rest);
  const attempted = load<Progress>("attempted", {});
  if (!attempted[slug]) save("attempted", { ...attempted, [slug]: solvedAt });
}
export function markAttempted(slug: string) {
  save("attempted", { ...load<Progress>("attempted", {}), [slug]: Date.now() });
}

export function exportAll(): string {
  const out: Record<string, unknown> = {};
  try {
    for (let i = 0; i < localStorage.length; i++) {
      const k = localStorage.key(i)!;
      if (k.startsWith(PREFIX)) out[k.slice(PREFIX.length)] = JSON.parse(localStorage.getItem(k)!);
    }
  } catch {
    /* ignore */
  }
  return JSON.stringify(out, null, 2);
}

export function importAll(json: string) {
  const data = JSON.parse(json) as Record<string, unknown>;
  for (const [k, v] of Object.entries(data)) save(k, v);
}
