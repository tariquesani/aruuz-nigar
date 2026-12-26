import type { Fit } from "./types";

export const FIT_LABEL: Record<Fit, string> = {
  exact: "in the bahr",
  variant: "variant of the bahr",
  guess: "fits with a guessed izafat",
  other: "another meter",
  none: "no meter found",
};

export const FIT_CLASS: Record<Fit, string> = {
  exact: "ok",
  variant: "ok",
  guess: "warn",
  other: "warn",
  none: "bad",
};

export type Beat = "L" | "S" | "X";

export function beats(code: string): Beat[] {
  const out: Beat[] = [];
  for (const ch of code) {
    if (ch === "=") out.push("L");
    else if (ch === "-") out.push("S");
    else if (ch === "x") out.push("X");
  }
  return out;
}

/** Split a meter pattern like "=-==/=-==+..." into feet and the caesura position. */
export function splitPattern(pattern: string): { feet: string[]; caesuraAfter: number | null } {
  const halves = pattern.split("+");
  const feet: string[] = [];
  let caesuraAfter: number | null = null;
  halves.forEach((h, i) => {
    h.split("/").forEach((f) => f && feet.push(f));
    if (i < halves.length - 1) caesuraAfter = feet.length - 1;
  });
  return { feet, caesuraAfter };
}

export function pct(a: number, b: number): number {
  return b ? Math.round((100 * a) / b) : 0;
}
