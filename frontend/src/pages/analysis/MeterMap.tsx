import { useLayoutEffect, useMemo, useRef, useState, type KeyboardEvent, type MouseEvent } from "react";
import { Link, useNavigate } from "react-router-dom";
import { Feet } from "../../components/Beats";
import { Urdu } from "../../components/ui";
import type { Atlas } from "../../lib/types";
import { MeterRows, plural, romanOf, type TabProps } from "./parts";

interface Dot {
  id: string;
  /** lane, from the right edge of its bahr's column */
  x: number;
  bahr: string;
  /** syllables */
  y: number;
}

/**
 * One column for each bahr, longer meters higher. Meters joined by a change stay side by side:
 * a joined group takes the first lanes of its column that are free over the group's whole height.
 */
function lay({ graph: { nodes, edges } }: Atlas) {
  const near = new Map(nodes.map((n) => [n.id, [] as string[]]));
  for (const e of edges) {
    near.get(e.source)?.push(e.target);
    near.get(e.target)?.push(e.source);
  }
  const node = new Map(nodes.map((n) => [n.id, n]));
  const size = new Map<string, number>();
  for (const n of nodes) size.set(n.bahr, (size.get(n.bahr) ?? 0) + 1);
  const order = [...size.keys()].sort((a, b) => size.get(b)! - size.get(a)!);
  // two pairs of bahrs meet through taskin: keep each pair together
  for (const [a, b] of [
    ["ہزج", "وافر"],
    ["رجز", "کامل"],
  ]) {
    if (!size.has(a) || !size.has(b)) continue;
    order.splice(order.indexOf(b), 1);
    order.splice(order.indexOf(a) + 1, 0, b);
  }

  const dots = new Map<string, Dot>();
  const bahrs: { bahr: string; lanes: number }[] = [];
  for (const bahr of order) {
    const left = new Set(nodes.filter((n) => n.bahr === bahr).map((n) => n.id));
    const groups: string[][] = [];
    while (left.size) {
      const group: string[] = [];
      const queue = [[...left][0]];
      while (queue.length) {
        const id = queue.shift()!;
        if (!left.delete(id)) continue;
        group.push(id);
        queue.push(...near.get(id)!.filter((x) => left.has(x)));
      }
      groups.push(group);
    }
    const taken = new Set<string>();
    let lanes = 0;
    for (const group of groups.sort((a, b) => b.length - a.length)) {
      const rows = new Map<number, string[]>();
      for (const id of group) rows.set(node.get(id)!.syllables, [...(rows.get(node.get(id)!.syllables) ?? []), id]);
      const ys = [...rows.keys()];
      const wide = Math.max(...[...rows.values()].map((r) => r.length));
      const cells: string[] = [];
      let lane = 0;
      for (; ; lane++) {
        cells.length = 0;
        for (let y = Math.min(...ys); y <= Math.max(...ys); y++) for (let x = lane; x < lane + wide; x++) cells.push(`${x}:${y}`);
        if (!cells.some((c) => taken.has(c))) break;
      }
      cells.forEach((c) => taken.add(c));
      lanes = Math.max(lanes, lane + wide);
      for (const [y, ids] of rows) ids.forEach((id, i) => dots.set(id, { id, bahr, y, x: lane + i + (wide - ids.length) / 2 }));
    }
    bahrs.push({ bahr, lanes });
  }
  // only the lengths that occur, one row each: a few meters are twice as long as the rest
  const rows = [...new Set([...dots.values()].map((d) => d.y))].sort((a, b) => b - a);
  return { near, dots, bahrs, rows };
}

/** Columns as wide as their dots need, never narrower than a name; from the right. */
function columns(bahrs: { bahr: string; lanes: number }[], width: number) {
  const name = Math.min(58, (width / bahrs.length) * 0.84);
  const need = (lane: number) => bahrs.reduce((a, b) => a + Math.max(name, b.lanes * lane), 0);
  let lane = 8;
  while (lane < 26 && need(lane + 0.25) < width - bahrs.length * 5) lane += 0.25;
  const gap = (width - need(lane)) / bahrs.length;
  const middle = new Map<string, { x: number; lanes: number }>();
  let right = width;
  for (const b of bahrs) {
    const w = Math.max(name, b.lanes * lane) + gap;
    middle.set(b.bahr, { x: right - w / 2, lanes: b.lanes });
    right -= w;
  }
  return { lane, middle };
}

