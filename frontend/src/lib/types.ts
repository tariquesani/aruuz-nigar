// Shapes returned by the Flask API (see aruuz/utils/taqti_view.py,
// aruuz/ghalib.py and aruuz/prosody_atlas.py).

export type Weight = "=" | "-" | "x";

export interface Piece {
  t: string;
  style: "normal" | "silent" | "dropped" | "wasl" | "ataf";
  before?: string;
  after?: string;
}

export interface Harakat {
  t: string;
  mark: "/" | "o";
}

export interface Syllable {
  word_index: number;
  raw: string;
  weight: "=" | "-";
  foot: number;
  extra: boolean;
  pieces: Piece[];
  text: string;
  harakat: Harakat[];
}

export interface FootPart {
  type: "Sk" | "Ss" | "Wm" | "Wf" | "H";
  code: string;
  urdu: string;
  roman: string;
  length: number;
  syllables?: number[];
}

export interface LineFoot {
  index: number;
  name: string;
  code: string;
  resolved: string;
  syllables: Syllable[];
  parts: FootPart[];
  caesura_after: boolean;
  taqti: string;
}

export interface PoetInfo {
  slug: string;
  name: string;
  name_en: string;
  years: string;
  /** still under copyright: imported for local study, not committed */
  local_only?: boolean;
}
export interface PoetsList {
  poets: (PoetInfo & {
    totals: { ghazals: number; shers: number; lines: number; lines_fit: number; fit_rate: number };
    top_bahrs: { bahr: string; ghazals: number }[];
  })[];
}

export interface WordNote {
  key: string;
  title: string;
  text: string;
}

export interface BlameSuspect {
  index: number;
  word: string;
  codes: string[];
  needed: string;
  notes?: WordNote[];
  hints?: WordNote[];
}

export interface Blame {
  fits: boolean;
  suspects: BlameSuspect[];
}

export type Fit = "exact" | "variant" | "guess" | "other" | "none";

/** a reading the text does not mark, which readers are asked to confirm */
export interface LineGuess {
  kind: "izafat";
  word_index: number;
  word: string;
  text: string;
}

export interface LineView {
  text: string;
  line_index: number;
  scanned: boolean;
  fit: Fit;
  fits_dominant: boolean;
  alternatives: string[];
  meter_name?: string;
  meter_roman?: string;
  full_code?: string;
  resolved_code?: string;
  words?: string[];
  word_notes?: WordNote[][];
  guess?: LineGuess;
  /** meter-level rules the reading needed (taskeen-e-ausat, takhniq) */
  line_notes?: WordNote[];
  approximate?: boolean;
  feet?: LineFoot[];
  syllables?: Syllable[];
  blame?: Blame | null;
}

export interface DominantMeter {
  meter_name: string;
  meter_roman: string;
  feet: { name: string; code: string; parts: FootPart[] }[];
  caesura_after: number | null;
  engine_choice?: string | null;
  variants?: string[];
}

export interface PoemView {
  dominant: DominantMeter | null;
  lines: LineView[];
}

export interface Rhyme {
  radeef: string;
  radeef_pass: boolean;
  qafiya_suffix: string;
  qafiya_words: Record<string, { word: string; status: string }>;
}

export interface GhazalSummary {
  number: number;
  /** poet slug; absent for Ghalib */
  poet?: string;
  title?: string;
  radeef_section: string;
  matla: [string, string];
  num_shers: number;
  num_lines: number;
  meter_name: string | null;
  meter_roman: string | null;
  bahr: string;
  size: string;
  feet: string[];
  lines_fit: number;
  lines_scanned: number;
  rhyme: Rhyme | null;
}

export interface GhazalFull extends GhazalSummary {
  notes: string[];
  view: PoemView;
}

export interface DivanIndex {
  source: { title?: string; author?: string; url: string; license?: string; fetched?: string; name?: string; credit?: string };
  /** set for poets other than Ghalib */
  poet?: PoetInfo;
  engine: string | null;
  stale: boolean;
  totals: { ghazals: number; shers: number; lines: number; lines_fit: number; fit_rate: number };
  ghazals: GhazalSummary[];
}

export interface Unit {
  code: string;
  kind: "watad_majmu" | "watad_mafruq" | "sabab_khafif" | "sabab_thaqil" | "harf";
  label: string;
}

export interface Derivation {
  position: number;
  sound: string;
  sound_code: string;
  foot: string;
  code: string;
  zihaf: string | null;
  zihaf_roman: string | null;
  what: string | null;
}

export interface Meter {
  id: string;
  index: number;
  kind: "regular" | "rubai" | "special";
  name: string;
  roman: string;
  pattern: string;
  code: string;
  feet: { code: string; name: string }[];
  caesura_after: number | null;
  mudaaf: boolean;
  bahr: string;
  size: string;
  syllables: number | null;
  longs: number | null;
  shorts: number | null;
  matras: number | null;
  variants: string[];
  summary: string;
  ghalib: number[];
  derivation: Derivation[];
}

export interface Family {
  bahr: string;
  roman: string;
  meaning: string;
  circle: string | null;
  sound_feet: { name: string; code: string; parts: Unit[] }[];
  meters: string[];
  sizes: string[];
  ghalib_ghazals: number;
}

export interface CircleRotation {
  start: number;
  bahr: string;
  roman: string;
  feet: { units: string[]; code: string; name: string }[];
  used: boolean;
  in_engine: boolean;
  ghalib_ghazals: number;
}

export interface Circle {
  name: string;
  roman: string;
  note: string;
  units: { unit: "W" | "F" | "S" | "T"; code: string; label: string }[];
  rotations: CircleRotation[];
}

export interface ZihafFoot {
  foot: string;
  code: string;
  parts: Unit[];
  variants: { code: string; foot: string; zihaf: string; roman: string; what: string; parts: Unit[] }[];
}

export interface GraphNode {
  id: string;
  name: string;
  roman: string;
  bahr: string;
  size: string;
  syllables: number;
  ghalib: number;
}

export interface GraphEdge {
  source: string;
  target: string;
  kind: "zihaf" | "taskeen";
  position?: number;
  from?: string;
  to?: string;
}

export interface Atlas {
  meters: Meter[];
  families: Family[];
  circles: Circle[];
  zihafs: ZihafFoot[];
  graph: { nodes: GraphNode[]; edges: GraphEdge[] };
  sizes: Record<string, string>;
}
