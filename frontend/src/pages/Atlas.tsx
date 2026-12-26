import { useEffect, useMemo, useRef, useState, type MouseEvent } from "react";
import { Link, useSearchParams } from "react-router-dom";
import { api, useLoad } from "../lib/api";
import type { Atlas as AtlasData, Family, Meter } from "../lib/types";
import { Beats, Feet } from "../components/Beats";
import { Urdu } from "../components/ui";
import "./divan-page.css";
import "./atlas.css";

type Bahr = Family & { roman: string; gloss: string; all: Meter[]; lead: Meter };

/** "Maḥdhūf" is found by typing "mahdhuf" */
const plain = (s: string) => s.normalize("NFD").replace(/[\u0300-\u036fʿʾ]/g, "").toLowerCase();
const plural = (n: number, one: string) => `${n} ${one}${n === 1 ? "" : "s"}`;

function hit(m: Meter, b: Bahr, q: string): boolean {
  const s = plain(q);
  // a pattern finds the meters that begin with it, with or without the foot breaks
  if (/^[=\-/+\s]+$/.test(q)) return m.code.startsWith(q.replace(/[^=-]/g, ""));
  return !q || m.name.includes(q) || m.bahr.includes(q) || plain(m.roman).includes(s) || plain(b.roman).includes(s);
}

