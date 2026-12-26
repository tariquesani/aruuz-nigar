import { useEffect, useMemo, useRef, useState, type CSSProperties, type PointerEvent } from "react";
import { Link } from "react-router-dom";
import { api, useLoad } from "../lib/api";
import { pct } from "../lib/prosody";
import type { Atlas, DivanIndex, GhazalSummary } from "../lib/types";
import "./divan.css";

/**
 * Ghalib's bahrs as six pages of the divan, side by side. The one being pointed at opens to a sher in
 * that bahr, the rest fold to a name and a count. The line under the sher turns through its ghazals.
 */
interface Bahr {
  name: string;
  roman: string;
  meaning: string;
  ghazals: GhazalSummary[];
  shers: number;
  fit: number;
  top: { roman: string; n: number } | null;
}

/** the ghazal each page opens at: the best known in its bahr, as the data files them */
const OPENS_AT: Record<string, number> = { رمل: 95, مضارع: 264, ہزج: 239, مجتث: 210, وافر: 23, خفیف: 193 };
const PAGES = 6;

const sum = (list: GhazalSummary[], of: (g: GhazalSummary) => number) => list.reduce((a, g) => a + of(g), 0);

function gather(divan: DivanIndex, atlas: Atlas | null): Bahr[] {
  const by = new Map<string, GhazalSummary[]>();
  for (const g of divan.ghazals) by.set(g.bahr, [...(by.get(g.bahr) ?? []), g]);
  return [...by.entries()]
    .sort((a, b) => b[1].length - a[1].length)
    .map(([name, ghazals]) => {
      const family = atlas?.families.find((f) => f.bahr === name);
      const meters = new Map<string, number>();
      for (const g of ghazals) if (g.meter_roman) meters.set(g.meter_roman, (meters.get(g.meter_roman) ?? 0) + 1);
      const top = [...meters.entries()].sort((a, b) => b[1] - a[1])[0];
      return {
        name,
        // the atlas adds a gloss in brackets to two of the names
        roman: (family?.roman ?? "").replace(/\s*\(.*\)$/, ""),
        meaning: family?.meaning ?? "",
        ghazals,
        shers: sum(ghazals, (g) => g.num_shers),
        fit: pct(sum(ghazals, (g) => g.lines_fit), sum(ghazals, (g) => g.num_lines)),
        top: top ? { roman: top[0], n: top[1] } : null,
      };
    });
}

const plural = (n: number, one: string) => `${n} ${one}${n === 1 ? "" : "s"}`;
const to = (b: Bahr) => `/ghalib?bahr=${encodeURIComponent(b.name)}`;

export function Divan() {
  const divan = useLoad(api.divan, "divan");
  const atlas = useLoad(api.atlas, "atlas");
  const list = useRef<HTMLUListElement>(null);
  // every page is folded until the section is on screen, then the first one opens
  const [open, setOpen] = useState(-1);
  const [turned, setTurned] = useState<Record<string, number>>({});

  const bahrs = useMemo(() => (divan.data ? gather(divan.data, atlas.data) : []), [divan.data, atlas.data]);
  const pages = bahrs.slice(0, PAGES);
  const rest = bahrs.slice(PAGES);
  const ready = pages.length > 0;

  useEffect(() => {
    if (!ready || !list.current) return;
    const seen = new IntersectionObserver(
      ([e]) => {
        if (!e.isIntersecting) return;
        setOpen((now) => (now < 0 ? 0 : now));
        seen.disconnect();
      },
      { rootMargin: "0px 0px -35% 0px" },
    );
    seen.observe(list.current);
    return () => seen.disconnect();
  }, [ready]);

  return (
    <section className="divan" aria-labelledby="divan-title">
      <div className="dv-in">
        <h2 id="divan-title">Ghalib's favourite bahrs, one sher at a time.</h2>
        {divan.error && (
          <p className="dv-rest" role="alert">
            The divan did not load. {divan.error} <button onClick={divan.retry}>Try again</button>
          </p>
        )}
        {!divan.error && (
          <ul className="dv-pages" ref={list} style={{ "--n": PAGES } as CSSProperties}>
            {pages.map((b, i) => (
              <Page
                key={b.name}
                bahr={b}
                on={i === open}
                at={turned[b.name] ?? Math.max(0, b.ghazals.findIndex((g) => g.number === OPENS_AT[b.name]))}
                onOpen={() => setOpen(i)}
                onTurn={(n) => setTurned((t) => (t[b.name] === n ? t : { ...t, [b.name]: n }))}
              />
            ))}
          </ul>
        )}
        {/* waits for the English names: Chrome keeps the brackets reversed if Urdu ones were there first */}
        {rest.length > 0 && (atlas.data || atlas.error) && (
          <p className="dv-rest">
            The divan's other ghazals are in{" "}
            {rest.map((b, i) => (
              <span key={b.name}>
                {i > 0 && (i === rest.length - 1 ? " and " : ", ")}
                <Link to={to(b)}>{b.roman || b.name}</Link> ({b.ghazals.length})
              </span>
            ))}
            .
          </p>
        )}
      </div>
    </section>
  );
}

