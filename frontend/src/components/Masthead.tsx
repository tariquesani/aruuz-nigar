import { useEffect, useState, type CSSProperties, type PointerEvent } from "react";
import { Link } from "react-router-dom";
import { MATLA, SHER_BEATS } from "../lib/matla";
import { SHER_LETTERING, SHER_VIEWBOX } from "../lib/sherLettering";
import { Nuqta } from "./Nuqta";
import "./masthead.css";

/** One matra. A long syllable is held for two, a short for one. */
const MATRA_MS = 150;
const COUNT = SHER_BEATS.length;
const reducedMotion = () => window.matchMedia("(prefers-reduced-motion: reduce)").matches;

interface MisraProps {
  index: number;
  at: number;
  onRead: (beat: number) => void;
}

function Misra({ index, at, onRead }: MisraProps) {
  const { words, beats } = SHER_LETTERING[index];
  const start = SHER_BEATS.findIndex((b) => b.line === index);

  // running a pointer along the line reads it by hand
  const scrub = (e: PointerEvent<HTMLDivElement>) => {
    const box = e.currentTarget.getBoundingClientRect();
    const x = ((e.clientX - box.left) / box.width) * 100;
    let near = 0;
    beats.forEach((c, i) => {
      if (Math.abs(c - x) < Math.abs(beats[near] - x)) near = i;
    });
    onRead(start + near);
  };

  const now = SHER_BEATS[at];
  const isRead = (word: number) => at >= COUNT || (now && (now.line > index || (now.line === index && word <= now.word)));
  const local = Math.min(Math.max(at - start, 0), beats.length - 1);

  return (
    <div className="mh-misra" onPointerMove={scrub} onPointerDown={scrub}>
      <p className="sr-only" lang="ur" dir="rtl">
        {MATLA[index].map((w) => w.text).join(" ")}
      </p>
      <svg className="mh-line" viewBox={SHER_VIEWBOX} aria-hidden="true" focusable="false">
        {words.map((d, i) => (
          <path key={i} d={d} className={isRead(i) ? "read" : ""} />
        ))}
      </svg>
      <div className="mh-marks" aria-hidden="true">
        {beats.map((x, i) => (
          <i key={i} className={`${SHER_BEATS[start + i].long ? "L" : "S"} ${start + i <= at ? "read" : ""}`} style={{ left: `${x}%` }} />
        ))}
        <span className={`mh-nuqta ${now?.line === index ? "on" : ""}`} style={{ transform: `translateX(${beats[local]}cqw)` }}>
          <Nuqta />
        </span>
      </div>
    </div>
  );
}

export function Masthead() {
  // the syllable being read; COUNT means the whole sher has been read
  const [at, setAt] = useState(() => (reducedMotion() ? COUNT : -1));
  const [playing, setPlaying] = useState(() => !reducedMotion());

  useEffect(() => {
    if (!playing) return;
    if (at >= COUNT) {
      setPlaying(false);
      return;
    }
    // a breath before the sher and another between its lines
    const turn = at >= 0 && SHER_BEATS[at + 1] && SHER_BEATS[at + 1].line !== SHER_BEATS[at].line ? 350 : 0;
    const wait = at < 0 ? 700 : MATRA_MS * (SHER_BEATS[at].long ? 2 : 1) + turn;
    const id = window.setTimeout(() => setAt(at + 1), wait);
    return () => window.clearTimeout(id);
  }, [playing, at]);

  // the first reading plays through; after that the pointer can read
  const read = (beat: number) => {
    if (!playing) setAt(beat);
  };
  const release = () => {
    if (!playing) setAt(COUNT);
  };

  // dawn comes up as the sher plays, and stays up while the pointer reads
  const dawn = playing ? Math.min(Math.max(at, 0) / COUNT, 1) : 1;

  return (
    <section className="masthead" aria-labelledby="masthead-title" style={{ "--dawn": dawn } as CSSProperties}>
      <div className="mh-sky" aria-hidden="true" />
      <div className="mh-in">
        <div className="mh-copy">
          <h1 id="masthead-title">See the meter inside the line.</h1>
          <p>
            Scan a line and the studio lays its syllables under the classical feet, shows the cords and pegs each foot
            is made of, and names the word that breaks a line that does not fit.
          </p>
        </div>
        <div className="mh-verse">
          <div className="mh-sher" onPointerLeave={release} onPointerCancel={release}>
            {MATLA.map((_, i) => (
              <Misra key={i} index={i} at={at} onRead={read} />
            ))}
          </div>
          <div className="mh-source">
            <Link to="/ghalib/1">Ghalib, the opening of his divan</Link>
            <button
              type="button"
              disabled={playing}
              onClick={() => {
                setAt(-1);
                setPlaying(true);
              }}
            >
              Read it again
            </button>
          </div>
        </div>
        <div className="mh-actions">
          <Link to="/scan" className="mh-primary">
            Scan a poem
          </Link>
          <Link to="/ghalib">Open Ghalib's divan</Link>
        </div>
      </div>
    </section>
  );
}
