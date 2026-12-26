import { useEffect, useMemo, useRef, useState, type FocusEvent, type ReactNode } from "react";
import { Link } from "react-router-dom";
import { api, useLoad } from "../lib/api";
import { MATLA_BEATS } from "../lib/matla";
import { beats } from "../lib/prosody";
import { POET_LETTERING, POET_LINE_WIDTH } from "../lib/poetLettering";
import { SHER_LETTERING, SHER_VIEWBOX } from "../lib/sherLettering";
import type { Atlas, DivanIndex } from "../lib/types";
import { Nuqta } from "./Nuqta";
import "./rooms.css";

/**
 * The studio's six pages, each shown by what it does to the line the masthead has just read:
 * the first line of Ghalib's divan, in Ramal Musamman Maḥdhūf. The section is
 * pinned while the page scrolls through the readings; on small screens, and for readers who ask for
 * less motion, nothing is pinned and every page carries its own panel.
 */
const BAHR = "رمل";
const METER = "رمل مثمن محذوف";

interface Data {
  divan: DivanIndex | null;
  atlas: Atlas | null;
}

interface Room {
  to: string;
  name: string;
  about: (d: Data) => string;
  /** words of the line this reading is about; all of them if left out */
  words?: number;
  figure: (d: Data) => ReactNode;
  caption: (d: Data) => string;
}

const inBahr = (divan: DivanIndex) => divan.ghazals.filter((g) => g.bahr === BAHR).length;

const ROOMS: Room[] = [
  {
    to: "/scan",
    name: "Scan",
    about: () => "Paste a poem and see its feet, its letters and any word that breaks the meter.",
    figure: () => <Feet />,
    caption: () => "Four feet of Ramal, the last one cut short. Every syllable has its place.",
  },
  {
    to: "/ghalib",
    name: "Ghalib",
    about: () => "The whole divan, scanned, with radeef and qafiya marked in every ghazal.",
    figure: ({ divan }) => (divan ? <Field divan={divan} /> : <div className="rm-wait" />),
    caption: ({ divan }) =>
      divan
        ? `The line opens ghazal 1 of ${divan.ghazals.length}, top right. The ${inBahr(divan) - 1} in gold share its bahr, Ramal.`
        : "The line opens the first ghazal of the divan.",
  },
  {
    to: "/poets",
    name: "Poets",
    about: () => "Mir, Iqbal, Dagh, Zafar and three more classical poets, scanned line by line.",
    figure: () => <SameMeter />,
    caption: () => "Iqbal and Zafar, each opening a ghazal in the very same meter.",
  },
  {
    to: "/bahr",
    name: "Bahr atlas",
    about: ({ atlas }) =>
      `${atlas ? `${atlas.meters.length} meters in ${atlas.families.length} bahrs` : "Every meter"}, each derived foot by foot.`,
    figure: ({ atlas }) => (atlas ? <Forms atlas={atlas} /> : <div className="rm-wait" />),
    caption: ({ atlas }) => {
      const n = atlas?.families.find((f) => f.bahr === BAHR)?.meters.length;
      return n
        ? `The ${n} meters of Ramal, read from the right. This line's own is in gold: Ramal Musamman Maḥdhūf.`
        : "This line's meter is Ramal Musamman Maḥdhūf.";
    },
  },
  {
    to: "/analysis",
    name: "Analysis",
    about: () => "Turn Khalil's five circles, try a zihaf on any foot, and map how meters connect.",
    figure: () => <Circle />,
    caption: () => "Three bahrs are one ring of beats, read clockwise. Start at the top for Ramal, or lower down for Hazaj or Rajaz.",
  },
  {
    to: "/learn",
    name: "Learn",
    about: () => "Ten lessons from letters to real words, endless practice, and a lab for building feet.",
    words: 2,
    figure: () => <Letters />,
    caption: () => "A moving letter and a still one make a long syllable. A moving letter alone is a short.",
  },
];

const LAST = ROOMS.length - 1;
const HEADER = 106;
/** scroll spent resting on the first and last reading, in steps */
const REST = 0.25;
const clamp = (n: number, lo = 0, hi = 1) => Math.min(hi, Math.max(lo, n));
const smooth = (n: number) => n * n * (3 - 2 * n);

