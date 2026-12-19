import { useEffect, useMemo, useRef, useState, type KeyboardEvent } from "react";
import { Link, useNavigate, useSearchParams } from "react-router-dom";
import { forceCenter, forceCollide, forceLink, forceManyBody, forceSimulation, forceX, forceY, type SimulationNodeDatum } from "d3-force";
import { api, useLoad } from "../lib/api";
import { bahrColor, pct, SIZE_EN } from "../lib/prosody";
import type { Atlas, DivanIndex, GraphNode, Meter } from "../lib/types";
import { Chip, ErrorBox, Loading, Rhythm, UnitChips, Urdu, useTooltip } from "../components/ui";

type Tab = "zihaf" | "map" | "ghalib";
const TABS: { key: Tab; label: string }[] = [
  { key: "zihaf", label: "Zihaf lab" },
  { key: "map", label: "Meter map" },
  { key: "ghalib", label: "Ghalib's meters" },
];

export default function Analysis() {
  const atlas = useLoad(api.atlas, "atlas");
  const divan = useLoad(api.divan, "divan");
  const [params, setParams] = useSearchParams();
  const asked = params.get("tab");
  const tab = (asked as Tab) || "zihaf";
  const navigate = useNavigate();
  // the circles live in Learn now; old links land there
  useEffect(() => {
    if (asked === "circles") navigate("/learn#circles", { replace: true });
  }, [asked, navigate]);

  if (atlas.error) return <ErrorBox error={atlas.error} retry={atlas.retry} />;
  if (!atlas.data) return <Loading lines={4} label="Loading the atlas" />;

  return (
    <div className="fade-in">
      <h1>Analysis of the bahr</h1>
      <p className="muted">
        How the meters change: the zihafs that bend each foot, the network of meters one change apart, and what Ghalib
        actually used. Khalil's circles, which generate the bahrs, are in <Link to="/learn#circles">Learn</Link>.
      </p>
      <div className="tabs" role="tablist">
        {TABS.map((t) => (
          <button key={t.key} role="tab" aria-selected={tab === t.key} className={tab === t.key ? "on" : ""} onClick={() => setParams({ tab: t.key }, { replace: true })}>
            {t.label}
          </button>
        ))}
      </div>
      {tab === "zihaf" && <ZihafLab atlas={atlas.data} divan={divan.data} />}
      {tab === "map" && <MeterMap atlas={atlas.data} />}
      {tab === "ghalib" && (divan.data ? <GhalibMeters atlas={atlas.data} divan={divan.data} /> : divan.error ? <ErrorBox error={divan.error} retry={divan.retry} /> : <Loading lines={3} />)}
    </div>
  );
}

/* ------------------------------------------------------------ circles */

