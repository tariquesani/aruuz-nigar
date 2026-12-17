import { useMemo, useState } from "react";
import { Link, useNavigate, useSearchParams } from "react-router-dom";
import { forceCenter, forceCollide, forceLink, forceManyBody, forceSimulation, forceX, forceY, type SimulationNodeDatum } from "d3-force";
import { api, useLoad } from "../lib/api";
import { bahrColor, pct, SIZE_EN } from "../lib/prosody";
import type { Atlas, Circle, DivanIndex, GraphNode } from "../lib/types";
import { Chip, ErrorBox, Loading, Rhythm, UnitChips, UnitLegend, Urdu, useTooltip } from "../components/ui";

type Tab = "circles" | "zihaf" | "map" | "ghalib";
const TABS: { key: Tab; label: string }[] = [
  { key: "circles", label: "Khalil's circles" },
  { key: "zihaf", label: "Zihaf lab" },
  { key: "map", label: "Meter map" },
  { key: "ghalib", label: "Ghalib's meters" },
];

export default function Analysis() {
  const atlas = useLoad(api.atlas, "atlas");
  const divan = useLoad(api.divan, "divan");
  const [params, setParams] = useSearchParams();
  const tab = (params.get("tab") as Tab) || "circles";

  if (atlas.error) return <ErrorBox error={atlas.error} retry={atlas.retry} />;
  if (!atlas.data) return <Loading lines={4} label="Loading the atlas" />;

  return (
    <div className="fade-in">
      <h1>Analysis of the bahr</h1>
      <p className="muted">
        Where the meters come from and how they change: the circles that generate the bahrs, the zihafs that bend each
        foot, the network of meters one change apart, and what Ghalib actually used.
      </p>
      <div className="tabs" role="tablist">
        {TABS.map((t) => (
          <button key={t.key} role="tab" aria-selected={tab === t.key} className={tab === t.key ? "on" : ""} onClick={() => setParams({ tab: t.key }, { replace: true })}>
            {t.label}
          </button>
        ))}
      </div>
      {tab === "circles" && <Circles atlas={atlas.data} />}
      {tab === "zihaf" && <ZihafLab atlas={atlas.data} />}
      {tab === "map" && <MeterMap atlas={atlas.data} />}
      {tab === "ghalib" && (divan.data ? <GhalibMeters atlas={atlas.data} divan={divan.data} /> : divan.error ? <ErrorBox error={divan.error} retry={divan.retry} /> : <Loading lines={3} />)}
    </div>
  );
}

/* ------------------------------------------------------------ circles */

const UNIT_COLOR: Record<string, string> = { W: "var(--wm)", F: "var(--wf)", S: "var(--sk)", T: "var(--ss)" };

function Ring({ circle, start }: { circle: Circle; start: number }) {
  const R = 150;
  const C = 190;
  const n = circle.units.length;
  // each unit gets an arc proportional to its letters: pegs 3, light cord 2, heavy cord 2
  const weights = circle.units.map((u) => (u.unit === "S" ? 2 : u.unit === "T" ? 2 : 3));
  const total = weights.reduce((a, b) => a + b, 0);
  const angles: number[] = [];
  let acc = 0;
  for (const w of weights) {
    angles.push(acc);
    acc += (w / total) * 360;
  }
  const rotation = -(angles[start] + ((weights[start] / total) * 360) / 2);
  const arc = (a0: number, a1: number, r: number) => {
    const rad = (d: number) => ((d - 90) * Math.PI) / 180;
    const p = (d: number) => [C + r * Math.cos(rad(d)), C + r * Math.sin(rad(d))];
    const [x0, y0] = p(a0);
    const [x1, y1] = p(a1);
    return `M ${x0} ${y0} A ${r} ${r} 0 ${a1 - a0 > 180 ? 1 : 0} 1 ${x1} ${y1}`;
  };
  return (
    <svg viewBox="0 0 380 380" style={{ width: "100%", maxWidth: 420 }} role="img" aria-label={`The circle ${circle.roman}`}>
      <circle cx={C} cy={C} r={R + 26} fill="#fbf5e8" stroke="var(--line)" />
      <g style={{ transform: `rotate(${rotation}deg)`, transformOrigin: `${C}px ${C}px`, transition: "transform 0.7s cubic-bezier(.4,1.4,.5,1)" }}>
        {circle.units.map((u, i) => {
          const a0 = angles[i] + 1.5;
          const a1 = angles[i] + (weights[i] / total) * 360 - 1.5;
          const mid = (a0 + a1) / 2;
          const rad = ((mid - 90) * Math.PI) / 180;
          const lx = C + (R - 38) * Math.cos(rad);
          const ly = C + (R - 38) * Math.sin(rad);
          return (
            <g key={i}>
              <path d={arc(a0, a1, R)} stroke={UNIT_COLOR[u.unit]} strokeWidth={i === start ? 30 : 22} fill="none" strokeLinecap="butt" opacity={i === start ? 1 : 0.85} />
              <text x={lx} y={ly} textAnchor="middle" dominantBaseline="middle" fontSize="16" fontWeight="700" fill="var(--ink)" fontFamily="ui-monospace, monospace" style={{ transform: `rotate(${-rotation}deg)`, transformOrigin: `${lx}px ${ly}px`, transition: "transform 0.7s" }}>
                {u.code}
              </text>
            </g>
          );
        })}
      </g>
      <path d={`M ${C} ${C - R - 30} l -9 -14 h 18 z`} fill="var(--accent)" />
      <text x={C} y={C - 8} textAnchor="middle" fontFamily="var(--urdu)" fontSize="26" fill="var(--ink)">
        {circle.name}
      </text>
      <text x={C} y={C + 26} textAnchor="middle" fontSize="12" fill="var(--ink-3)">
        {n} units · read from the arrow
      </text>
    </svg>
  );
}