/** Where the scroll has got to, 0 to LAST, and the page position that shows a given reading. */
function measure(track: HTMLElement) {
  const box = track.getBoundingClientRect();
  const range = box.height - (window.innerHeight - HEADER);
  const steps = LAST + REST * 2;
  return {
    range,
    at: clamp(((HEADER - box.top) / range) * steps - REST, 0, LAST),
    pageY: (i: number) => window.scrollY + box.top - HEADER + ((i + REST) / steps) * range,
  };
}

export function Rooms() {
  const divan = useLoad(api.divan, "divan").data;
  const atlas = useLoad(api.atlas, "atlas").data;
  const [on, setOn] = useState(0);
  const track = useRef<HTMLDivElement>(null);
  const mark = useRef<HTMLLIElement>(null);
  const slides = useRef<HTMLDivElement>(null);
  // built once per load, so changing the active reading mid-scroll costs almost nothing
  const [abouts, panels, slideList] = useMemo(() => {
    const data = { divan, atlas };
    const body = (r: Room) => (
      <>
        <div className="rm-figure">{r.figure(data)}</div>
        <p>{r.caption(data)}</p>
      </>
    );
    return [
      ROOMS.map((r) => r.about(data)),
      ROOMS.map((r, i) => (
        <div key={r.to} className="rm-panel rm-own">
          {i === 0 && <Line />}
          {body(r)}
        </div>
      )),
      ROOMS.map((r) => (
        <div key={r.to} className="rm-slide">
          {body(r)}
        </div>
      )),
    ];
  }, [divan, atlas]);

  // The scroll sets a target and the picture eases towards it, so a wheel's jumps come out as one
  // glide. Frames only run while there is distance left to cover.
  useEffect(() => {
    let now = -1;
    let frame = 0;
    let last = 0;
    const paint = () => {
      const i = Math.min(Math.floor(now), LAST - 1);
      // each reading holds still for a while; the change happens in the middle of the step
      const turn = smooth(clamp((now - i - 0.22) / 0.56));
      if (mark.current) mark.current.style.transform = `translateY(${(i + turn) * 100}%)`;
      [...(slides.current?.children ?? [])].forEach((el, n) => {
        const shown = n === i ? 1 - clamp(turn / 0.42) : n === i + 1 ? clamp((turn - 0.3) / 0.7) : 0;
        const style = (el as HTMLElement).style;
        style.visibility = shown ? "visible" : "hidden";
        style.setProperty("--in", String(n === i ? 1 : shown));
        style.setProperty("--stay", String(n === i ? shown : 1));
      });
      setOn(turn > 0.5 ? i + 1 : i);
    };
    const tick = (time: number) => {
      frame = 0;
      if (!track.current) return;
      const { range, at } = measure(track.current);
      if (range <= 0) return; // not pinned at this size
      const dt = last ? Math.min(time - last, 50) : 16;
      last = time;
      now = now < 0 ? at : now + (at - now) * (1 - Math.exp(-dt / 120));
      if (Math.abs(at - now) < 0.0008) now = at;
      paint();
      if (now !== at) frame = requestAnimationFrame(tick);
      else last = 0;
    };
    const wake = () => {
      if (!frame) frame = requestAnimationFrame(tick);
    };
    wake();
    window.addEventListener("scroll", wake, { passive: true });
    window.addEventListener("resize", wake);
    return () => {
      cancelAnimationFrame(frame);
      window.removeEventListener("scroll", wake);
      window.removeEventListener("resize", wake);
    };
  }, []);

  // tabbing through the list scrolls to the reading it names
  const follow = (i: number) => (e: FocusEvent<HTMLAnchorElement>) => {
    if (!track.current || !e.currentTarget.matches(":focus-visible")) return;
    const { range, pageY } = measure(track.current);
    if (range > 0) window.scrollTo({ top: pageY(i) });
  };

  return (
    <section className="rooms" aria-labelledby="rooms-title">
      <div className="rm-track" ref={track}>
        <div className="rm-in">
          <h2 id="rooms-title">One line, six ways into it.</h2>
          <div className="rm-body">
            <ul className="rm-list">
              {ROOMS.map((r, i) => (
                <li key={r.to} className={i === on ? "on" : ""}>
                  <Link to={r.to} onFocus={follow(i)}>
                    <span className="rm-name">{r.name}</span>
                    <span className="rm-about">{abouts[i]}</span>
                  </Link>
                  {panels[i]}
                </li>
              ))}
              <li className="rm-mark" aria-hidden="true" ref={mark}>
                <Nuqta />
              </li>
            </ul>
            <div className="rm-panel rm-stage">
              <Line words={ROOMS[on].words} />
              <div className="rm-slides" ref={slides}>
                {slideList}
              </div>
            </div>
          </div>
        </div>
      </div>
    </section>
  );
}

