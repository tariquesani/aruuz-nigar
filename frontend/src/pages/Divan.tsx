import { Fragment, memo, useEffect, useMemo, useState, type CSSProperties, type MouseEvent, type PointerEvent } from "react";
import { Link, useNavigate, useParams, useSearchParams } from "react-router-dom";
import { api, poetBase, useLoad } from "../lib/api";
import { pct } from "../lib/prosody";
import type { DivanIndex, GhazalSummary } from "../lib/types";
import { LetteredSher, loadLetters, type Letters } from "../components/Lettering";
import { Urdu } from "../components/ui";
import "./divan-page.css";

type Sort = "number" | "fit" | "length";
const STEP = 48;

/** the ghazal a divan opens at, when the reader has not picked one: سب کہاں؟ کچھ لالہ و گل میں */
const OPENS_AT = 130;

function matches(g: GhazalSummary, q: string): boolean {
  if (!q) return true;
  const hay = [g.matla[0], g.matla[1], g.meter_name ?? "", g.meter_roman ?? "", g.rhyme?.radeef ?? "", String(g.number)].join(" ");
  return hay.toLowerCase().includes(q.toLowerCase());
}

const plural = (n: number, one: string) => `${n.toLocaleString()} ${one}${n === 1 ? "" : "s"}`;

export default function Divan() {
  const slug = useParams().poet;
  const poet = slug && slug !== "ghalib" ? slug : undefined;
  const divan = useLoad(() => api.divan(poet), `divan:${poet ?? "ghalib"}`);
  if (divan.error || !divan.data)
    return (
      <section className="bk-top" aria-busy={!divan.error}>
        <div className="bk-in bk-wait">
          {divan.error ? (
            <p role="alert">
              The ghazals did not load. {divan.error} <button onClick={divan.retry}>Try again</button>
            </p>
          ) : (
            <p>Loading the ghazals</p>
          )}
        </div>
      </section>
    );
  // a fresh book for each poet, so nothing picked in one carries into the next
  return <Book key={poet ?? "ghalib"} divan={divan.data} poet={poet} />;
}

function Book({ divan, poet }: { divan: DivanIndex; poet?: string }) {
  const [params, setParams] = useSearchParams();
  const q = params.get("q") ?? "";
  const bahr = params.get("bahr") ?? "";
  const section = params.get("radeef") ?? "";
  const [sort, setSort] = useState<Sort>("number");
  const [limit, setLimit] = useState(STEP);
  const atlas = useLoad(api.atlas, "atlas");
  const rows = divan.ghazals;

  const set = (k: string, v: string) => {
    const p = new URLSearchParams(params);
    if (v) p.set(k, v);
    else p.delete(k);
    setParams(p, { replace: true });
    setLimit(STEP);
  };

  const bahrs = useMemo(() => {
    const m = new Map<string, number>();
    for (const g of rows) if (g.bahr) m.set(g.bahr, (m.get(g.bahr) ?? 0) + 1);
    return [...m.entries()]
      .sort((a, b) => b[1] - a[1])
      .map(([name, n]) => {
        // the atlas adds a gloss in brackets to two of the names
        const roman = atlas.data?.families.find((f) => f.bahr === name)?.roman.replace(/\s*\(.*\)$/, "");
        return { name, n, roman };
      });
  }, [rows, atlas.data]);
  const sections = useMemo(() => [...new Set(rows.map((g) => g.radeef_section).filter(Boolean))], [rows]);

  /** what the filters leave, in the divan's own order */
  const found = useMemo(
    () => rows.filter((g) => (!bahr || g.bahr === bahr) && (!section || g.radeef_section === section) && matches(g, q)),
    [rows, bahr, section, q],
  );
  const listed = useMemo(() => {
    if (sort === "fit") return [...found].sort((a, b) => a.lines_fit / a.num_lines - b.lines_fit / b.num_lines);
    if (sort === "length") return [...found].sort((a, b) => b.num_shers - a.num_shers);
    return found;
  }, [found, sort]);

  const picked = bahrs.find((b) => b.name === bahr);

  return (
    <div className="book">
      <section className="bk-top" aria-labelledby="bk-title">
        <div className="bk-in">
          <Leaf
            divan={divan}
            poet={poet}
            found={found}
            /* waits for the English names, so the row does not change under the pointer */
            bahrs={atlas.data || atlas.error ? bahrs : []}
            bahr={bahr}
            onBahr={(b) => set("bahr", b)}
          />
        </div>
      </section>

      <section className="bk-list" aria-labelledby="bk-found">
        <div className="bk-in">
          <div className="bk-bar">
            <h2 id="bk-found" aria-live="polite">
              {plural(found.length, "ghazal")}
              {picked && ` in ${picked.roman ?? picked.name}`}
            </h2>
            <div className="bk-tools">
              {(q || bahr || section) && (
                <button className="bk-clear" onClick={() => setParams({}, { replace: true })}>
                  Clear filters
                </button>
              )}
              <input type="search" placeholder="Word, radeef or number" aria-label="Search the ghazals" value={q} onChange={(e) => set("q", e.target.value)} />
              {sections.length > 1 && (
                <select value={section} onChange={(e) => set("radeef", e.target.value)} aria-label="Radeef section">
                  <option value="">Every radeef</option>
                  {sections.map((s) => (
                    <option key={s} value={s}>
                      {s}
                    </option>
                  ))}
                </select>
              )}
              <select value={sort} onChange={(e) => setSort(e.target.value as Sort)} aria-label="Order">
                <option value="number">In order</option>
                <option value="fit">Least fitting first</option>
                <option value="length">Longest first</option>
              </select>
            </div>
          </div>
          {found.length === 0 ? (
            <p className="bk-none">No ghazal matches. Try another word, or clear the filters.</p>
          ) : (
            <Rows list={listed} limit={limit} poet={poet} grouped={sort === "number" && sections.length > 1} />
          )}
          {listed.length > limit && (
            <button className="bk-more" onClick={() => setLimit((l) => l + STEP)}>
              Show {Math.min(STEP, listed.length - limit)} more
            </button>
          )}
          <p className="bk-source">
            {pct(divan.totals.lines_fit, divan.totals.lines)}% of the lines in these {plural(divan.totals.shers, "sher")} scan in their ghazal's bahr. The text is{" "}
            {poet ? "a selection from " : "from "}
            <a href={divan.source.url} target="_blank" rel="noreferrer">
              {poet ? "Rekhta" : "Urdu Wikisource"}
            </a>
            .{divan.stale && " This index is older than the scansion engine, so some counts may be out of date."}
          </p>
        </div>
      </section>
    </div>
  );
}

