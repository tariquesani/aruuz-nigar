import { useMemo, useState } from "react";
import { Link } from "react-router-dom";
import { api, useLoad } from "../lib/api";
import { bahrColor, pct, SIZE_EN } from "../lib/prosody";
import type { Atlas, DivanIndex } from "../lib/types";
import { Ring } from "../components/Ring";
import { Chip, Rhythm, UnitLegend, Urdu } from "../components/ui";

const SIZES = ["مربع", "مسدس", "مثمن"];
const SIZE_SHADE: Record<string, number> = { "مربع": 45, "مسدس": 72, "مثمن": 100 };

export default function Home() {
  const divan = useLoad(api.divan, "divan");
  const atlas = useLoad(api.atlas, "atlas");
  const t = divan.data?.totals;
  const bahrCount = useMemo(() => new Set((divan.data?.ghazals ?? []).map((g) => g.bahr || "—")).size, [divan.data]);

  return (
    <div className="fade-in stack" style={{ gap: "1.4rem" }}>
      <section className="hero">
        <div className="eyebrow" style={{ color: "#d9b98a" }}>
          ʿarūḍ · the measure of Urdu verse
        </div>
        <h1>See the meter inside the line.</h1>
        <Urdu as="p" className="verse">
          دلِ ناداں تجھے ہوا کیا ہے
        </Urdu>
        <div className="row" style={{ margin: "0.2rem 0 1rem" }}>
          <Rhythm code="=-==/-=-=/==" />
          <span className="small" style={{ color: "#e6d6bf" }}>
            فاعلاتن مفاعلن فعلن · Khafīf, six feet
          </span>
        </div>
        <p>
          Scan a line and the studio lays its syllables under the classical feet, shows the cords and pegs each
          foot is made of, and names the word that breaks a line that does not fit. Browse all of Ghalib's divan
          by bahr, and see how every meter is derived from Khalil's circles.
        </p>
        <div className="row">
          <Link to="/scan" className="btn primary" style={{ background: "#f7efe2", color: "#2b2118" }}>
            Scan a poem
          </Link>
          <Link to="/ghalib" className="btn" style={{ background: "transparent", color: "#f7efe2", borderColor: "#8c6a4a" }}>
            Open Ghalib's divan
          </Link>
          <Link to="/analysis" className="btn" style={{ background: "transparent", color: "#f7efe2", borderColor: "#8c6a4a" }}>
            Explore the circles
          </Link>
        </div>
        {t && (
          <div className="stats">
            <div className="stat">
              <b>{t.ghazals}</b>
              <span>ghazals</span>
            </div>
            <div className="stat">
              <b>{t.shers.toLocaleString()}</b>
              <span>shers</span>
            </div>
            <div className="stat">
              <b>{pct(t.lines_fit, t.lines)}%</b>
              <span>lines in their bahr</span>
            </div>
            <div className="stat">
              <b>{bahrCount}</b>
              <span>bahrs used</span>
            </div>
            {atlas.data && (
              <div className="stat">
                <b>{atlas.data.meters.length}</b>
                <span>meters in the engine</span>
              </div>
            )}
          </div>
        )}
      </section>

      <div className="grid grid-3">
        <Link to="/scan" className="card link">
          <div className="eyebrow">Scan</div>
          <h3>Classical taqti, layer by layer</h3>
          <p className="muted small">
            The rhythm at a glance, then feet with their letters, then moving and still letters and each word's
            weight. Misfit lines point to the word at fault.
          </p>
        </Link>
        <Link to="/ghalib" className="card link">
          <div className="eyebrow">Ghalib</div>
          <h3>The divan, scanned in full</h3>
          <p className="muted small">
            Every ghazal with its bahr, radeef and qafiya marked, and a map of the whole divan coloured by meter.
          </p>
        </Link>
        <Link to="/bahr" className="card link">
          <div className="eyebrow">Bahr atlas</div>
          <h3>Every meter the engine knows</h3>
          <p className="muted small">
            {atlas.data ? `${atlas.data.meters.length} meters in ${atlas.data.families.length} bahrs` : "Every meter"}, each derived foot by foot from
            its sound form, with Ghalib's ghazals in it.
          </p>
        </Link>
        <Link to="/analysis" className="card link">
          <div className="eyebrow">Analysis</div>
          <h3>Circles, zihafs and the meter map</h3>
          <p className="muted small">
            Rotate Khalil's five circles, try every zihaf on a foot, and explore how the meters connect.
          </p>
        </Link>
        <Link to="/poets" className="card link">
          <div className="eyebrow">Poets</div>
          <h3>Iqbal, Mir, Dagh, Zafar and more</h3>
          <p className="muted small">
            Ghazals by seven more classical poets, each scanned line by line with its bahr, beside Ghalib's full divan.
          </p>
        </Link>
        <Link to="/learn" className="card link">
          <div className="eyebrow">Learn</div>
          <h3>Lessons, practice and a rukn lab</h3>
          <p className="muted small">
            Ten lessons from letters to real words (noon ghunna, izafat, taskīn), endless practice, and a lab to apply
            zihāfs letter by letter.
          </p>
        </Link>
      </div>

      {divan.data && atlas.data ? (
        <FavouriteBahrs divan={divan.data} atlas={atlas.data} />
      ) : (
        <div className="card">
          <div className="eyebrow">Ghalib's favourite bahrs</div>
          <div className="skeleton" style={{ height: 220, marginTop: 8 }} />
        </div>
      )}

      {atlas.data && (
        <div className="home-pair">
          <CircleExplorer atlas={atlas.data} />
          {divan.data && <DivanCharts divan={divan.data} atlas={atlas.data} />}
        </div>
      )}

      {divan.data && <SherSample divan={divan.data} />}
    </div>
  );
}

