"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { Fragment, useEffect, useRef, useState } from "react";
import { audio, sfx, useMusic } from "@/lib/audio/engine";
import { load, save, useSolved } from "@/lib/storage";
import { type LevelInfo, type LevelState, levelStates, loadAttempt, savePlacement, useHydrated, usePlacement, useQuizPassed, useResults } from "@/lib/python-progress";
import { struggles, useMisses, useRepClears } from "@/lib/concept-progress";
import GameShell from "./GameShell";
import { Leaf, Lock } from "./icons";
import Scenery from "./Scenery";
import ShortcutsTooltip from "./ShortcutsTooltip";
import { type Biome, BIOME_NAME, WORLD_THEME, worldInk } from "./theme";
import { Button } from "./ui";

export type MapWorld = LevelInfo & { title: string; kind: "python" | "blind"; concepts: { id: string; title: string; problems: string[] }[] };

const WELCOME_KEY = "python:welcomed";
type Dir = "left" | "right" | "up" | "down";

/** First visit only: a calm opening scene. Starting also switches the sound on (browsers need a click for that). */
function Welcome({ onBegin }: { onBegin: () => void }) {
  const icons = [1, 4, 6, 9];
  return (
    <div className="relative flex flex-1 flex-col items-center justify-center gap-8 px-6 py-16 text-center">
      <div className="flex items-end gap-4">
        {icons.map((n, i) => {
          const { Icon } = WORLD_THEME[n];
          return (
            <span key={n} className="n-sway n-rise-in" style={{ animationDelay: `${i * 160}ms, ${i * 160}ms` }}>
              <Icon size={i === 2 ? 72 : 52} />
            </span>
          );
        })}
      </div>
      <h1 className="font-display n-rise-in text-5xl font-extrabold text-(--n-ink) sm:text-6xl" style={{ animationDelay: "300ms" }}>
        Learn Python
      </h1>
      <p className="n-fade max-w-md text-lg text-(--n-dim)" style={{ animationDelay: "600ms" }}>
        A trail from the first seed to the firelands. Ten worlds, one guardian at the end of each.
      </p>
      <div className="n-rise-in" style={{ animationDelay: "900ms" }}>
        <Button onClick={onBegin}>Begin the trail</Button>
      </div>
    </div>
  );
}

const BANDS: { biome: Biome; worlds: number[]; reverse: boolean }[] = [
  { biome: "soil", worlds: [1, 2, 3], reverse: false },
  { biome: "forest", worlds: [4, 5, 6, 7], reverse: true },
  { biome: "fire", worlds: [8, 9, 10], reverse: false },
];

const STATE_NOTE: Partial<Record<LevelState, string>> = { mastered: "Complete", "placed-out": "Skipped ahead", "coming-soon": "Coming soon" };