function Circles({ atlas }: { atlas: Atlas }) {
  const [ci, setCi] = useState(2);
  const [start, setStart] = useState(0);
  const circle = atlas.circles[ci];
  const rot = circle.rotations[start];
  const fam = atlas.families.find((f) => f.bahr === rot.bahr);

  return (
    <div className="stack">
      <p className="note">
        Khalīl ibn Aḥmad (8th c.) found that the Arabic bahrs fall into five rings of cords and pegs: start reading a
        ring at a different point and another bahr comes out. Some starting points give no bahr in use (muhmal). Urdu
        inherited these bahrs; most Urdu poetry uses the مجتلبہ, متفقہ and مشتبہ rings.
      </p>
      <div className="row">
        {atlas.circles.map((c, i) => (
          <button key={c.name} className={`btn ${i === ci ? "primary" : ""}`} onClick={() => (setCi(i), setStart(0))}>
            <Urdu>{c.name}</Urdu> <span className="small">{c.roman.split(" ")[0]}</span>
          </button>
        ))}
      </div>
      <div className="circle-wrap">
        <div className="card" style={{ textAlign: "center" }}>
          <Ring circle={circle} start={start} />
          <UnitLegend />
        </div>
        <div className="stack">
          <div className="card">
            <div className="eyebrow">{circle.roman}</div>
            <p className="small">{circle.note}</p>
            <div className="rot-list">
              {circle.rotations.map((r) => (
                <button key={r.start} className={`${r.start === start ? "on" : ""} ${r.used ? "" : "muhmal"}`} onClick={() => setStart(r.start)}>
                  <span className="muted tiny">{r.start + 1}</span>
                  <span>
                    {r.used ? (
                      <>
                        <Urdu>{r.bahr}</Urdu> <span className="small">{r.roman}</span>
                      </>
                    ) : (
                      <span className="small muted">unused rotation (muhmal)</span>
                    )}
                    <Urdu as="div" className="small muted">
                      {r.feet.map((f) => f.name).join(" ")}
                    </Urdu>
                  </span>
                  {r.ghalib_ghazals > 0 && <Chip tone="ink">{r.ghalib_ghazals}</Chip>}
                </button>
              ))}
            </div>
          </div>
          <div className="card fade-in" key={`${ci}-${start}`}>
            <div className="spread">
              <div>
                <div className="eyebrow">Reading from unit {start + 1}</div>
                {rot.used ? (
                  <>
                    <Urdu>
                      <span style={{ fontSize: "1.4rem" }}>{rot.bahr}</span>
                    </Urdu>{" "}
                    <b>{rot.roman}</b>
                  </>
                ) : (
                  <span className="muted">No bahr is built on this reading.</span>
                )}
              </div>
              <Rhythm code={rot.feet.map((f) => f.code).join("/")} />
            </div>
            <div className="taqti" dir="rtl">
              {rot.feet.map((f, i) => (
                <div key={i} className="t-foot" style={{ minWidth: 100 }}>
                  <div className="t-foot-name">{f.name}</div>
                  <div style={{ textAlign: "center" }}>
                    <UnitChips parts={f.units.map((u) => ({ type: u === "W" ? "Wm" : u === "F" ? "Wf" : u === "S" ? "Sk" : "Ss", code: "" }))} />
                  </div>
                </div>
              ))}
            </div>
            {fam && (
              <div className="small">
                In the engine: {fam.meters.length} meters
                {fam.ghalib_ghazals > 0 && `, ${fam.ghalib_ghazals} of Ghalib's ghazals`}.{" "}
                <Link to={`/bahr?q=${encodeURIComponent(fam.bahr)}`}>Open in the atlas →</Link>
              </div>
            )}
            {rot.used && !rot.in_engine && <div className="small muted">Arabic bahr; the engine has no Urdu meter in it.</div>}
          </div>
        </div>
      </div>
    </div>
  );
}