function Line({ words = Infinity }: { words?: number }) {
  return (
    <svg className="rm-line" viewBox={SHER_VIEWBOX} role="img" aria-label="نقش فریادی ہے کس کی شوخئ تحریر کا">
      {SHER_LETTERING[0].words.map((d, i) => (
        <path key={i} d={d} className={i < words ? "lit" : ""} />
      ))}
    </svg>
  );
}

/** Long and short in the masthead's marks, laid out evenly from the right. */
function Marks({ code }: { code: string }) {
  return (
    <span className="rm-marks" aria-hidden="true">
      {beats(code).map((b, i) => (
        <i key={i} className={b === "S" ? "S" : "L"} />
      ))}
    </span>
  );
}

/* ---------------------------------------------------------------- scan: the feet under the line */

const FEET = [
  { name: "فاعلاتن", cut: "نقش فریا" },
  { name: "فاعلاتن", cut: "دی ہے کس کی" },
  { name: "فاعلاتن", cut: "شوخئ تح" },
  { name: "فاعلن", cut: "ریر کا" },
];

function Feet() {
  const x = SHER_LETTERING[0].beats;
  // a foot runs from halfway after the beat before it to halfway before the next
  const ends = MATLA_BEATS.flatMap((b, i) => (b.ends ? [i] : [])).map((i) => (i + 1 < x.length ? (x[i] + x[i + 1]) / 2 : 0));
  return (
    <div className="rm-feet">
      <div className="rm-beats" aria-hidden="true">
        {MATLA_BEATS.map((b, i) => (
          <i key={i} className={b.long ? "L" : "S"} style={{ left: `${x[i]}%` }} />
        ))}
      </div>
      {FEET.map((f, i) => (
        <div key={i} className="rm-foot" style={{ left: `${ends[i]}%`, right: `${i ? 100 - ends[i - 1] : 0}%` }} lang="ur" dir="rtl">
          <b>{f.name}</b>
          <span>{f.cut}</span>
        </div>
      ))}
    </div>
  );
}

/* ---------------------------------------------------------------- ghalib: a nuqta for every ghazal */

const DOT = "M0-5C1.7-3.2 3.3-1.5 5.2 0C3.2 1.6 1.6 3.2 0 5C-1.5 3-3.2 1.4-5.2 0C-3.2-1.6-1.6-3.2 0-5Z";

function Field({ divan }: { divan: DivanIndex }) {
  const cols = 21;
  const rows = Math.ceil(divan.ghazals.length / cols);
  return (
    <svg className="rm-field" viewBox={`0 0 ${cols * 26} ${rows * 22}`} aria-hidden="true">
      {divan.ghazals.map((g, i) => (
        <path
          key={g.number}
          d={DOT}
          className={i === 0 ? "first" : g.bahr === BAHR ? "same" : ""}
          transform={`translate(${(cols - (i % cols) - 0.5) * 26} ${(Math.floor(i / cols) + 0.5) * 22})${i === 0 ? " scale(1.7)" : ""}`}
        />
      ))}
    </svg>
  );
}

/* ---------------------------------------------------------------- poets: the same meter elsewhere */

const SHERS = [
  { poet: "Muhammad Iqbal", art: POET_LETTERING.iqbal, lines: ["زندگی انساں کی اک دَم کے سوا کچھ بھی نہیں", "دَم ہوا کی موج ہے، رم کے سوا کچھ بھی نہیں"] },
  { poet: "Bahadur Shah Zafar", art: POET_LETTERING.zafar, lines: ["عشق تو مشکل ہے اے دل کون کہتا سہل ہے", "لیک نادانی سے اپنی تو نے سمجھا سہل ہے"] },
];