interface LeafProps {
  divan: DivanIndex;
  poet?: string;
  found: GhazalSummary[];
  bahrs: { name: string; n: number; roman?: string }[];
  bahr: string;
  onBahr: (name: string) => void;
}

/**
 * The open leaf: a sher, and under it the whole divan as one line read from the right, a stroke for each
 * ghazal, taller the more shers it has. Moving along the line turns the sher, and pointing at a bahr lights its ghazals.
 */
function Leaf({ divan, poet, found, bahrs, bahr, onBahr }: LeafProps) {
  const rows = divan.ghazals;
  const go = useNavigate();
  const letters = useLoad<Letters | null>(() => (poet ? Promise.resolve(null) : loadLetters()), poet ? "no-letters" : "lettering");
  const [at, setAt] = useState(() => (poet ? 0 : rows.findIndex((g) => g.number === OPENS_AT)));

  const [peek, setPeek] = useState("");
  const lit = useMemo(() => {
    const on = new Set(found.map((g) => g.number));
    return rows.flatMap((g, i) => (on.has(g.number) ? [i] : []));
  }, [rows, found]);
  /** the nearest ghazal the filters leave */
  const near = (i: number) => lit.reduce((best, k) => (Math.abs(k - i) < Math.abs(best - i) ? k : best), lit[0] ?? i);
  const now = near(at);
  const g = rows[now];

  // the picked ghazal follows the filters, so clearing them does not jump back
  useEffect(() => setAt(now), [now]);

  const step = (value: number) => {
    // a key press lands on the next ghazal that is lit, in the direction it was going
    const ahead = value > now ? lit.find((k) => k >= value) : [...lit].reverse().find((k) => k <= value);
    if (ahead !== undefined) setAt(ahead);
  };
  const point = (e: PointerEvent<HTMLInputElement>) => {
    if (e.pointerType !== "mouse") return;
    const box = e.currentTarget.getBoundingClientRect();
    const along = (box.right - THUMB / 2 - e.clientX) / (box.width - THUMB);
    setAt(near(Math.round(Math.min(1, Math.max(0, along)) * (rows.length - 1))));
  };

  const last = rows.length - 1;
  const tall = useMemo(() => Math.max(...rows.map((r) => r.num_shers)), [rows]);
  const stroke = (i: number) => `M${last - i} ${tall}V${tall - rows[i].num_shers}`;
  const strokes = useMemo(() => {
    const on = new Set(peek ? rows.flatMap((g, i) => (g.bahr === peek ? [i] : [])) : lit);
    let [bright, dim] = ["", ""];
    rows.forEach((_, i) => (on.has(i) ? (bright += stroke(i)) : (dim += stroke(i))));
    return { bright, dim };
  }, [rows, lit, peek]);

  const open = `${poetBase(poet)}/${g.number}`;
  const prefetch = () => api.prefetchGhazal(g.number, poet);
  const lines = letters.data?.shers.find((s) => s.n === g.number)?.lines;

  return (
    <>
      <h1 id="bk-title">
        {poet ? divan.poet?.name_en : "Dīwān-e-Ghālib"}
        {poet && divan.poet?.years && <small>{divan.poet.years}</small>}
      </h1>
      <div className="bk-verse">
        {(letters.data !== null || letters.error || poet) && (
          <Link to={open} className="bk-sher" key={g.number} onPointerEnter={prefetch} onFocus={prefetch}>
            {letters.data && lines ? (
              <>
                <span className="sr-only" lang="ur" dir="rtl">
                  {g.matla[0]} {g.matla[1]}
                </span>
                <LetteredSher letters={letters.data} lines={lines} />
              </>
            ) : (
              <span className="bk-plain" lang="ur" dir="rtl">
                <span>{g.matla[0]}</span>
                <span>{g.matla[1]}</span>
              </span>
            )}
          </Link>
        )}
        <p>
          <Link to={open} onPointerEnter={prefetch} onFocus={prefetch}>
            Read ghazal {g.number}
          </Link>
        </p>
      </div>
      <div className="bk-line" style={{ "--thumb": `${THUMB}px` } as CSSProperties}>
        <svg viewBox={`0 0 ${last} ${tall}`} preserveAspectRatio="none" aria-hidden="true" focusable="false">
          <path d={strokes.dim} className="off" />
          <path d={strokes.bright} />
          <path d={stroke(now)} className="now" />
        </svg>
        <input
          type="range"
          dir="rtl"
          min={0}
          max={last}
          value={now}
          aria-label="Ghazals in order"
          aria-valuetext={`Ghazal ${g.number}, ${plural(g.num_shers, "sher")}`}
          onChange={(e) => step(Number(e.target.value))}
          onPointerMove={point}
          onClick={(e: MouseEvent<HTMLInputElement>) => (e.nativeEvent as unknown as globalThis.PointerEvent).pointerType === "mouse" && go(open)}
        />
      </div>
      <div className="bk-bahrs" role="group" aria-label="Bahr" onPointerLeave={() => setPeek("")}>
        <button aria-pressed={!bahr} onClick={() => onBahr("")}>
          All
        </button>
        {bahrs.map((b) => (
          <button
            key={b.name}
            className={b.name === g.bahr ? "of-sher" : undefined}
            aria-pressed={bahr === b.name}
            aria-label={`${b.roman ?? b.name}, ${plural(b.n, "ghazal")}`}
            onClick={() => onBahr(bahr === b.name ? "" : b.name)}
            onPointerEnter={(e) => e.pointerType === "mouse" && setPeek(b.name)}
            onPointerLeave={() => setPeek("")}
          >
            {b.roman ?? <Urdu>{b.name}</Urdu>}
          </button>
        ))}
      </div>
    </>
  );
}