const NAMES = 46;

/** The meters as a network: a line joins two that are one change apart. */
export function MeterMap({ head, atlas, labelledby }: TabProps) {
  const nav = useNavigate();
  const map = useMemo(() => lay(atlas), [atlas]);
  const meters = useMemo(() => new Map(atlas.meters.map((m) => [m.id, m])), [atlas]);
  const [at, setAt] = useState(() => [...atlas.graph.nodes].sort((a, b) => b.ghalib - a.ghalib)[0].id);
  const box = useRef<HTMLDivElement>(null);
  const touch = useRef(false);
  const [{ w, h }, setBox] = useState({ w: 0, h: 0 });
  useLayoutEffect(() => {
    const el = box.current!;
    const ro = new ResizeObserver(() => setBox({ w: el.clientWidth, h: el.clientHeight }));
    ro.observe(el);
    return () => ro.disconnect();
  }, []);

  const m = meters.get(at)!;
  const near = map.near.get(at)!;
  // below this the names of the smallest bahrs would touch, and the chart slides sideways instead
  const width = Math.max(w, 1110);
  const { lane, middle } = useMemo(() => columns(map.bahrs, width), [map, width]);
  const X = (d: Dot) => middle.get(d.bahr)!.x + (middle.get(d.bahr)!.lanes / 2 - d.x - 0.5) * lane;
  const row = (h - NAMES - 20) / (map.rows.length - 1);
  const Y = (y: number) => 10 + map.rows.indexOf(y) * row;
  const size = (id: string) => (meters.get(id)!.ghalib.length ? 4 + Math.min(4.5, Math.sqrt(meters.get(id)!.ghalib.length) * 0.75) : 3.25) * Math.min(1, row / 16, lane / 15);

  // a narrow screen starts with the chosen meter in view
  const seen = w > 0;
  useLayoutEffect(() => {
    if (seen && box.current) box.current.scrollLeft = X(map.dots.get(at)!) - box.current.clientWidth / 2;
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [seen]);

  const onKey = (e: KeyboardEvent) => {
    const dir = { ArrowLeft: [-1, 0], ArrowRight: [1, 0], ArrowUp: [0, -1], ArrowDown: [0, 1] }[e.key];
    if (!dir) return;
    e.preventDefault();
    const a = map.dots.get(at)!;
    let best: Dot | null = null;
    let least = Infinity;
    for (const d of map.dots.values()) {
      const [dx, dy] = [X(d) - X(a), Y(d.y) - Y(a.y)];
      const along = dx * dir[0] + dy * dir[1];
      const off = Math.abs(dx * dir[1]) + Math.abs(dy * dir[0]);
      if (along > 1 && along + 3 * off < least) [best, least] = [d, along + 3 * off];
    }
    if (best) {
      setAt(best.id);
      document.getElementById(`an-dot-${best.id}`)?.focus();
    }
  };
  // a finger first picks a meter, then opens it
  const onClick = (e: MouseEvent, id: string) => {
    if (e.metaKey || e.ctrlKey || e.shiftKey) return;
    e.preventDefault();
    if (touch.current && id !== at) setAt(id);
    else nav(`/bahr/${id}`);
  };

  const steps = atlas.graph.edges
    .filter((e) => e.source === at || e.target === at)
    .map((e) => {
      const x = meters.get(e.source === at ? e.target : e.source)!;
      return { m: x, moved: (i: number) => (e.kind === "zihaf" ? i === e.position : x.feet[i]?.code !== m.feet[i]?.code) };
    });

  return (
    <div className="book">
      <section className="bk-top">
        <div className="bk-in">
          {head}
          <div id="an-panel" role="tabpanel" aria-labelledby={labelledby} className="an-panel">
            <div className="at-head an-hero an-now">
              <div>
                <p>Each dot is a meter, longer ones higher. The bright ones are Ghalib's. Rubāʿī, Hindi and Zamzama meters are not on it.</p>
              </div>
              <div className="at-hero">
                <Link to={`/bahr/${at}`} className="an-feet" aria-label={m.roman}>
                  <Feet pattern={m.pattern} names={m.feet.map((f) => f.name)} />
                </Link>
                <p className="an-say" aria-live="polite">
                  <Link to={`/bahr/${at}`}>{m.roman}</Link>
                  <span>
                    {plural(m.syllables ?? 0, "syllable")}
                    {m.ghalib.length > 0 && `, ${plural(m.ghalib.length, "ghazal")} by Ghalib`}
                  </span>
                </p>
              </div>
            </div>
            <div className="an-map">
              <svg className="an-axis" width={30} height={h} aria-hidden="true">
                {map.rows.map((y, i) => (row > 13.5 || i % 2 === 0) && <text key={y} y={Y(y) + 5}>{y}</text>)}
              </svg>
              <div className="an-scroll" ref={box}>
              {w > 0 && (
                <svg width={width} height={h} role="group" aria-label="Meters by bahr and number of syllables; the arrow keys move between them" onKeyDown={onKey}>
                  {map.rows.map((y) => (
                    <line key={y} className="an-row" x1={0} x2={width} y1={Y(y)} y2={Y(y)} />
                  ))}
                  {map.bahrs.map((b) => (
                    <text key={b.bahr} className={`an-name ${b.bahr === m.bahr ? "on" : ""}`} x={middle.get(b.bahr)!.x} y={h - 14} textAnchor="middle">
                      {b.bahr}
                    </text>
                  ))}
                  {atlas.graph.edges.map((e, i) => {
                    const [a, b] = [map.dots.get(e.source)!, map.dots.get(e.target)!];
                    return <line key={i} className={`an-link ${e.kind} ${e.source === at || e.target === at ? "on" : ""}`} x1={X(a)} y1={Y(a.y)} x2={X(b)} y2={Y(b.y)} />;
                  })}
                  {[...map.dots.values()].map((d) => {
                    const x = meters.get(d.id)!;
                    return (
                      <a
                        key={d.id}
                        id={`an-dot-${d.id}`}
                        href={`/bahr/${d.id}`}
                        className={`an-dot ${d.id === at ? "on" : near.includes(d.id) ? "near" : ""} ${x.ghalib.length ? "used" : ""}`}
                        tabIndex={d.id === at ? 0 : -1}
                        aria-label={`${x.roman}, ${plural(x.syllables ?? 0, "syllable")}`}
                        onPointerDown={(e) => (touch.current = e.pointerType !== "mouse")}
                        onPointerEnter={(e) => e.pointerType === "mouse" && setAt(d.id)}
                        onKeyDown={() => (touch.current = false)}
                        onClick={(e) => onClick(e, d.id)}
                      >
                        <circle className="hit" cx={X(d)} cy={Y(d.y)} r={Math.max(size(d.id) + 3.5, 8.5)} />
                        <circle className="dot" cx={X(d)} cy={Y(d.y)} r={size(d.id)} />
                      </a>
                    );
                  })}
                </svg>
              )}
              </div>
            </div>
            <p className="an-key">
              <span>
                <i /> one foot changed by a zihaf
              </span>
              <span>
                <i className="dash" /> two shorts merged into a long (taskīn), which poets mix freely
              </span>
            </p>
          </div>
        </div>
      </section>
      <section className="bk-list" aria-label="Neighbours">
        <div className="bk-in">
          <h2 className="mt-h2">{steps.length ? `One step from ${m.roman}` : `Nothing is one step from ${m.roman}`}</h2>
          {steps.length ? (
            <MeterRows key={at} meters={steps} />
          ) : (
            <p className="bk-none">
              <Link to={`/bahr?q=${encodeURIComponent(m.bahr)}`}>
                See all the {romanOf(atlas, m.bahr)} meters <Urdu>{m.bahr}</Urdu>
              </Link>
            </p>
          )}
        </div>
      </section>
    </div>
  );
}
