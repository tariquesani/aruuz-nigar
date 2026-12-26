import { useEffect, useMemo, useRef, useState, type CSSProperties } from "react";
import { Link } from "react-router-dom";
import { api, useLoad } from "../lib/api";
import type { Atlas, Circle, DivanIndex, GhazalSummary } from "../lib/types";
import "./circles.css";

const RADIUS = 90;
const NUQTA = "M0-5C1.7-3.2 3.3-1.5 5.2 0C3.2 1.6 1.6 3.2 0 5C-1.5 3-3.2 1.4-5.2 0C-3.2-1.6-1.6-3.2 0-5Z";

/** Khalil's circles, and under them the shape of Ghalib's ghazals in two small charts. */
export function Circles() {
  const atlas = useLoad(api.atlas, "atlas");
  const divan = useLoad(api.divan, "divan");
  return (
    <section className="circles" aria-labelledby="circles-title">
      <div className="ci-in">
        {atlas.data && <Wheel atlas={atlas.data} />}
        {atlas.error && (
          <p role="alert">
            The circles did not load. {atlas.error} <button onClick={atlas.retry}>Try again</button>
          </p>
        )}
        {atlas.data && divan.data && <Shape divan={divan.data} atlas={atlas.data} />}
      </div>
    </section>
  );
}

/* ---------------------------------------------------------------- the ring */

/** the beats around the ring, clockwise from the top, and the angle each reading starts at */
function lay(circle: Circle) {
  const beats = circle.units.flatMap((u, unit) => [...u.code].map((c) => ({ unit, long: c === "=" })));
  const total = beats.reduce((a, b) => a + (b.long ? 2 : 1), 0);
  let sum = 0;
  const arcs = beats.map((b) => {
    const from = (sum / total) * 360;
    sum += b.long ? 2 : 1;
    return { ...b, from, to: (sum / total) * 360 };
  });
  return { arcs, starts: circle.units.map((_, i) => arcs.find((a) => a.unit === i)!.from) };
}

const at = (deg: number, r: number) => [Math.sin((deg * Math.PI) / 180) * r, -Math.cos((deg * Math.PI) / 180) * r];
const arc = (from: number, to: number) => {
  const [x0, y0] = at(from, RADIUS);
  const [x1, y1] = at(to, RADIUS);
  return `M${x0.toFixed(2)} ${y0.toFixed(2)}A${RADIUS} ${RADIUS} 0 ${to - from > 180 ? 1 : 0} 1 ${x1.toFixed(2)} ${y1.toFixed(2)}`;
};
/** a ring opens at the bahr Ghalib used most */
const favourite = (c: Circle) => c.rotations.reduce((a, r) => (r.used && (!a.used || r.ghalib_ghazals > a.ghalib_ghazals) ? r : a)).start;