export default function WorldMap({ worlds, leavesTotal }: { worlds: MapWorld[]; leavesTotal: Record<number, number> }) {
  const hydrated = useHydrated();
  const router = useRouter();
  const placement = usePlacement();
  const solved = useSolved();
  const quiz = useQuizPassed();
  const results = useResults();
  const misses = useMisses();
  const reps = useRepClears();
  const [welcomed, setWelcomed] = useState(false);
  const [shaking, setShaking] = useState<number | null>(null);
  useMusic("forest");
  // The selected world wears the glowing ring (the one "You are here" has until you move it). It follows keyboard focus;
  // `dir` is the arrow that moved it there, which slides its ring in from that side.
  const [selected, setSelected] = useState<{ n: number; dir?: Dir } | null>(null);
  const arriving = useRef<Dir | null>(null);

  // Keyboard: the arrow keys move the selection to the nearest open world in that direction, going by where the worlds sit
  // on screen (the trail zig-zags on wide screens and is one column on phones). Enter opens the selected world.
  useEffect(() => {
    const STEP: Record<string, [number, number, Dir]> = {
      ArrowRight: [1, 0, "right"],
      ArrowLeft: [-1, 0, "left"],
      ArrowDown: [0, 1, "down"],
      ArrowUp: [0, -1, "up"],
    };
    const center = (el: Element) => {
      const r = el.getBoundingClientRect();
      return { x: r.left + r.width / 2, y: r.top + r.height / 2 };
    };
    const onKey = (e: KeyboardEvent) => {
      if (e.defaultPrevented || e.altKey || e.ctrlKey || e.metaKey || e.shiftKey) return;
      if (document.querySelector("[role=dialog]")) return;
      const t = e.target instanceof Element ? e.target : null;
      if (t?.closest("input, textarea, select, [contenteditable]")) return;
      const worlds = [...document.querySelectorAll<HTMLButtonElement>("button[data-clearing]")].filter((b) => b.dataset.locked !== "true");
      if (!worlds.length) return;
      // Moves go from the focused world, else the highlighted one (where "You are here" is, until you've moved), else the
      // furthest one open.
      const focused = worlds.find((b) => b === document.activeElement);
      const from = focused ?? worlds.find((b) => b.dataset.selected === "true") ?? worlds[worlds.length - 1];
      const go = (b: HTMLButtonElement, dir: Dir) => {
        e.preventDefault();
        arriving.current = dir;
        b.focus({ preventScroll: true });
        const still = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
        b.scrollIntoView({ block: "nearest", behavior: still ? "auto" : "smooth" });
      };

      if (e.key === "Enter") {
        // On a focused world the button handles Enter itself.
        if (e.repeat || focused || (t !== null && t !== document.body)) return;
        e.preventDefault();
        from.click();
        return;
      }
      const step = STEP[e.key];
      if (!step) return;
      // Nearest world ahead in that direction, favouring ones in line with this one.
      const origin = center(from);
      let best: HTMLButtonElement | null = null;
      let bestScore = Infinity;
      for (const b of worlds) {
        const c = center(b);
        const ahead = (c.x - origin.x) * step[0] + (c.y - origin.y) * step[1];
        if (ahead < 8) continue;
        const aside = Math.abs(step[0] ? c.y - origin.y : c.x - origin.x);
        const score = ahead + aside * 2;
        if (score < bestScore) [best, bestScore] = [b, score];
      }
      if (best) go(best, step[2]);
      else e.preventDefault();
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, []);

  if (!hydrated) return <GameShell themed biome="forest">{null}</GameShell>;

  if (!welcomed && !load<boolean>(WELCOME_KEY, false)) {
    return (
      <GameShell themed biome="forest">
        <Welcome
          onBegin={() => {
            audio().unlock();
            sfx("start");
            save(WELCOME_KEY, true);
            setWelcomed(true);
          }}
        />
      </GameShell>
    );
  }

  const states = levelStates(worlds, placement, solved, quiz);
  const selectedN = selected?.n ?? states.indexOf("current") + 1;
  const leaves = (w: MapWorld) => w.problems.reduce((s, slug) => s + (results[slug]?.stars ?? 0), 0);
  const shakyCount = (w: MapWorld) => (w.kind === "python" ? struggles(w.n, w.concepts, results, loadAttempt, misses, reps, (s) => s).length : 0);

  function open(w: MapWorld, state: LevelState) {
    if (state === "locked" || state === "coming-soon") {
      sfx("locked");
      setShaking(w.n);
      setTimeout(() => setShaking(null), 340);
      return;
    }
    sfx("click");
    router.push(`/python/world/${w.n}`);
  }

  const clearing = (n: number) => {
    const w = worlds[n - 1];
    const state = states[n - 1];
    const { Icon, color } = WORLD_THEME[n];
    const locked = state === "locked" || state === "coming-soon";
    return (
      <button
        type="button"
        onClick={() => open(w, state)}
        data-clearing
        className={`n-clearing shrink-0 ${shaking === n ? "n-shake" : ""}`}
        data-current={state === "current"}
        data-selected={n === selectedN}
        data-arrive={n === selected?.n ? selected.dir : undefined}
        onFocus={() => {
          if (!locked) setSelected({ n, dir: arriving.current ?? undefined });
          arriving.current = null;
        }}
        data-locked={locked}
        style={{ "--world": color } as React.CSSProperties}
        aria-label={`World ${n}: ${w.title}${locked ? " (locked)" : ""}`}
      >
        {state === "current" && <span className="absolute -top-6 rounded-full bg-[#e9b44c] px-2 py-0.5 text-[11px] font-semibold text-[#22170e]">You are here</span>}
        <span className="ring relative">
          <span className={locked ? "opacity-40" : "n-sway"}>
            <Icon size={58} />
          </span>
          {locked && (
            <span className="absolute grid h-9 w-9 place-items-center rounded-full bg-(--n-chip) text-(--n-dim)">
              <Lock size={18} />
            </span>
          )}
        </span>
        <span className="text-[11px] tracking-wide text-(--n-dim) uppercase">World {n}</span>
        <span className="font-display text-sm leading-snug font-semibold" style={{ color: locked ? "var(--n-faint)" : worldInk(color) }}>
          {w.title}
        </span>
        <span className="flex items-center gap-1 text-xs text-(--n-dim)">
          <Leaf size={13} /> {leaves(w)}/{leavesTotal[n]}
        </span>
        {STATE_NOTE[state] && <span className="text-[11px] text-(--n-faint)">{STATE_NOTE[state]}</span>}
        {!locked && shakyCount(w) > 0 && (
          <span className="rounded-md bg-[#ff7a2f]/20 px-1.5 py-0.5 text-[11px] font-semibold text-(--n-warn)" title="Concepts that could use a few reps">
            {shakyCount(w)} to rep
          </span>
        )}
      </button>
    );
  };

  return (
    <GameShell themed biome="forest" title={
        <div className="flex items-center justify-center gap-1">
          <h1 className="font-display text-2xl font-extrabold">The trail</h1>
          <ShortcutsTooltip
            align="center"
            tone="game"
            className="hidden text-(--n-dim) sm:block"
            shortcuts={[
              [["←", "→", "↑", "↓"], "Move between worlds", "either"],
              [["Enter"], "Open the selected world"],
            ]}
          />
        </div>
      }
    >
      <div className="mx-auto flex w-full max-w-5xl flex-col px-4 pt-6 pb-14">
        {!placement && (
          <div className="n-card n-rise-in mx-auto mb-8 flex max-w-xl flex-col items-center gap-4 p-6 text-center">
            <p className="font-display text-xl font-semibold">Where does your trail start?</p>
            <p className="text-(--n-dim)">Take the 20-task placement test to find your starting world, or start at the very first seed.</p>
            <div className="flex flex-wrap justify-center gap-3">
              <Button href="/python/placement">Placement test</Button>
              <Button ghost onClick={() => savePlacement({ level: 1, at: Date.now(), results: [] })}>
                Start at world 1
              </Button>
            </div>
          </div>
        )}

        {BANDS.map((band, b) => (
          <Fragment key={band.biome}>
            {b > 0 && (
              <div className={`flex ${BANDS[b - 1].reverse ? "sm:justify-start" : "sm:justify-end"} justify-center px-16`}>
                <span className="n-trail down" />
              </div>
            )}
            <section className="game n-themed relative overflow-hidden rounded-3xl px-4 py-10 sm:px-8" data-biome={band.biome} style={{ minHeight: 280 }}>
              <Scenery biome={band.biome} />
              <p className="font-display relative mb-12 text-center text-sm tracking-[0.2em] text-(--n-dim) uppercase">{BIOME_NAME[band.biome]}</p>
              <div className={`relative flex flex-col items-center sm:items-start ${band.reverse ? "sm:flex-row-reverse" : "sm:flex-row"}`}>
                {band.worlds.map((n, i) => (
                  <Fragment key={n}>
                    {i > 0 && (
                      <>
                        <span className="n-trail hidden sm:block" />
                        <span className="n-trail down my-2 sm:hidden" />
                      </>
                    )}
                    {clearing(n)}
                  </Fragment>
                ))}
              </div>
            </section>
          </Fragment>
        ))}

        {placement && (
          <p className="mt-8 text-center text-xs text-(--n-faint)">
            Placed at world {placement.level} ·{" "}
            <Link href="/python/placement" className="underline hover:text-(--n-dim)">
              retake the placement test
            </Link>
          </p>
        )}
      </div>
    </GameShell>
  );
}
