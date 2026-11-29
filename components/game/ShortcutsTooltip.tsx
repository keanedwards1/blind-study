"use client";

import { useSyncExternalStore } from "react";

/** One line of the tooltip: the keys pressed together (or, with `either`, any one of them), then what they do. */
export type Shortcut = [keys: string[], action: string, either?: "either"];

const isMac = () => /Mac|iPhone|iPad/.test(navigator.userAgent);
const noSubscribe = () => () => {};
/** The ⌘/Ctrl key as printed on this keyboard: ⌘ on Apple devices, Ctrl elsewhere (and on the server). */
export function useModKey() {
  return useSyncExternalStore(noSubscribe, isMac, () => false) ? "⌘" : "Ctrl";
}

/**
 * A keyboard icon that shows a page's keyboard shortcuts while it's hovered or focused. The card fades and rises into place,
 * and fades out when you leave (visibility is transitioned too, so it stays visible until the fade ends). Its top padding
 * bridges the gap under the icon so the pointer can move onto the card without closing it.
 */
export default function ShortcutsTooltip({
  shortcuts,
  align = "right",
  tone = "site",
  className = "",
}: {
  shortcuts: Shortcut[];
  /** Which edge of the icon the card lines up with. */
  align?: "left" | "center" | "right";
  /**
   * "site": the site's panel colours (the stage IDE). "game": the scene's colours (the --n-* tokens, which follow light and
   * dark mode) tinted with the world's colour (--world, set by the page), for the world pages.
   */
  tone?: "site" | "game";
  className?: string;
}) {
  const place = { left: "left-0", center: "left-1/2 -translate-x-1/2", right: "right-0" }[align];
  const t = TONES[tone];
  return (
    <div className={`group/keys relative ${className}`}>
      <button
        type="button"
        aria-label="Keyboard shortcuts"
        aria-describedby="keyboard-shortcuts"
        className="grid h-8 w-8 cursor-help place-items-center rounded opacity-70 group-hover/keys:opacity-100 focus-visible:opacity-100"
      >
        <KeyboardIcon />
      </button>
      <div
        id="keyboard-shortcuts"
        role="tooltip"
        className={`pointer-events-none invisible absolute top-full z-40 ${place} -translate-y-1 pt-1.5 opacity-0 transition-[opacity,translate,visibility] duration-150 ease-out group-focus-within/keys:pointer-events-auto group-focus-within/keys:visible group-focus-within/keys:translate-y-0 group-focus-within/keys:opacity-100 group-hover/keys:pointer-events-auto group-hover/keys:visible group-hover/keys:translate-y-0 group-hover/keys:opacity-100 motion-reduce:translate-y-0`}
      >
        <div className={`flex flex-col gap-2 rounded border p-3 text-left text-xs shadow-xl ${t.card}`}>
          <p className={`tracking-wide uppercase ${t.muted}`}>Keyboard shortcuts</p>
          <dl className="grid grid-cols-[auto_auto] items-center gap-x-4 gap-y-2">
            {shortcuts.map(([keys, action, either]) => (
              <div key={action} className="contents">
                <dt className="flex items-center gap-1 whitespace-nowrap">
                  {keys.map((k, i) => (
                    <span key={k} className="flex items-center gap-1">
                      {i > 0 && <span className={t.muted}>{either ? "/" : "+"}</span>}
                      <Kbd className={t.kbd}>{k}</Kbd>
                    </span>
                  ))}
                </dt>
                <dd className="whitespace-nowrap">{action}</dd>
              </div>
            ))}
          </dl>
        </div>
      </div>
    </div>
  );
}

const TONES = {
  site: { card: "border-line bg-panel text-fg", muted: "text-muted", kbd: "border-line text-fg" },
  game: {
    card: "border-[color-mix(in_srgb,var(--world,var(--n-amber))_35%,var(--n-card-line))] bg-[color-mix(in_srgb,var(--n-sky-2)_88%,var(--world,var(--n-amber)))] text-(--n-ink) shadow-(color:--n-shadow)",
    muted: "text-(--n-dim)",
    kbd: "border-(--n-ghost-line) bg-(--n-ghost-bg) text-(--n-ink)",
  },
};

function Kbd({ children, className }: { children: React.ReactNode; className: string }) {
  return (
    <kbd className={`inline-block min-w-5 rounded border border-b-2 px-1.5 py-px text-center font-sans text-[11px] leading-4 font-medium ${className}`}>
      {children}
    </kbd>
  );
}

function KeyboardIcon() {
  return (
    <svg width="18" height="18" viewBox="0 0 20 20" fill="none" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" aria-hidden="true">
      <rect x="1.75" y="4.75" width="16.5" height="10.5" rx="1.75" />
      <path d="M5 8h.01M8 8h.01M11 8h.01M14 8h.01M5 11h.01M15 11h.01M8 11h4" strokeWidth="1.75" />
    </svg>
  );
}
