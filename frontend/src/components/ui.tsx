import { useCallback, useState, type ReactNode } from "react";
import { beats, splitPattern, UNIT_NAMES } from "../lib/prosody";
import type { Unit } from "../lib/types";

export function Chip({ children, tone, title }: { children: ReactNode; tone?: string; title?: string }) {
  return (
    <span className={`chip ${tone ?? ""}`} title={title}>
      {children}
    </span>
  );
}

export function Urdu({ children, className, as = "span" }: { children: ReactNode; className?: string; as?: "span" | "div" | "p" }) {
  const Tag = as;
  return (
    <Tag className={`urdu ${className ?? ""}`} lang="ur" dir="rtl">
      {children}
    </Tag>
  );
}

export function Loading({ lines = 3, label }: { lines?: number; label?: string }) {
  return (
    <div className="stack" aria-busy="true" aria-label={label ?? "Loading"}>
      {label && (
        <div className="row muted small">
          <span className="spinner" /> {label}
        </div>
      )}
      {Array.from({ length: lines }).map((_, i) => (
        <div key={i} className="skeleton" style={{ height: i === 0 ? 70 : 46, opacity: 1 - i * 0.15 }} />
      ))}
    </div>
  );
}

export function ErrorBox({ error, retry }: { error: string; retry?: () => void }) {
  return (
    <div className="error-box spread" role="alert">
      <span>{error}</span>
      {retry && (
        <button className="btn" onClick={retry}>
          Try again
        </button>
      )}
    </div>
  );
}

/**
 * The rhythm of a line or meter as blocks, read right to left: a tall dark
 * block for a long syllable, a small light one for a short, hatched for a
 * syllable that can go either way. "/" separates feet, "+" marks the caesura.
 */
export function Rhythm({ code, small, title, bad }: { code: string; small?: boolean; title?: string; bad?: Set<number> }) {
  const { feet, caesuraAfter } = splitPattern(code);
  let n = 0;
  return (
    <span className={`rhythm ${small ? "small" : ""}`} title={title} aria-label={title ?? `rhythm ${code}`} role="img">
      {feet.map((f, fi) => (
        <span key={fi} style={{ display: "contents" }}>
          <span className="foot">
            {beats(f).map((b, i) => {
              const k = n++;
              return <i key={i} className={`${b} ${bad?.has(k) ? "bad" : ""}`} />;
            })}
          </span>
          {caesuraAfter === fi && <span className="caesura" />}
        </span>
      ))}
    </span>
  );
}

export function UnitChips({ parts }: { parts: (Unit | { type: string; code: string; urdu?: string })[] }) {
  return (
    <span className="units">
      {parts.map((p, i) => {
        const key = "kind" in p ? p.kind : p.type;
        const label = "label" in p ? p.label : (p.urdu ?? UNIT_NAMES[p.type]?.urdu ?? p.type);
        return (
          <span key={i} className={`unit ${key}`} title={`${label} (${p.code})`}>
            <span className="urdu" style={{ lineHeight: 1.6 }}>
              {label}
            </span>
          </span>
        );
      })}
    </span>
  );
}

export function UnitLegend() {
  return (
    <div className="legend">
      {Object.entries(UNIT_NAMES).map(([k, v]) => (
        <span key={k} title={v.hint}>
          <span className={`unit ${k}`}>&nbsp;</span>
          {v.roman}
        </span>
      ))}
    </div>
  );
}

export function RhythmLegend() {
  return (
    <div className="legend">
      <span>
        <Rhythm code="=" small /> long (—)
      </span>
      <span>
        <Rhythm code="-" small /> short (◡)
      </span>
      <span>
        <Rhythm code="x" small /> either
      </span>
      <span>right to left, as the line is read</span>
    </div>
  );
}

export function FitMeter({ fit, total }: { fit: number; total: number }) {
  const p = total ? (100 * fit) / total : 0;
  const color = p >= 90 ? "var(--ok)" : p >= 70 ? "#7bb38f" : p >= 50 ? "var(--warn)" : "var(--bad)";
  return (
    <div className="fit-meter" title={`${fit} of ${total} lines scan in the ghazal's bahr`}>
      <div style={{ width: `${p}%`, background: color }} />
    </div>
  );
}

/** A floating tooltip that follows the pointer. */
export function useTooltip() {
  const [tip, setTip] = useState<{ x: number; y: number; content: ReactNode } | null>(null);
  const show = useCallback((e: { clientX: number; clientY: number }, content: ReactNode) => {
    setTip({ x: e.clientX, y: e.clientY, content });
  }, []);
  const hide = useCallback(() => setTip(null), []);
  const node = tip ? (
    <div
      className="tooltip"
      style={{
        left: Math.min(tip.x + 14, window.innerWidth - 330),
        top: Math.min(tip.y + 14, window.innerHeight - 120),
      }}
    >
      {tip.content}
    </div>
  ) : null;
  return { show, hide, node };
}