/** the slider's thumb, in px; the strokes are inset by half of it so the two line up */
const THUMB = 14;

interface RowsProps {
  list: GhazalSummary[];
  limit: number;
  poet?: string;
  /** under a heading for each radeef section, which is how a divan is ordered */
  grouped: boolean;
}

/** Set as a printed divan sets them: the sher's two lines side by side, the first on the right. */
const Rows = memo(function Rows({ list, limit, poet, grouped }: RowsProps) {
  const base = poetBase(poet);
  const counts = useMemo(() => {
    const m = new Map<string, number>();
    for (const g of list) m.set(g.radeef_section, (m.get(g.radeef_section) ?? 0) + 1);
    return m;
  }, [list]);
  return (
    <div className="bk-rows">
      {list.slice(0, limit).map((g, i, all) => (
        <Fragment key={g.number}>
          {grouped && g.radeef_section !== all[i - 1]?.radeef_section && (
            <h3>
              <span>{plural(counts.get(g.radeef_section) ?? 0, "ghazal")}</span>
              <Urdu>{g.radeef_section}</Urdu>
            </h3>
          )}
          <Link to={`${base}/${g.number}`} className="bk-row" onPointerEnter={() => api.prefetchGhazal(g.number, poet)}>
            <b>{g.number}</b>
            <span className="bk-meta">
              {g.meter_roman ?? "No bahr found"}
              <small>
                {plural(g.num_shers, "sher")}, {g.lines_fit === g.num_lines ? "every line fits" : `${g.lines_fit} of ${g.num_lines} lines fit`}
              </small>
            </span>
            <span className="bk-misras" lang="ur" dir="rtl">
              <span>{g.matla[0]}</span>
              <span>{g.matla[1]}</span>
            </span>
          </Link>
        </Fragment>
      ))}
    </div>
  );
});
