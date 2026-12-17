import { useState, type ReactNode } from "react";
import { Link } from "react-router-dom";
import { FIT_CLASS, FIT_LABEL } from "../lib/prosody";
import type { LineView } from "../lib/types";
import { TaqtiGrid, WordCodes } from "./Taqti";
import { Chip, Rhythm, Urdu } from "./ui";

/** Wrap the qafiya word and the radeef of a misra in <mark>s. */
export function highlightRhyme(text: string, qafiya?: string, radeef?: string): ReactNode {
  let body = text;
  let tail: ReactNode = null;
  if (radeef && body.trimEnd().endsWith(radeef)) {
    const cut = body.trimEnd().length - radeef.length;
    tail = <mark className="radeef" title="radeef: the refrain repeated at the end of each rhyming line">{body.trimEnd().slice(cut)}</mark>;
    body = body.trimEnd().slice(0, cut);
  }
  if (qafiya) {
    const at = body.lastIndexOf(qafiya);
    if (at >= 0) {
      return (
        <>
          {body.slice(0, at)}
          <mark className="qafiya" title="qafiya: the rhyme word before the radeef">{qafiya}</mark>
          {body.slice(at + qafiya.length)}
          {tail}
        </>
      );
    }
  }
  return (
    <>
      {body}
      {tail}
    </>
  );
}

type Level = 0 | 1 | 2;

/**
 * One misra with three layers of detail: the line and its rhythm, then the
 * classical taqti grid, then letters, word weights and engine notes.
 */
export function LineCard({
  line,
  index,
  dominantName,
  label,
  qafiya,
  radeef,
  defaultLevel = 0,
}: {
  line: LineView;
  index?: number;
  dominantName?: string;
  label?: ReactNode;
  qafiya?: string;
  radeef?: string;
  defaultLevel?: Level;
}) {
  const [level, setLevel] = useState<Level>(defaultLevel);
  const fitTone = FIT_CLASS[line.fit] ?? "";
  const misfit = dominantName ? !line.fits_dominant : !line.scanned;
  const toggle = () => setLevel((l) => (l === 0 ? 1 : 0));

  return (
    <div className={`line-card ${misfit ? "misfit" : ""}`}>
      <div
        className="line-head"
        onClick={toggle}
        role="button"
        tabIndex={0}
        aria-expanded={level > 0}
        onKeyDown={(e) => (e.key === "Enter" || e.key === " ") && (e.preventDefault(), toggle())}
      >
        <span className="row" style={{ gap: "0.5rem", flexWrap: "nowrap" }}>
          <span className={`fitbar fit-${line.fit}`} style={{ height: 30 }} />
          {index !== undefined && <span className="idx">{label ?? index + 1}</span>}
        </span>
        <Urdu>{highlightRhyme(line.text, qafiya, radeef)}</Urdu>
        <span className="row" style={{ justifyContent: "flex-end", gap: "0.5rem" }}>
          {line.resolved_code ? (
            <Rhythm code={line.resolved_code} small title={line.meter_name} />
          ) : (
            <span className="muted tiny">no scan</span>
          )}
          <Chip tone={fitTone}>{dominantName ? FIT_LABEL[line.fit] : line.scanned ? "scanned" : "no meter"}</Chip>
        </span>
      </div>

      {level > 0 && (
        <div className="line-body fade-in">
          <div className="spread" style={{ marginBottom: "0.3rem" }}>
            <div>
              {line.meter_name ? (
                <>
                  <Urdu className="" >{line.meter_name}</Urdu>{" "}
                  <span className="muted small">{line.meter_roman}</span>
                </>
              ) : (
                <span className="muted">The engine found no meter for this line.</span>
              )}
              {line.approximate && <Chip tone="warn" title="Some words were scanned by rule, not from the dictionary">approximate</Chip>}
            </div>
            <div className="seg" role="group" aria-label="detail level">
              <button className={level === 1 ? "on" : ""} onClick={() => setLevel(1)}>
                Taqti
              </button>
              <button className={level === 2 ? "on" : ""} onClick={() => setLevel(2)}>
                + letters &amp; words
              </button>
            </div>
          </div>

          <TaqtiGrid line={line} showHarakat={level === 2} />

          {line.blame && !line.blame.fits && (
            <div className="blame note">
              {line.blame.suspects.length ? (
                <>
                  <b>Where it breaks:</b> the bahr would fit if{" "}
                  {line.blame.suspects.map((s) => (
                    <span key={s.index} className="suspect">
                      <Urdu>{s.word}</Urdu>
                      <span className="small">
                        scanned <code className="ltr">{s.codes.join(" | ")}</code> but needs <code className="ltr">{s.needed}</code>
                      </span>
                    </span>
                  ))}
                  <span className="small muted"> (codes left to right: first syllable first)</span>
                </>
              ) : (
                <>No single word explains the miss: more than one place differs from the bahr.</>
              )}
            </div>
          )}

          {level === 2 && (
            <div className="stack fade-in" style={{ marginTop: "0.6rem" }}>
              <WordCodes line={line} />
              <dl className="kv">
                <dt>Line code</dt>
                <dd>
                  <code>{line.resolved_code ?? "—"}</code> <span className="muted small">(first syllable first)</span>
                </dd>
                {line.full_code && line.full_code !== line.resolved_code && (
                  <>
                    <dt>Before resolving</dt>
                    <dd>
                      <code>{line.full_code}</code> <span className="muted small">x = either</span>
                    </dd>
                  </>
                )}
                {line.alternatives.length > 0 && (
                  <>
                    <dt>Also fits</dt>
                    <dd>
                      {line.alternatives.map((a) => (
                        <Link key={a} to={`/bahr?q=${encodeURIComponent(a)}`} className="chip outline" style={{ margin: 2 }}>
                          <Urdu>{a}</Urdu>
                        </Link>
                      ))}
                    </dd>
                  </>
                )}
              </dl>
              <div className="legend small">
                <span><span className="p-silent urdu">و</span> silent letter</span>
                <span><span className="p-dropped urdu">ی</span> shortened vowel</span>
                <span><span className="p-wasl urdu">ر</span> joined across words (wasl / ʿatf)</span>
                <span>◌ moving letter, ہ still letter</span>
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  );
}