function Wheel({ atlas }: { atlas: Atlas }) {
  const [ci, setCi] = useState(Math.max(0, atlas.circles.findIndex((c) => c.name === "مجتلبہ")));
  const circle = atlas.circles[ci];
  const [start, setStart] = useState(() => favourite(circle));
  const { arcs, starts } = useMemo(() => lay(circle), [circle]);
  const reading = circle.rotations[start];
  const family = atlas.families.find((f) => f.bahr === reading.bahr);

  // the nuqta takes the shorter way round
  const turn = useRef(starts[start]);
  turn.current += ((((starts[start] - turn.current) % 360) + 540) % 360) - 180;

  const choose = (i: number) => {
    if (i === ci) return;
    setCi(i);
    setStart(favourite(atlas.circles[i]));
  };
  // a short pause before a pointed-at circle opens, so crossing the tabs on the way to the rows changes nothing
  const wait = useRef(0);
  useEffect(() => () => clearTimeout(wait.current), []);
  // on phones the tabs slide sideways: keep the open one in view
  const tabs = useRef<HTMLDivElement>(null);
  useEffect(() => {
    const t = tabs.current!;
    const b = t.children[ci] as HTMLElement;
    t.scrollTo({ left: b.offsetLeft - (t.clientWidth - b.offsetWidth) / 2 });
  }, [ci]);

  const first = arcs.findIndex((a) => a.unit === start);
  const used = circle.rotations.filter((r) => r.used);
  const unused = circle.rotations.length - used.length;
  const meters = family?.meters.length ?? 0;
  const q = encodeURIComponent(reading.bahr);

  return (
    <div className="ci-top">
      <div className="ci-head">
        <h2 id="circles-title">Start somewhere else on the circle and the bahr changes.</h2>
        <p>
          Khalil arranged the bahrs in five rings of long and short beats. Bahrs on the same ring share the same beats and differ only in where they begin.{" "}
          <Link to="/learn#circles">Learn the circles</Link>
        </p>
      </div>

      <div className="ci-tabs" ref={tabs} role="group" aria-label="Circles">
        {atlas.circles.map((c, i) => {
          const [roman, gloss] = c.roman.replace(")", "").split(" (");
          return (
            <button
              key={c.name}
              aria-pressed={i === ci}
              onClick={() => choose(i)}
              onPointerEnter={(e) => {
                if (e.pointerType === "mouse") wait.current = window.setTimeout(() => choose(i), 130);
              }}
              onPointerLeave={() => clearTimeout(wait.current)}
            >
              <span>
                {roman}
                <small>{gloss}</small>
              </span>
              <b lang="ur" dir="rtl">
                {c.name}
              </b>
            </button>
          );
        })}
      </div>

      <div className="ci-body">
        <div className="ci-wheel">
          <svg viewBox="-100 -100 200 200" aria-hidden="true">
            <g key={ci} className="ci-ring">
              {arcs.map((a, i) => (
                <path key={i} d={arc(a.from + 2, a.to - 2)} />
              ))}
            </g>
            <g key={`${ci}-${start}`} className="ci-read">
              {arcs.map((a, i) => (
                <path key={i} d={arc(a.from + 2, a.to - 2)} style={{ "--i": (i - first + arcs.length) % arcs.length } as CSSProperties} />
              ))}
            </g>
            <g className="ci-nuqta" style={{ transform: `rotate(${turn.current}deg)` }}>
              <path d={NUQTA} transform={`translate(0 ${-RADIUS}) scale(1.15)`} />
            </g>
          </svg>
          <div className="ci-hub" key={`hub-${ci}-${start}`}>
            <b lang="ur" dir="rtl">
              {reading.bahr}
            </b>
            <span>{reading.roman}</span>
          </div>
        </div>

        <div className="ci-side">
          <ul className="ci-rows">
            {used.map((r) => (
              <li key={`${ci}-${r.start}`}>
                <button aria-pressed={r.start === start} onClick={() => setStart(r.start)} onPointerEnter={(e) => e.pointerType === "mouse" && setStart(r.start)}>
                  <span className="ci-name">
                    {r.roman}
                    <small>{r.ghalib_ghazals ? `${r.ghalib_ghazals} by Ghalib` : "None by Ghalib"}</small>
                  </span>
                  <span className="ci-feet" dir="rtl">
                    {r.feet.map((f, i) => (
                      <span key={i}>
                        <b lang="ur">{f.name}</b>
                        <span className="ci-marks" aria-hidden="true">
                          {[...f.code].map((c, j) => (
                            <i key={j} className={c === "=" ? "long" : ""} />
                          ))}
                        </span>
                      </span>
                    ))}
                  </span>
                  <b className="ci-urdu" lang="ur" dir="rtl">
                    {r.bahr}
                  </b>
                </button>
              </li>
            ))}
          </ul>
          <p className="ci-links">
            {meters > 0 && (
              <Link to={`/bahr?q=${q}`}>
                {reading.roman} in the atlas ({meters === 1 ? "1 meter" : `${meters} meters`})
              </Link>
            )}
            {reading.ghalib_ghazals > 0 && <Link to={`/ghalib?bahr=${q}`}>Ghalib's ghazals in {reading.roman}</Link>}
            {unused > 0 && (
              <span>
                {unused} other {unused === 1 ? "start has" : "starts have"} no bahr.
              </span>
            )}
          </p>
        </div>
      </div>
    </div>
  );
}

/* ---------------------------------------------------------------- the shape of the ghazals */

interface Bar {
  label: string;
  /** finishes "88 ghazals …" */
  says: string;
  ghazals: GhazalSummary[];
}

/** shown first when a group holds one of them */
const KNOWN = [95, 239, 193, 210, 264, 1];
const LENGTHS: [string, number, number][] = [
  ["1–5", 1, 5],
  ["6–7", 6, 7],
  ["8–9", 8, 9],
  ["10–12", 10, 12],
  ["13+", 13, Infinity],
];

function Shape({ divan, atlas }: { divan: DivanIndex; atlas: Atlas }) {
  const charts = useMemo(() => {
    const syllables = new Map(atlas.meters.map((m) => [m.name, m.syllables]));
    const by = new Map<number, GhazalSummary[]>();
    for (const g of divan.ghazals) {
      const s = g.meter_name ? syllables.get(g.meter_name) : null;
      if (s) by.set(s, [...(by.get(s) ?? []), g]);
    }
    const lines: Bar[] = [...by.entries()].sort((a, b) => a[0] - b[0]).map(([s, ghazals]) => ({ label: String(s), says: `with ${s} syllables to a line`, ghazals }));
    const shers: Bar[] = LENGTHS.map(([label, lo, hi]) => ({
      label,
      says: `with ${label === "13+" ? "13 shers or more" : `${label} shers`}`,
      ghazals: divan.ghazals.filter((g) => g.num_shers >= lo && g.num_shers <= hi),
    }));
    return [
      { title: "Syllables in a line", bars: lines },
      { title: "Shers in a ghazal", bars: shers },
    ];
  }, [divan, atlas]);

  const [on, setOn] = useState<[number, number]>(() => {
    const n = charts[0].bars.map((b) => b.ghazals.length);
    return [0, n.indexOf(Math.max(...n))];
  });
  const bar = charts[on[0]].bars[on[1]];
  const ghazal = bar.ghazals.find((g) => KNOWN.includes(g.number)) ?? bar.ghazals[0];
  const eight = divan.ghazals.filter((g) => g.size === "مثمن").length;

  return (
    <div className="ci-shape">
      <div className="ci-shape-in">
        <div className="ci-shape-head">
          <h2>The shape of a Ghalib ghazal</h2>
          <p>
            {eight} of {divan.ghazals.length} run eight feet to a sher. <Link to="/analysis?tab=ghalib">More analysis</Link>
          </p>
        </div>
        <div className="ci-charts">
          {charts.map((c, ci) => {
            const max = Math.max(...c.bars.map((b) => b.ghazals.length));
            return (
              <div key={c.title} role="group" aria-label={c.title}>
                <h3>{c.title}</h3>
                <div className="ci-bars">
                  {c.bars.map((b, i) => (
                    <button
                      key={b.label}
                      disabled={!b.ghazals.length}
                      aria-pressed={on[0] === ci && on[1] === i}
                      aria-label={`${b.ghazals.length} ghazals ${b.says}`}
                      onClick={() => setOn([ci, i])}
                      onFocus={() => setOn([ci, i])}
                      onPointerEnter={(e) => e.pointerType === "mouse" && setOn([ci, i])}
                    >
                      <span className="n">{b.ghazals.length}</span>
                      <span className="col" style={{ height: `${(b.ghazals.length / max) * 100}%` }} />
                      <span className="k">{b.label}</span>
                    </button>
                  ))}
                </div>
              </div>
            );
          })}
        </div>
        {ghazal && (
          <div className="ci-example">
            <p>
              {bar.ghazals.length} {bar.ghazals.length === 1 ? "ghazal" : "ghazals"} {bar.says}.
              <Link to={`/ghalib/${ghazal.number}`}>Read ghazal {ghazal.number}</Link>
            </p>
            <Link to={`/ghalib/${ghazal.number}`} className="ci-sher" key={ghazal.number} lang="ur" dir="rtl">
              <span>{ghazal.matla[0]}</span>
              <span>{ghazal.matla[1]}</span>
            </Link>
          </div>
        )}
      </div>
    </div>
  );
}
