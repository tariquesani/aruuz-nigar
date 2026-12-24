import type { LineFoot, LineView, Piece, Syllable, WordNote } from "../lib/types";
import { Urdu } from "./ui";

function Pieces({ pieces }: { pieces: Piece[] }) {
  return (
    <>
      {pieces.map((p, i) => (
        <span key={i}>
          {p.before && <span className="p-silent">{p.before}</span>}
          <span className={`p-${p.style}`}>{p.t}</span>
          {p.after && <span className="p-silent">{p.after}</span>}
        </span>
      ))}
    </>
  );
}

function harakatOf(s: Syllable): string {
  return s.harakat.map((h) => (h.mark === "/" ? "◌" : "ہ")).join("");
}

function FootBox({ foot, showHarakat }: { foot: LineFoot; showHarakat: boolean }) {
  const n = foot.syllables.length;
  const cols = `repeat(${Math.max(n, 1)}, minmax(30px, auto))`;
  return (
    <div className={`t-foot ${foot.caesura_after ? "caesura" : ""}`}>
      <div className="t-foot-name" title={`${foot.name}: ${foot.code}`}>
        {foot.name}
        <span className="mono">{[...foot.code].reverse().join("")}</span>
      </div>
      <div className="t-grid" style={{ gridTemplateColumns: cols }}>
        {foot.syllables.map((s, i) => (
          <div
            key={`s${i}`}
            className={`t-syl ${s.weight === "=" ? "L" : "S"} ${s.extra ? "extra" : ""}`}
            style={{ gridRow: 1, gridColumn: i + 1 }}
            title={s.weight === "=" ? "long syllable" : "short syllable"}
          >
            <Pieces pieces={s.pieces} />
          </div>
        ))}
        {foot.syllables.map((s, i) => (
          <div key={`w${i}`} className={`t-weight ${s.weight === "=" ? "L" : "S"}`} style={{ gridRow: 2, gridColumn: i + 1 }}>
            {s.weight === "=" ? "—" : "◡"}
          </div>
        ))}
        {foot.parts.map((p, i) => {
          const start = p.syllables?.[0] ?? 0;
          const span = p.syllables ? p.syllables.length : p.length;
          return (
            <div
              key={`p${i}`}
              className={`t-part unit ${p.type}`}
              style={{ gridRow: 3, gridColumn: `${start + 1} / span ${Math.max(span, 1)}` }}
              title={`${p.roman}: ${p.code}`}
            >
              <span className="urdu" style={{ lineHeight: 1.5 }}>
                {p.urdu}
              </span>
            </div>
          );
        })}
        {showHarakat &&
          foot.syllables.map((s, i) => (
            <div key={`h${i}`} className="t-harakat" style={{ gridRow: 4, gridColumn: i + 1 }} title="moving (◌) and still (ہ) letters">
              {harakatOf(s)}
            </div>
          ))}
      </div>
    </div>
  );
}

/** The classical taqti of one line: letters under each foot, with cords and pegs. */
export function TaqtiGrid({ line, showHarakat = false }: { line: LineView; showHarakat?: boolean }) {
  if (!line.feet?.length) {
    return <p className="muted small">No syllable breakdown for this line.</p>;
  }
  return (
    <div className="taqti" dir="rtl">
      {line.feet.map((f) => (
        <FootBox key={f.index} foot={f} showHarakat={showHarakat} />
      ))}
    </div>
  );
}

/** Each word with the weights it was given, built from the line's syllables. */
export function WordCodes({ line }: { line: LineView }) {
  const words = line.words ?? [];
  const per: string[] = words.map(() => "");
  for (const f of line.feet ?? []) for (const s of f.syllables) per[s.word_index] = (per[s.word_index] ?? "") + s.weight;
  const notes = line.word_notes ?? [];
  // every rule used in the line, once, with the words it touched
  const rules = new Map<string, { note: WordNote; words: string[] }>();
  notes.forEach((ns, i) =>
    ns.forEach((n) => {
      if (n.key === "dictionary") return;
      const r = rules.get(n.key) ?? { note: n, words: [] };
      r.words.push(words[i]);
      rules.set(n.key, r);
    }),
  );
  return (
    <>
      <div className="word-codes">
        {words.map((w, i) => (
          <span key={i}>
            <Urdu>{w}</Urdu>
            <code className="ltr">{per[i] ? [...per[i]].reverse().join("") : "·"}</code>
            {(notes[i] ?? [])
              .filter((n) => n.key !== "dictionary")
              .map((n) => (
                <span key={n.key} className={`rule-tag rule-${n.key}`} title={`${n.title}: ${n.text}`}>
                  {n.title}
                </span>
              ))}
          </span>
        ))}
      </div>
      {(rules.size > 0 || (line.line_notes?.length ?? 0) > 0) && (
        <div className="rules-used">
          <div className="eyebrow">Rules applied in this line</div>
          <dl>
            {(line.line_notes ?? []).map((n, i) => (
              <div key={`l${i}`}>
                <dt>
                  <span className={`rule-tag rule-${n.key}`}>meter</span> {n.title}
                </dt>
                <dd className="small">{n.text}</dd>
              </div>
            ))}
            {[...rules.values()].map(({ note, words: ws }) => (
              <div key={note.key}>
                <dt>
                  {note.title} <Urdu className="muted small">{ws.join("، ")}</Urdu>
                </dt>
                <dd className="small">{note.text}</dd>
              </div>
            ))}
          </dl>
        </div>
      )}
    </>
  );
}