/* ------------------------------------------------------------ zihaf lab */

function ZihafLab({ atlas }: { atlas: Atlas }) {
  const [fi, setFi] = useState(0);
  const foot = atlas.zihafs[fi];
  const usage = useMemo(() => {
    const count = new Map<string, number>();
    for (const m of atlas.meters) for (const d of m.derivation) if (d.sound_code === foot.code) count.set(d.code, (count.get(d.code) ?? 0) + 1);
    return count;
  }, [atlas, foot]);

  return (
    <div className="stack">
      <p className="note">
        A zihaf is a licensed change to a foot's cords: dropping or silencing a letter. Some are allowed anywhere in a
        line; others (ʿilal, like ḥadhf and qaṭʿ) only at the end of a misra, where they give the line its cadence. Pick
        a sound foot to see every form the engine's meters use.
      </p>
      <div className="row">
        {atlas.zihafs.map((z, i) => (
          <button key={z.code} className={`btn ${i === fi ? "primary" : ""}`} onClick={() => setFi(i)}>
            <Urdu>{z.foot}</Urdu>
          </button>
        ))}
      </div>
      <div className="card spread">
        <div>
          <div className="eyebrow">Sound foot</div>
          <Urdu>
            <span style={{ fontSize: "1.6rem" }}>{foot.foot}</span>
          </Urdu>{" "}
          <code>{foot.code}</code>
        </div>
        <div className="stack" style={{ textAlign: "right" }}>
          <Rhythm code={foot.code} />
          <UnitChips parts={foot.parts} />
        </div>
      </div>
      <div className="grid grid-3">
        {foot.variants.map((v) => (
          <div key={v.zihaf + v.code} className="card">
            <div className="spread">
              <span>
                <Urdu>
                  <b style={{ fontSize: "1.15rem" }}>{v.zihaf}</b>
                </Urdu>{" "}
                <span className="muted small">{v.roman}</span>
              </span>
              {usage.get(v.code) ? <Chip tone="ok">{usage.get(v.code)} uses</Chip> : <Chip>not in table</Chip>}
            </div>
            <div className="spread" style={{ margin: "0.3rem 0" }}>
              <Urdu>
                <span style={{ fontSize: "1.3rem" }}>{v.foot}</span>
              </Urdu>
              <Rhythm code={v.code} small />
            </div>
            <div style={{ textAlign: "right" }}>
              <UnitChips parts={v.parts} />
            </div>
            <p className="small muted" style={{ marginTop: "0.4rem" }}>
              {v.what}
            </p>
          </div>
        ))}
      </div>
    </div>
  );
}

/* ------------------------------------------------------------ meter map */

interface SimNode extends SimulationNodeDatum, GraphNode {}
interface SimLink {
  source: SimNode;
  target: SimNode;
  kind: string;
}

