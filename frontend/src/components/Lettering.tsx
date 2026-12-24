import type lettering from "../lib/closingLettering.json";

export type Letters = typeof lettering;
export type LetteredLines = Letters["shers"][number]["lines"];

/**
 * Opening shers with a kashida drawn in each line, which brings the two lines to one width. The site's
 * Nastaliq font has no kashida, so these are its outlines (Noto Nastaliq Urdu, SIL OFL) set out letter by
 * letter: `at` holds shape, x, y in turn, 1000 units to the em from the line's right edge, and `pen` is
 * the drawn strokes. Only shers with a join in both lines that takes a kashida without changing how the
 * word reads are here. It is a large file, so it loads on its own.
 */
export const loadLetters = () => import("../lib/closingLettering.json").then((m) => m.default);

interface SherProps {
  letters: Pick<Letters, "glyphs">;
  lines: LetteredLines;
  /** width of the longest line this can hold, in 1000ths of an em */
  wide?: number;
}

/** The drawing is hidden from screen readers; put the sher's text beside it. */
export function LetteredSher({ letters, lines, wide = 18150 }: SherProps) {
  return (
    <svg viewBox={`-${wide} -2400 ${wide + 420} 5450`} aria-hidden="true" focusable="false">
      {lines.map((l, n) => (
        <g key={n} transform={`translate(0 ${n * 2350})`}>
          {l.at.map((shape, k) => k % 3 === 0 && <path key={k} d={letters.glyphs[shape]} transform={`translate(${l.at[k + 1]} ${l.at[k + 2]})`} />)}
          <path d={l.pen} />
        </g>
      ))}
    </svg>
  );
}