function SameMeter() {
  return (
    <div className="rm-shers">
      {SHERS.map((s) => (
        <figure key={s.poet}>
          <blockquote>
            <span className="sr-only" lang="ur" dir="rtl">
              {s.lines.join(" / ")}
            </span>
            <svg viewBox={`${-POET_LINE_WIDTH} -1900 ${POET_LINE_WIDTH} 4550`} preserveAspectRatio="xMaxYMid meet" aria-hidden="true">
              <path d={s.art[0]} />
              <path d={s.art[1]} transform="translate(0 2080)" />
            </svg>
          </blockquote>
          <figcaption>{s.poet}</figcaption>
        </figure>
      ))}
    </div>
  );
}

/* ---------------------------------------------------------------- atlas: every form of the bahr */

function Forms({ atlas }: { atlas: Atlas }) {
  const forms = atlas.meters.filter((m) => m.bahr === BAHR);
  return (
    <div className="rm-forms" aria-hidden="true">
      {forms.map((m) => (
        <div key={m.id} className={m.name === METER ? "same" : ""}>
          <Marks code={m.code} />
        </div>
      ))}
    </div>
  );
}

/* ---------------------------------------------------------------- analysis: Khalil's ring */

const RING = [1, 2, 2, 2]; // short, long, long, long: Hazaj, when read from the short
const STARTS = [
  { at: 5, urdu: "رمل", roman: "Ramal" },
  { at: 0, urdu: "ہزج", roman: "Hazaj" },
  { at: 3, urdu: "رجز", roman: "Rajaz" },
];

function Circle() {
  const turn = 360 / 7;
  const at = (deg: number, r: number) => {
    const a = ((deg - 90) * Math.PI) / 180;
    return [r * Math.cos(a), r * Math.sin(a)];
  };
  let sum = 0;
  return (
    <svg className="rm-ring" viewBox="-240 -120 480 234" role="img" aria-label="One ring of beats, with starting points for Ramal, Hazaj and Rajaz">
      <g className="turn">
        {RING.map((len, i) => {
          const [x0, y0] = at((sum - 5) * turn + 7, 104);
          sum += len;
          const [x1, y1] = at((sum - 5) * turn - 7, 104);
          return <path key={i} d={`M${x0} ${y0}A104 104 0 0 1 ${x1} ${y1}`} className={len === 1 ? "S" : "L"} />;
        })}
      </g>
      {STARTS.map((s, i) => {
        const deg = (s.at - 5) * turn;
        const [x, y] = at(deg, 104);
        const side = Math.sign(Math.round(x));
        return (
          <g key={s.roman} className={i ? "" : "same"}>
            <path d={DOT} transform={`translate(${x} ${y}) scale(${i ? 1 : 1.5})`} />
            <text x={side ? x + side * 26 : 0} y={side ? y : y + 46} className="ur" textAnchor={side > 0 ? "start" : side < 0 ? "end" : "middle"}>
              {s.urdu}
            </text>
            <text x={side ? x + side * 26 : 0} y={side ? y + 30 : y + 78} textAnchor={side > 0 ? "start" : side < 0 ? "end" : "middle"}>
              {s.roman}
            </text>
          </g>
        );
      })}
    </svg>
  );
}

/* ---------------------------------------------------------------- learn: moving and still letters */

const SYLLABLES = ["نق", "ش", "فر", "یا", "دی"];

function Letters() {
  return (
    <div className="rm-letters" lang="ur" dir="rtl">
      {SYLLABLES.map((s, i) => (
        <div key={i} style={{ flex: s.length }}>
          <span className="pair">
            {[...s].map((c, j) => (
              <span key={j}>
                <b>{c}</b>
                <small lang="en">{j ? "still" : "moving"}</small>
              </span>
            ))}
          </span>
          <Marks code={s.length === 2 ? "=" : "-"} />
        </div>
      ))}
    </div>
  );
}