function bahrs({ families, meters }: AtlasData): Bahr[] {
  const byId = new Map(meters.map((m) => [m.id, m]));
  return families.map((f) => {
    const all = f.meters.flatMap((id) => byId.get(id) ?? []);
    return {
      ...f,
      all,
      roman: f.roman.replace(/\s*\(.*\)$/, ""),
      // the first sense only: "Trotting, or haste; like a running gait." is long for a caption
      gloss: f.meaning.split(/[;(.]/)[0].trim().toLowerCase(),
      // the bahr is shown by the meter Ghalib used most, or its plain form
      lead: all.reduce((a, m) => (m.ghalib.length > a.ghalib.length ? m : a), all[0]),
    };
  });
}

/** Every meter the engine knows, by bahr. */
export default function Atlas() {
  const atlas = useLoad(api.atlas, "atlas");
  const list = useMemo(() => (atlas.data ? bahrs(atlas.data) : null), [atlas.data]);
  if (!list)
    return (
      <section className="bk-top" aria-busy={!atlas.error}>
        <div className="bk-in bk-wait">
          {atlas.error ? (
            <p role="alert">
              The atlas did not load. {atlas.error} <button onClick={atlas.retry}>Try again</button>
            </p>
          ) : (
            <p>Loading the atlas</p>
          )}
        </div>
      </section>
    );
  return <Sheet list={list} />;
}

function Sheet({ list }: { list: Bahr[] }) {
  const [params, setParams] = useSearchParams();
  const q = params.get("q")?.trim() ?? "";
  const onlyGhalib = params.get("ghalib") === "1";
  const set = (k: string, v: string) => {
    const p = new URLSearchParams(params);
    if (v) p.set(k, v);
    else p.delete(k);
    setParams(p, { replace: true });
  };

  // a link to /bahr?q=رمل opens on that bahr
  const [on, setOn] = useState(() => (list.find((b) => b.bahr === q) ?? list.find((b) => q && b.all.some((m) => hit(m, b, q))) ?? list[0]).bahr);
  const [open, setOpen] = useState(() => new Set([on]));
  const toggle = (bahr: string) => {
    const next = new Set(open);
    if (!next.delete(bahr)) next.add(bahr);
    setOpen(next);
  };

  // going to a bahr from the chart: open its row, then bring it up once it is on the page
  const rows = useRef<HTMLDivElement>(null);
  const [goal, setGoal] = useState<{ bahr: string } | null>(null);
  const show = (bahr: string) => {
    setOn(bahr);
    setOpen(new Set([bahr]));
    if (q || onlyGhalib) setParams({}, { replace: true });
    setGoal({ bahr });
  };
  useEffect(() => {
    if (!goal) return;
    const row = rows.current?.querySelector<HTMLElement>(`[data-bahr="${goal.bahr}"]`);
    row?.scrollIntoView({ block: "start", behavior: matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth" });
    row?.querySelector("button")?.focus({ preventScroll: true });
  }, [goal]);

  const found = list
    .map((b) => ({ b, ms: b.all.filter((m) => hit(m, b, q) && (!onlyGhalib || m.ghalib.length > 0)) }))
    .filter((r) => r.ms.length > 0);
  const total = found.reduce((a, r) => a + r.ms.length, 0);

  return (
    <div className="book">
      <Chart list={list} on={on} onPoint={setOn} onOpen={show} />
      <section className="bk-list" aria-labelledby="at-list">
        <div className="bk-in">
          <div className="bk-bar">
            <h2 id="at-list" aria-live="polite">
              {plural(total, "meter")}
              {q || onlyGhalib ? ` in ${plural(found.length, "bahr")}` : ""}
            </h2>
            <div className="bk-tools">
              <input type="search" aria-label="Search meters" placeholder="Name or pattern, =-==" value={params.get("q") ?? ""} onChange={(e) => set("q", e.target.value)} />
              <label className="at-only">
                <input type="checkbox" checked={onlyGhalib} onChange={(e) => set("ghalib", e.target.checked ? "1" : "")} />
                Used by Ghalib
              </label>
            </div>
          </div>
          {!found.length && (
            <p className="bk-none">
              No meter matches.{" "}
              <button className="bk-clear" onClick={() => setParams({}, { replace: true })}>
                Show all
              </button>
            </p>
          )}
          <div className="at-rows" ref={rows}>
            {found.map(({ b, ms }) => {
              const isOpen = q ? true : open.has(b.bahr);
              return (
                <div key={b.bahr} data-bahr={b.bahr} className="at-bahr">
                  <h3>
                    <button aria-expanded={isOpen} disabled={!!q} onClick={() => toggle(b.bahr)}>
                      <span className="at-name">
                        {b.roman} {b.gloss && <small>{b.gloss}</small>}
                      </span>
                      <Beats code={b.lead.pattern} />
                      <span>{plural(ms.length, "meter")}</span>
                      <Urdu>{b.bahr}</Urdu>
                    </button>
                  </h3>
                  {isOpen && (
                    <ul>
                      {ms.map((m) => (
                        <li key={m.id}>
                          <Link to={`/bahr/${m.id}`}>
                            <span>{m.roman}</span>
                            <Beats code={m.pattern} />
                            <span>{m.ghalib.length > 0 && `Ghalib, ${plural(m.ghalib.length, "ghazal")}`}</span>
                            <Urdu>{m.feet.map((f) => f.name).join(" ")}</Urdu>
                          </Link>
                        </li>
                      ))}
                    </ul>
                  )}
                </div>
              );
            })}
          </div>
          <p className="bk-source">
            Read the bars from the right, as the line is read: a long bar is a long syllable, a short bar a short one, and a split bar may be either one long or two
            shorts. <Link to="/learn">Learn how feet are built</Link>, or <Link to="/analysis">see how the bahrs come from Khalil's circles</Link>.
          </p>
        </div>
      </section>
    </div>
  );
}

interface ChartProps {
  list: Bahr[];
  on: string;
  onPoint: (bahr: string) => void;
  onOpen: (bahr: string) => void;
}

/** The whole atlas as a chart, a bar to a meter, with the bahr being pointed at written out over it. */
function Chart({ list, on, onPoint, onOpen }: ChartProps) {
  const bahr = list.find((b) => b.bahr === on) ?? list[0];
  const { lead } = bahr;

  // the first tap writes a bahr out, the next goes to its meters
  const tap = (e: MouseEvent, name: string) => {
    const kind = (e.nativeEvent as unknown as globalThis.PointerEvent).pointerType;
    if (kind && kind !== "mouse" && name !== on) onPoint(name);
    else onOpen(name);
  };
  // on small screens the chart slides sideways: start with the open bahr in view
  const cols = useRef<HTMLDivElement>(null);
  useEffect(() => {
    const c = cols.current!;
    const b = c.querySelector<HTMLElement>(".on")!;
    if (c.scrollWidth > c.clientWidth) c.scrollLeft += b.getBoundingClientRect().left - c.getBoundingClientRect().left - (c.clientWidth - b.offsetWidth) / 2;
  }, []);

  return (
    <section className="bk-top at-top" aria-labelledby="at-title">
      <div className="bk-in">
        <div className="at-head">
          <div>
            <h1 id="at-title">Bahr atlas</h1>
            <p>Each line in the chart is a meter. The bright ones are Ghalib's.</p>
          </div>
          <div className="at-hero">
            <Link to={`/bahr/${lead.id}`} className="at-write" key={bahr.bahr} aria-label={lead.roman}>
              <Feet pattern={lead.pattern} names={lead.feet.map((f) => f.name)} />
            </Link>
            <p className="at-what">
              <b>{bahr.roman}</b>
              {bahr.gloss && <span>{bahr.gloss}</span>}
              {bahr.ghalib_ghazals > 0 && <Link to={`/ghalib?bahr=${encodeURIComponent(bahr.bahr)}`}>Read Ghalib's {plural(bahr.ghalib_ghazals, "ghazal")}</Link>}
            </p>
          </div>
        </div>
        <div className="at-cols" role="group" aria-label="Bahrs" ref={cols}>
          {list.map((b) => {
            const used = b.all.filter((m) => m.ghalib.length > 0).length;
            return (
              <button
                key={b.bahr}
                className={b.bahr === on ? "on" : undefined}
                aria-label={`${b.roman}, ${plural(b.all.length, "meter")}, ${used} used by Ghalib`}
                onPointerEnter={(e) => e.pointerType === "mouse" && onPoint(b.bahr)}
                onFocus={(e) => e.currentTarget.matches(":focus-visible") && onPoint(b.bahr)}
                onClick={(e) => tap(e, b.bahr)}
              >
                {b.all.map((m, i) => (
                  <i key={m.id} className={i >= b.all.length - used ? "used" : undefined} />
                ))}
                <Urdu>{b.bahr}</Urdu>
              </button>
            );
          })}
        </div>
      </div>
    </section>
  );
}