function useLayout(atlas: Atlas) {
  return useMemo(() => {
    const nodes: SimNode[] = atlas.graph.nodes.map((n) => ({ ...n }));
    const index = new Map(nodes.map((n) => [n.id, n]));
    const links = atlas.graph.edges.map((e) => ({ source: e.source, target: e.target, kind: e.kind }));
    // pull each bahr toward its own spot so families form islands
    const bahrs = [...new Set(nodes.map((n) => n.bahr))];
    const spot = new Map(bahrs.map((b, i) => [b, { x: 330 * Math.cos((2 * Math.PI * i) / bahrs.length), y: 230 * Math.sin((2 * Math.PI * i) / bahrs.length) }]));
    const sim = forceSimulation(nodes)
      .force("link", forceLink(links).id((d) => (d as SimNode).id).distance(26).strength(0.7))
      .force("charge", forceManyBody().strength(-38))
      .force("x", forceX<SimNode>((d) => spot.get(d.bahr)!.x).strength(0.12))
      .force("y", forceY<SimNode>((d) => spot.get(d.bahr)!.y).strength(0.12))
      .force("collide", forceCollide<SimNode>((d) => 6 + Math.sqrt(d.ghalib) * 3))
      .force("center", forceCenter(0, 0))
      .stop();
    for (let i = 0; i < 320; i++) sim.tick();
    const xs = nodes.map((n) => n.x ?? 0);
    const ys = nodes.map((n) => n.y ?? 0);
    const pad = 40;
    const box = [Math.min(...xs) - pad, Math.min(...ys) - pad, Math.max(...xs) - Math.min(...xs) + 2 * pad, Math.max(...ys) - Math.min(...ys) + 2 * pad];
    const labels = bahrs.map((b) => {
      const ns = nodes.filter((n) => n.bahr === b);
      return { bahr: b, x: ns.reduce((a, n) => a + (n.x ?? 0), 0) / ns.length, y: Math.min(...ns.map((n) => n.y ?? 0)) - 14 };
    });
    return { nodes, links: links as unknown as SimLink[], box, labels, index };
  }, [atlas]);
}

function MeterMap({ atlas }: { atlas: Atlas }) {
  const { nodes, links, box, labels } = useLayout(atlas);
  const [focus, setFocus] = useState<string | null>(null);
  const tip = useTooltip();
  const nav = useNavigate();
  const near = useMemo(() => {
    if (!focus) return null;
    const s = new Set([focus]);
    links.forEach((l) => {
      if (l.source.id === focus) s.add(l.target.id);
      if (l.target.id === focus) s.add(l.source.id);
    });
    return s;
  }, [focus, links]);

  return (
    <div className="stack">
      <p className="note">
        Each dot is a meter; bigger dots are meters Ghalib wrote in. A grey line joins two meters that differ in one
        foot by a single zihaf; a gold dashed line joins forms that تسکینِ اوسط treats as one (two shorts merged into a
        long), which poets mix freely. Hover a dot to see its neighbours; click to open it.
      </p>
      <div className="graph-box" onMouseLeave={() => (setFocus(null), tip.hide())}>
        <svg viewBox={box.join(" ")} preserveAspectRatio="xMidYMid meet">
          {links.map((l, i) => {
            const on = !near || (near.has(l.source.id) && near.has(l.target.id));
            return (
              <line
                key={i}
                x1={l.source.x}
                y1={l.source.y}
                x2={l.target.x}
                y2={l.target.y}
                stroke={l.kind === "taskeen" ? "var(--gold)" : "#b9ad99"}
                strokeWidth={l.kind === "taskeen" ? 1.8 : 1}
                strokeDasharray={l.kind === "taskeen" ? "4 3" : undefined}
                opacity={on ? 0.9 : 0.1}
              />
            );
          })}
          {nodes.map((n) => (
            <circle
              key={n.id}
              cx={n.x}
              cy={n.y}
              r={4 + Math.sqrt(n.ghalib) * 2.6}
              fill={bahrColor(n.bahr)}
              stroke="#fff"
              strokeWidth={1.2}
              opacity={!near || near.has(n.id) ? 1 : 0.15}
              style={{ cursor: "pointer" }}
              onMouseEnter={() => setFocus(n.id)}
              onMouseMove={(e) =>
                tip.show(
                  e,
                  <>
                    <Urdu as="div">{n.name}</Urdu>
                    <div className="tiny">
                      {n.roman} · {n.syllables} syllables{n.ghalib ? ` · ${n.ghalib} Ghalib ghazals` : ""}
                    </div>
                  </>,
                )
              }
              onClick={() => nav(`/bahr/${n.id}`)}
            />
          ))}
          {labels.map((l) => (
            <text key={l.bahr} x={l.x} y={l.y} textAnchor="middle" fontFamily="var(--urdu)" fontSize="19" fill={bahrColor(l.bahr)} style={{ pointerEvents: "none" }}>
              {l.bahr}
            </text>
          ))}
        </svg>
        <div className="graph-legend">
          <div>
            <span style={{ display: "inline-block", width: 22, borderTop: "1px solid #b9ad99", verticalAlign: "middle" }} /> one zihaf apart
          </div>
          <div>
            <span style={{ display: "inline-block", width: 22, borderTop: "2px dashed var(--gold)", verticalAlign: "middle" }} /> same bahr by تسکین
          </div>
          <div className="muted">
            {nodes.length} meters · {links.length} links
          </div>
        </div>
      </div>
      {tip.node}
    </div>
  );
}