interface PageProps {
  bahr: Bahr;
  on: boolean;
  at: number;
  onOpen: () => void;
  onTurn: (at: number) => void;
}

function Page({ bahr, on, at, onOpen, onTurn }: PageProps) {
  const all = bahr.ghazals;
  const ghazal = all[at];
  const name = bahr.roman || bahr.name;
  // a mouse turns the pages just by moving along the line; touch and keys use it as a slider
  const turn = (e: PointerEvent<HTMLInputElement>) => {
    if (e.pointerType !== "mouse") return;
    const box = e.currentTarget.getBoundingClientRect();
    const along = Math.min(1, Math.max(0, (box.right - e.clientX) / box.width));
    onTurn(Math.min(all.length - 1, Math.floor(along * all.length)));
  };
  return (
    <li className={on ? "on" : ""} onPointerEnter={(e) => e.pointerType === "mouse" && onOpen()}>
      <button className="dv-tab" aria-expanded={on} onClick={onOpen} onFocus={(e) => e.currentTarget.matches(":focus-visible") && onOpen()}>
        <span className="dv-count">{all.length}</span>
        <b lang="ur" dir="rtl">
          {bahr.name}
        </b>
        <span className="dv-roman">{name}</span>
      </button>
      <div className="dv-page">
        <div>
          <h3>
            {name}
            {bahr.roman && (
              <span lang="ur" dir="rtl">
                {bahr.name}
              </span>
            )}
          </h3>
          <p className="dv-about">
            {bahr.meaning && `${bahr.meaning.replace(/\.?$/, ".")} `}
            {plural(bahr.shers, "sher")}
            {bahr.top && `, most often in ${bahr.top.roman} (${bahr.top.n})`}. {bahr.fit}% of its lines fit.{" "}
            <Link to={to(bahr)}>All {all.length} ghazals</Link>
          </p>
        </div>
        <Link to={`/ghalib/${ghazal.number}`} className="dv-sher" key={ghazal.number} lang="ur" dir="rtl">
          <span>{ghazal.matla[0]}</span>
          <span>{ghazal.matla[1]}</span>
        </Link>
        <div className="dv-turn">
          <p>
            <Link to={`/ghalib/${ghazal.number}`}>Read ghazal {ghazal.number}</Link>
            <span>
              {at + 1} of {all.length}
            </span>
          </p>
          <input
            type="range"
            dir="rtl"
            min={0}
            max={all.length - 1}
            value={at}
            aria-label={`Ghazals in ${name}`}
            aria-valuetext={`Ghazal ${ghazal.number}, ${at + 1} of ${all.length}`}
            onChange={(e) => onTurn(Number(e.target.value))}
            onPointerMove={turn}
          />
        </div>
      </div>
    </li>
  );
}