/* ------------------------------------------------------------ favourite bahrs */

function FavouriteBahrs({ divan, atlas }: { divan: DivanIndex; atlas: Atlas }) {
  const rows = useMemo(() => {
    const by = new Map<string, { n: number; shers: number; fit: number; lines: number; sizes: Map<string, number>; meters: Map<string, number> }>();
    for (const g of divan.ghazals) {
      const b = g.bahr || "—";
      const v = by.get(b) ?? { n: 0, shers: 0, fit: 0, lines: 0, sizes: new Map(), meters: new Map() };
      v.n += 1;
      v.shers += g.num_shers;
      v.fit += g.lines_fit;
      v.lines += g.num_lines;
      v.sizes.set(g.size, (v.sizes.get(g.size) ?? 0) + 1);
      if (g.meter_name) v.meters.set(g.meter_name, (v.meters.get(g.meter_name) ?? 0) + 1);
      by.set(b, v);
    }
    return [...by.entries()].sort((a, b) => b[1].n - a[1].n);
  }, [divan]);
  const total = divan.ghazals.length;
  const max = rows[0]?.[1].n ?? 1;
  const family = new Map(atlas.families.map((f) => [f.bahr, f]));
  const topTwo = rows.slice(0, 2).reduce((a, [, v]) => a + v.n, 0);

  return (
    <section className="card">
      <div className="spread" style={{ alignItems: "flex-start", marginBottom: "0.6rem" }}>
        <div>
          <div className="eyebrow">Ghalib's favourite bahrs</div>
          <p className="small muted" style={{ margin: "0.2rem 0 0", maxWidth: 720 }}>
            {rows.length} bahrs across {total} ghazals. The top two, <Urdu>{rows[0]?.[0]}</Urdu> and <Urdu>{rows[1]?.[0]}</Urdu>, hold{" "}
            {pct(topTwo, total)}% of the divan. Each bar is split by line length; click a bahr to read its ghazals.
          </p>
        </div>
        <div className="legend">
          {SIZES.map((s) => (
            <span key={s} className="row tiny" style={{ gap: "0.3rem" }}>
              <span className="dot" style={{ background: `color-mix(in srgb, var(--ink-2) ${SIZE_SHADE[s]}%, white)` }} />
              <Urdu>{s}</Urdu> {SIZE_EN[s]}
            </span>
          ))}
        </div>
      </div>
      <div className="fav-table" role="table">
        <div className="fav-row fav-head tiny muted" role="row">
          <span>#</span>
          <span>Bahr</span>
          <span>Ghazals by line length</span>
          <span>Ghazals</span>
          <span>Shers</span>
          <span>Fit</span>
          <span>Most used meter</span>
        </div>
        {rows.map(([b, v], i) => {
          const fam = family.get(b);
          const [topMeter, topN] = [...v.meters.entries()].sort((x, y) => y[1] - x[1])[0] ?? [null, 0];
          return (
            <Link key={b} to={`/ghalib?bahr=${encodeURIComponent(b)}`} className="fav-row" role="row">
              <span className="muted small">{i + 1}</span>
              <span className="fav-name">
                <span className="dot" style={{ background: bahrColor(b) }} />
                <span>
                  <Urdu>
                    <b style={{ fontSize: "1.15rem" }}>{b}</b>
                  </Urdu>{" "}
                  {fam && <span className="small">{fam.roman}</span>}
                  {fam?.meaning && <div className="tiny muted">{fam.meaning}</div>}
                </span>
              </span>
              <span className="fav-bar" title={SIZES.map((s) => `${SIZE_EN[s]}: ${v.sizes.get(s) ?? 0}`).join(" · ")}>
                <span className="track" style={{ width: `${(100 * v.n) / max}%` }}>
                  {SIZES.map((s) =>
                    v.sizes.get(s) ? (
                      <span key={s} style={{ flex: v.sizes.get(s), background: `color-mix(in srgb, ${bahrColor(b)} ${SIZE_SHADE[s]}%, white)` }} />
                    ) : null,
                  )}
                </span>
              </span>
              <span className="num">
                <b>{v.n}</b> <span className="tiny muted">{pct(v.n, total)}%</span>
              </span>
              <span className="num">{v.shers}</span>
              <span className="num">
                <Chip tone={pct(v.fit, v.lines) >= 85 ? "ok" : "warn"}>{pct(v.fit, v.lines)}%</Chip>
              </span>
              <span className="small fav-meter">
                {topMeter ? (
                  <>
                    <Urdu>{topMeter}</Urdu>{" "}
                    <span className="muted tiny">×{topN}</span>
                    {v.meters.size > 1 && <span className="muted tiny"> · {v.meters.size} meters</span>}
                  </>
                ) : (
                  <span className="muted">—</span>
                )}
              </span>
            </Link>
          );
        })}
      </div>
    </section>
  );
}