/* ------------------------------------------------------------ Ghalib's meters */

function GhalibMeters({ atlas, divan }: { atlas: Atlas; divan: DivanIndex }) {
  const rows = divan.ghazals;
  const bahrs = [...new Set(rows.map((g) => g.bahr))];
  const sizes = ["مربع", "مسدس", "مثمن"];
  const cell = (b: string, s: string) => rows.filter((g) => g.bahr === b && g.size === s).length;
  const max = Math.max(...bahrs.flatMap((b) => sizes.map((s) => cell(b, s))), 1);

  const byMeter = new Map<string, { n: number; fit: number; lines: number }>();
  rows.forEach((g) => {
    const k = g.meter_name ?? "—";
    const v = byMeter.get(k) ?? { n: 0, fit: 0, lines: 0 };
    v.n += 1;
    v.fit += g.lines_fit;
    v.lines += g.num_lines;
    byMeter.set(k, v);
  });
  const meters = [...byMeter.entries()].sort((a, b) => b[1].n - a[1].n);
  const idOf = new Map(atlas.meters.map((m) => [m.name, m.id]));
  const used = atlas.meters.filter((m) => m.ghalib.length > 0).length;

  const sylls = new Map<number, number>();
  rows.forEach((g) => {
    const m = atlas.meters.find((x) => x.name === g.meter_name);
    if (m?.syllables) sylls.set(m.syllables, (sylls.get(m.syllables) ?? 0) + 1);
  });
  const sMax = Math.max(...sylls.values(), 1);

  return (
    <div className="stack">
      <p className="note">
        Ghalib wrote in {used} of the engine's {atlas.meters.length} meters and {bahrs.length} bahrs. Most of the divan
        sits in Ramal and Hazaj, the two bahrs Urdu took most from Persian. The fit column shows how well the engine
        reads each meter: low numbers point to words it still scans wrongly, not to Ghalib.
      </p>
      <div className="grid" style={{ gridTemplateColumns: "minmax(0,1fr) minmax(0,1fr)", alignItems: "start" }}>
        <div className="card">
          <div className="eyebrow">Bahr × length of line (ghazals)</div>
          <table className="heat">
            <thead>
              <tr>
                <th />
                {sizes.map((s) => (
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
                  {sizes.map((s) => {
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
        <div className="card">
          <div className="eyebrow">Syllables per misra</div>
          {[...sylls.entries()]
            .sort((a, b) => a[0] - b[0])
            .map(([k, v]) => (
              <div key={k} className="hbar" style={{ gridTemplateColumns: "40px 1fr 40px" }}>
                <span className="label">{k}</span>
                <span className="track">
                  <span className="fill" style={{ display: "block", width: `${(100 * v) / sMax}%`, background: "var(--accent-2)" }} />
                </span>
                <span className="val">{v}</span>
              </div>
            ))}
          <p className="tiny muted">Ghazals by the syllable count of their meter (before any variant).</p>
        </div>
      </div>
      <div className="card">
        <div className="eyebrow">Every meter Ghalib used</div>
        {meters.map(([name, v]) => (
          <div key={name} className="hbar" style={{ gridTemplateColumns: "minmax(200px, 2fr) 3fr 110px" }}>
            <span className="label">
              {idOf.get(name) ? (
                <Link to={`/bahr/${idOf.get(name)}`}>
                  <Urdu>{name}</Urdu>
                </Link>
              ) : (
                <Urdu>{name}</Urdu>
              )}
            </span>
            <span className="track">
              <span className="fill" style={{ display: "block", width: `${(100 * v.n) / meters[0][1].n}%`, background: bahrColor(rows.find((g) => g.meter_name === name)?.bahr) }} />
            </span>
            <span className="val small">
              {v.n} · {pct(v.fit, v.lines)}% fit
            </span>
          </div>
        ))}
      </div>
    </div>
  );
}