function ZihafLab({ atlas, divan }: { atlas: Atlas; divan: DivanIndex | null }) {
  const [fi, setFi] = useState(0);
  const [picked, setPicked] = useState<string | null>(null);
  const foot = atlas.zihafs[fi];
  const usage = useMemo(() => {
    const count = new Map<string, number>();
    for (const m of atlas.meters) for (const d of m.derivation) if (d.sound_code === foot.code) count.set(d.code, (count.get(d.code) ?? 0) + 1);
    return count;
  }, [atlas, foot]);
  // meters that use each form of this foot, and Ghalib's ghazals in them
  const metersFor = useMemo(() => {
    const by = new Map<string, Meter[]>();
    for (const m of atlas.meters)
      if (m.derivation.some((d) => d.sound_code === foot.code))
        for (const code of new Set(m.derivation.filter((d) => d.sound_code === foot.code).map((d) => d.code))) by.set(code, [...(by.get(code) ?? []), m]);
    return by;
  }, [atlas, foot]);
  const ghazalOf = useMemo(() => new Map((divan?.ghazals ?? []).map((g) => [g.number, g])), [divan]);
  const variant = foot.variants.find((v) => v.zihaf + v.code === picked) ?? null;
  const pickedMeters = variant ? metersFor.get(variant.code) ?? [] : [];
  const pickedGhazals = pickedMeters.reduce((a, m) => a + m.ghalib.length, 0);
  const panel = useRef<HTMLDivElement>(null);
  useEffect(() => {
    if (picked) panel.current?.scrollIntoView({ behavior: "smooth", block: "start" });
  }, [picked]);
  const plural = (n: number, word: string) => `${n} ${word}${n === 1 ? "" : "s"}`;

  return (
    <div className="stack">
      <p className="note">
        A zihaf is a licensed change to a foot's cords: dropping or silencing a letter. Some are allowed anywhere in a
        line; others (ʿilal, like ḥadhf and qaṭʿ) only at the end of a misra, where they give the line its cadence. Pick
        a sound foot to see every form the engine's meters use.
      </p>
      <div className="row">
        {atlas.zihafs.map((z, i) => (
          <button key={z.code} className={`btn ${i === fi ? "primary" : ""}`} onClick={() => { setFi(i); setPicked(null); }}>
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
        {foot.variants.map((v) => {
          const key = v.zihaf + v.code;
          const uses = usage.get(v.code) ?? 0;
          const ghazals = (metersFor.get(v.code) ?? []).reduce((a, m) => a + m.ghalib.length, 0);
          const props = uses
            ? {
                role: "button",
                tabIndex: 0,
                "aria-pressed": picked === key,
                title: ghazals ? `Show ${ghazals === 1 ? "the ghazal" : `the ${ghazals} ghazals`} of Ghalib in these meters` : "Show the meters that use this form",
                onClick: () => setPicked(picked === key ? null : key),
                onKeyDown: (e: KeyboardEvent<HTMLDivElement>) => {
                  if (e.key === "Enter" || e.key === " ") {
                    e.preventDefault();
                    setPicked(picked === key ? null : key);
                  }
                },
                style: { cursor: "pointer", outline: picked === key ? "2px solid var(--accent)" : undefined },
              }
            : {};
          return (
          <div key={key} className={`card ${uses ? "link" : ""}`} {...props}>
            <div className="spread">
              <span>
                <Urdu>
                  <b style={{ fontSize: "1.15rem" }}>{v.zihaf}</b>
                </Urdu>{" "}
                <span className="muted small">{v.roman}</span>
              </span>
              {uses ? (
                <span className="row" style={{ gap: "0.3rem" }}>
                  <Chip tone="ok">{plural(uses, "use")}</Chip>
                  {ghazals > 0 && <Chip tone="ink">{plural(ghazals, "ghazal")}</Chip>}
                </span>
              ) : (
                <Chip>not in table</Chip>
              )}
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
          );
        })}
      </div>
      {variant && (
        <div ref={panel} className="card fade-in" style={{ scrollMarginTop: "5rem" }}>
          <div className="spread" style={{ marginBottom: "0.5rem" }}>
            <div className="eyebrow">
              <Urdu>{variant.zihaf}</Urdu> ({variant.roman}) · {plural(pickedMeters.length, "meter")} · {plural(pickedGhazals, "ghazal")} by Ghalib
            </div>
            <button className="btn ghost" onClick={() => setPicked(null)}>
              Close
            </button>
          </div>
          {pickedMeters.map((m) => (
            <div key={m.id} style={{ marginBottom: "0.8rem" }}>
              <div className="spread small">
                <Link to={`/bahr/${m.id}`}>
                  <Urdu>{m.name}</Urdu>
                </Link>
                <span className="muted">{m.ghalib.length ? plural(m.ghalib.length, "ghazal") : "no ghazal by Ghalib"}</span>
              </div>
              {m.ghalib.length > 0 && (
                <details className="ghazal-drop">
                  <summary className="small">Show the {plural(m.ghalib.length, "ghazal")}</summary>
                <div className="grid grid-2" style={{ marginTop: "0.35rem" }}>
                  {m.ghalib.map((n) => {
                    const g = ghazalOf.get(n);
                    return (
                      <Link key={n} to={`/ghalib/${n}`} className="card link" onMouseEnter={() => api.prefetchGhazal(n)} style={{ borderTop: `3px solid ${bahrColor(m.bahr)}`, padding: "0.5rem 0.75rem" }}>
                        <div className="spread small">
                          <span className="muted">Ghazal {n}</span>
                          {g && <span className="muted">{plural(g.num_shers, "sher")}</span>}
                        </div>
                        {g && (
                          <Urdu as="div" className="matla">
                            {g.matla[0]}
                          </Urdu>
                        )}
                      </Link>
                    );
                  })}
                </div>
                </details>
              )}
            </div>
          ))}
        </div>
      )}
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