/* ------------------------------------------------------------ circle explorer */

function CircleExplorer({ atlas }: { atlas: Atlas }) {
  const [ci, setCi] = useState(Math.min(2, atlas.circles.length - 1));
  const [start, setStart] = useState(0);
  const circle = atlas.circles[ci];
  const rot = circle.rotations[start] ?? circle.rotations[0];
  const fam = atlas.families.find((f) => f.bahr === rot.bahr);

  return (
    <section className="card stack">
      <div className="spread">
        <div className="eyebrow">Khalil's circles</div>
        <Link to="/learn#circles" className="small">
          Full explorer →
        </Link>
      </div>
      <div className="row">
        <label className="small" style={{ display: "grid", gap: "0.25rem", flex: "1 1 200px" }}>
          Circle
          <select
            value={ci}
            onChange={(e) => {
              setCi(Number(e.target.value));
              setStart(0);
            }}
          >
            {atlas.circles.map((c, i) => (
              <option key={c.name} value={i}>
                {c.name} · {c.roman}
              </option>
            ))}
          </select>
        </label>
        <label className="small" style={{ display: "grid", gap: "0.25rem", flex: "1 1 200px" }}>
          Start reading at
          <select value={start} onChange={(e) => setStart(Number(e.target.value))}>
            {circle.rotations.map((r) => (
              <option key={r.start} value={r.start}>
                {r.start + 1}. {r.used ? `${r.bahr} · ${r.roman}` : "unused (muhmal)"}
                {r.ghalib_ghazals ? ` · ${r.ghalib_ghazals} ghazals` : ""}
              </option>
            ))}
          </select>
        </label>
      </div>
      <div style={{ textAlign: "center" }}>
        <Ring circle={circle} start={start} />
        <UnitLegend />
      </div>
      <div className="fade-in" key={`${ci}-${start}`}>
        <div className="spread">
          <span>
            {rot.used ? (
              <>
                <Urdu>
                  <span style={{ fontSize: "1.35rem" }}>{rot.bahr}</span>
                </Urdu>{" "}
                <b>{rot.roman}</b>
              </>
            ) : (
              <span className="muted">No bahr is built on this reading.</span>
            )}
          </span>
          <Rhythm code={rot.feet.map((f) => f.code).join("/")} small />
        </div>
        <Urdu as="div" className="small muted">
          {rot.feet.map((f) => f.name).join(" ")}
        </Urdu>
        {fam && (
          <p className="small" style={{ margin: "0.4rem 0 0" }}>
            {fam.meters.length} meters in the engine
            {fam.ghalib_ghazals > 0 ? `, ${fam.ghalib_ghazals} of Ghalib's ghazals` : ""}.{" "}
            <Link to={`/bahr?q=${encodeURIComponent(fam.bahr)}`}>Atlas</Link>
            {fam.ghalib_ghazals > 0 && (
              <>
                {" · "}
                <Link to={`/ghalib?bahr=${encodeURIComponent(fam.bahr)}`}>Ghazals</Link>
              </>
            )}
          </p>
        )}
      </div>
    </section>
  );
}

/* ------------------------------------------------------------ charts */

