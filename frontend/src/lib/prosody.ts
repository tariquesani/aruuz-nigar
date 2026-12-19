import type { Fit } from "./types";

/** Colour for a bahr family, stable across pages. */
const BAHR_COLORS: Record<string, string> = {
  "رمل": "#b5651d",
  "ہزج": "#1d6fa8",
  "مضارع": "#7a3fa0",
  "مجتث": "#2f7d4f",
  "خفیف": "#c2843a",
  "رجز": "#a8326e",
  "متقارب": "#2a8f9c",
  "متدارک": "#6b8e23",
  "زمزمہ": "#8a6d3b",
  "ہندی": "#5b6aa8",
  "کامل": "#b03a48",
  "وافر": "#3d7ea6",
  "سریع": "#946b2d",
  "منسرح": "#6c5b7b",
  "مقتضب": "#4f7c6e",
  "طویل": "#7d5a3c",
  "مدید": "#9b5d73",
  "بسیط": "#5f7f3a",
  "قریب": "#4d6c8c",
  "جدید": "#8c6d4d",
  "مشاکل": "#6d8c4d",
  "جمیل": "#8c4d6d",
  "رباعی": "#3b2f25",
};

export function bahrColor(bahr: string | null | undefined): string {
  if (!bahr) return "#b9ad99";
  return BAHR_COLORS[bahr] ?? "#8f8273";
}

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

export const UNIT_NAMES: Record<string, { urdu: string; roman: string; hint: string }> = {
  Sk: { urdu: "سببِ خفیف", roman: "sabab-e-khafīf", hint: "light cord: a moving letter + a still one (one long)" },
  Ss: { urdu: "سببِ ثقیل", roman: "sabab-e-saqīl", hint: "heavy cord: two moving letters (two shorts)" },
  Wm: { urdu: "وتدِ مجموع", roman: "watad-e-majmūʿ", hint: "joined peg: two moving + a still (short, long)" },
  Wf: { urdu: "وتدِ مفروق", roman: "watad-e-mafrūq", hint: "split peg: moving, still, moving (long, short)" },
  H: { urdu: "حرفِ متحرک", roman: "ḥarf", hint: "a single moving letter (one short)" },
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

/** Long and short as the classical marks, written right to left. */
export function marks(code: string): string {
  return [...code].map((c) => (c === "=" ? "—" : c === "-" ? "◡" : c === "x" ? "×" : "")).join(" ");
}

const URDU_DIGITS = "۰۱۲۳۴۵۶۷۸۹";
export function urduNum(n: number): string {
  return String(n).replace(/\d/g, (d) => URDU_DIGITS[Number(d)]);
}

export function pct(a: number, b: number): number {
  return b ? Math.round((100 * a) / b) : 0;
}

/** The size word of a meter name (مربع / مسدس / مثمن) in English. */
export const SIZE_EN: Record<string, string> = {
  "مربع": "4 feet",
  "مسدس": "6 feet",
  "مثمن": "8 feet",
};
