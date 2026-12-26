import type { ReactNode } from "react";
import { beats, splitPattern } from "../lib/prosody";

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