function DivanCharts({ divan, atlas }: { divan: DivanIndex; atlas: Atlas }) {
  const rows = divan.ghazals;
  const bahrs = useMemo(() => {
    const c = new Map<string, number>();
    rows.forEach((g) => c.set(g.bahr, (c.get(g.bahr) ?? 0) + 1));
    return [...c.entries()].sort((a, b) => b[1] - a[1]).map(([b]) => b);
  }, [rows]);
  const cell = (b: string, s: string) => rows.filter((g) => g.bahr === b && g.size === s).length;
  const max = Math.max(...bahrs.flatMap((b) => SIZES.map((s) => cell(b, s))), 1);

  const sylls = useMemo(() => {
    const m = new Map<number, number>();
    const byName = new Map(atlas.meters.map((x) => [x.name, x]));
    rows.forEach((g) => {
      const s = g.meter_name ? byName.get(g.meter_name)?.syllables : null;
      if (s) m.set(s, (m.get(s) ?? 0) + 1);
    });
    return [...m.entries()].sort((a, b) => a[0] - b[0]);
  }, [rows, atlas]);
  const sMax = Math.max(...sylls.map(([, v]) => v), 1);

  const shers = useMemo(() => {
    const buckets = [
      { label: "1–5", lo: 1, hi: 5 },
      { label: "6–7", lo: 6, hi: 7 },
      { label: "8–9", lo: 8, hi: 9 },
      { label: "10–12", lo: 10, hi: 12 },
      { label: "13+", lo: 13, hi: Infinity },
    ];
    return buckets.map((b) => ({ ...b, n: rows.filter((g) => g.num_shers >= b.lo && g.num_shers <= b.hi).length }));
  }, [rows]);
  const shMax = Math.max(...shers.map((s) => s.n), 1);

  return (
    <section className="card stack">
      <div className="spread">
        <div className="eyebrow">The divan in charts</div>
        <Link to="/analysis?tab=ghalib" className="small">
          More analysis →
        </Link>
      </div>
      <div>
        <div className="small" style={{ marginBottom: "0.3rem" }}>
          Bahr × length of line
        </div>
        <table className="heat">
          <thead>
            <tr>
              <th />
              {SIZES.map((s) => (
                <th key={s}>
                  <Urdu>{s}</Urdu>
                  <div className="tiny">{SIZE_EN[s]}</div>
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {bahrs.map((b) => (
              <tr key={b}>
                <td className="lbl">
                  <Urdu>{b}</Urdu>
                </td>
                {SIZES.map((s) => {
                  const v = cell(b, s);
                  return (
                    <td key={s} style={{ background: v ? `color-mix(in srgb, ${bahrColor(b)} ${15 + (85 * v) / max}%, white)` : "#f4efe4", color: v / max > 0.5 ? "#fff" : "var(--ink)" }}>
                      {v || ""}
                    </td>
                  );
                })}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <div className="home-charts">
        <div>
          <div className="small" style={{ marginBottom: "0.3rem" }}>
            Syllables per misra
          </div>
          <div className="vbars">
            {sylls.map(([k, v]) => (
              <div key={k} title={`${v} ghazals in ${k}-syllable meters`}>
                <span className="tiny muted">{v}</span>
                <span className="bar" style={{ height: `${(100 * v) / sMax}%`, background: "var(--accent-2)" }} />
                <span className="tiny">{k}</span>
              </div>
            ))}
          </div>
        </div>
        <div>
          <div className="small" style={{ marginBottom: "0.3rem" }}>
            Shers per ghazal
          </div>
          <div className="vbars">
            {shers.map((b) => (
              <div key={b.label} title={`${b.n} ghazals with ${b.label} shers`}>
                <span className="tiny muted">{b.n}</span>
                <span className="bar" style={{ height: `${(100 * b.n) / shMax}%`, background: "var(--accent)" }} />
                <span className="tiny">{b.label}</span>
              </div>
            ))}
          </div>
        </div>
      </div>
    </section>
  );
}

/* ------------------------------------------------------------ a sher from the divan */

function SherSample({ divan }: { divan: DivanIndex }) {
  const pool = divan.ghazals;
  const [i, setI] = useState(() => Math.floor(Math.random() * pool.length));
  const g = pool[i];
  if (!g) return null;
  return (
    <section className="card" style={{ borderTop: `3px solid ${bahrColor(g.bahr)}` }}>
      <div className="spread">
        <div className="eyebrow">From the divan</div>
        <button className="btn ghost" onClick={() => setI(Math.floor(Math.random() * pool.length))}>
          Another ghazal
        </button>
      </div>
      <Urdu as="div" className="matla" key={i}>
        {g.matla[0]}
        <br />
        {g.matla[1]}
      </Urdu>
      <div className="spread small" style={{ marginTop: "0.5rem" }}>
        <span className="row" style={{ gap: "0.4rem" }}>
          <span className="dot" style={{ background: bahrColor(g.bahr) }} />
          <Urdu>{g.meter_name ?? g.bahr}</Urdu>
          <span className="muted">· {g.num_shers} shers</span>
        </span>
        <Link to={`/ghalib/${g.number}`} onMouseEnter={() => api.prefetchGhazal(g.number)}>
          Read and scan ghazal {g.number} →
        </Link>
      </div>
    </section>
  );
}
