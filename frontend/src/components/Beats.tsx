import type { CSSProperties } from "react";
import { Urdu } from "./ui";
import "./beats.css";

/*
 * A meter drawn as bars, read from the right: a long bar for a long syllable, a short bar for a short
 * one, and a split bar, "(=)" in the pattern, for a place that takes one long or two shorts.
 */

export const feetOf = (pattern: string) => pattern.split(/[/+]/).filter(Boolean);
const length = (foot: string) => (foot.match(/=/g)?.length ?? 0) * 2 + (foot.match(/-/g)?.length ?? 0);

function Foot({ code }: { code: string }) {
  return (
    <>
      {(code.match(/\(=\)|[=\-x]/g) ?? []).map((c, i) => (
        <i key={i} className={c === "-" ? "s" : c === "=" ? "l" : "l e"} />
      ))}
    </>
  );
}

/** Small, for rows: every pattern on one scale. */
export function Beats({ code }: { code: string }) {
  return (
    <span className="at-beats" aria-hidden="true">
      {feetOf(code).map((f, i) => (
        <span key={i}>
          <Foot code={f} />
        </span>
      ))}
    </span>
  );
}

interface FeetProps {
  pattern: string;
  names: string[];
  /** per foot: what it was before a zihaf changed it */
  was?: ({ sound: string; zihaf: string } | null)[];
}

/** Large: each foot's name over its bars, the feet a zihaf changed in gold with their origin under them. */
export function Feet({ pattern, names, was }: FeetProps) {
  const feet = feetOf(pattern);
  const changed = was?.some(Boolean);
  // a word gets the width of its bars, so the tightest foot sets the size: how many ems the whole line needs
  const total = feet.reduce((a, f) => a + length(f), 0);
  const ems = feet.map((f, i) => ((names[i] ?? "").replace(/[\u064b-\u065f\u0670]/g, "").length * 0.43 + 0.4) * (total / length(f)));
  return (
    <span className="at-line" style={{ "--ems": Math.max(11, ...ems).toFixed(2) } as CSSProperties}>
      {feet.map((f, i) => (
        <span key={i} style={{ flexGrow: length(f) }} className={was?.[i] ? "turned" : undefined}>
          <span className="at-word">
            <Urdu>{names[i]}</Urdu>
          </span>
          <span className="at-foot">
            <Foot code={f} />
          </span>
          {changed && (
            <span className="at-was">
              {was?.[i] && (
                <>
                  <Urdu>{was[i]!.sound}</Urdu>
                  <small>{was[i]!.zihaf}</small>
                </>
              )}
            </span>
          )}
        </span>
      ))}
    </span>
  );
}
