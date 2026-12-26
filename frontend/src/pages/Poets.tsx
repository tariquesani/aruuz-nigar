import { useMemo, useState, type MouseEvent } from "react";
import { Link } from "react-router-dom";
import { api, poetBase, useLoad } from "../lib/api";
import { PORTRAITS } from "../lib/portraits";
import { pct } from "../lib/prosody";
import type { PoetsList } from "../lib/types";
import { LetteredSher } from "../components/Lettering";
import { Urdu } from "../components/ui";
import "./divan-page.css";
import "./poets.css";

type Poet = PoetsList["poets"][number];

/** a sher for each poet, drawn with kashida; loaded on its own because it is only needed here */
const loadShers = () => import("../lib/poetShers.json").then((m) => m.default);
type Shers = Awaited<ReturnType<typeof loadShers>>;

const born = (p: Poet) => parseInt(p.years, 10) || 0;

/** Every poet in the studio: Ghalib's full divan, and selections of other classical poets. */
export default function Poets() {
  const list = useLoad(api.poets, "poets");
  const shers = useLoad(loadShers, "poet-shers");
  const atlas = useLoad(api.atlas, "atlas");
  const poets = useMemo(() => [...(list.data?.poets ?? [])].sort((a, b) => born(a) - born(b)), [list.data]);
  const roman = (bahr: string) => atlas.data?.families.find((f) => f.bahr === bahr)?.roman.replace(/\s*\(.*\)$/, "") ?? bahr;

  if (list.error || !list.data || !(shers.data || shers.error))
    return (
      <section className="bk-top" aria-busy={!list.error}>
        <div className="bk-in bk-wait">
          {list.error ? (
            <p role="alert">
              The poets did not load. {list.error} <button onClick={list.retry}>Try again</button>
            </p>
          ) : (
            <p>Loading the poets</p>
          )}
        </div>
      </section>
    );

  const lines = poets.reduce((a, p) => a + p.totals.lines, 0);
  const fit = poets.reduce((a, p) => a + p.totals.lines_fit, 0);
  const pictured = poets.filter((p) => PORTRAITS[p.slug]);

  return (
    <div className="book">
      <Gathering poets={pictured} shers={shers.data} />
      <section className="bk-list" aria-label="All the poets">
        <div className="bk-in">
          <div className="po-rows">
            {poets.map((p) => (
              <Link key={p.slug} to={poetBase(p.slug)} className="po-row">
                <span className="po-name">
                  {p.name_en} <small>{p.years}</small>
                </span>
                <span>
                  {p.totals.ghazals} ghazals, {p.totals.shers.toLocaleString()} shers
                  {p.local_only && <small>Under copyright, so kept on this machine</small>}
                </span>
                <span>Mostly in {p.top_bahrs.map((b) => roman(b.bahr)).join(", ")}</span>
                <Urdu>{p.name}</Urdu>
              </Link>
            ))}
          </div>
          <p className="bk-source">
            {pct(fit, lines)}% of these {lines.toLocaleString()} lines scan in their ghazal's bahr. Ghalib's divan is complete, from Urdu Wikisource; the others are
            selections from Rekhta.
          </p>
          <p className="bk-source">
            The pictures are in the public domain, from Wikimedia Commons:{" "}
            {pictured.map((p, i) => (
              <span key={p.slug}>
                {i > 0 && (i === pictured.length - 1 ? " and " : ", ")}
                <a href={`https://commons.wikimedia.org/wiki/File:${PORTRAITS[p.slug].file}`} target="_blank" rel="noreferrer">
                  {PORTRAITS[p.slug].pen}
                </a>{" "}
                ({PORTRAITS[p.slug].about})
              </span>
            ))}
            .
          </p>
        </div>
      </section>
    </div>
  );
}

/** The poets side by side, oldest first, as at a mushaira: the one being pointed at has the floor. */
function Gathering({ poets, shers }: { poets: Poet[]; shers: Shers | null }) {
  const [on, setOn] = useState("ghalib");
  const poet = poets.find((p) => p.slug === on) ?? poets[0];
  if (!poet) return null;
  const sher = shers?.shers.find((s) => s.poet === poet.slug);
  const pen = PORTRAITS[poet.slug].pen;

  // the first tap gives a poet the floor, the next opens their ghazals
  const tap = (e: MouseEvent, slug: string) => {
    const kind = (e.nativeEvent as unknown as globalThis.PointerEvent).pointerType;
    if (kind && kind !== "mouse" && slug !== poet.slug) {
      e.preventDefault();
      setOn(slug);
    }
  };

  return (
    <section className="bk-top po-top" aria-labelledby="po-title">
      <div className="bk-in">
        <div className="po-head">
          <h1 id="po-title">Poets</h1>
          <div className="bk-verse po-verse">
            {shers && sher && (
              <Link to={`${poetBase(poet.slug)}/${sher.n}`} className="bk-sher" key={poet.slug} onPointerEnter={() => api.prefetchGhazal(sher.n, poet.slug)}>
                <span className="sr-only" lang="ur" dir="rtl">
                  {sher.text[0]} {sher.text[1]}
                </span>
                <LetteredSher letters={shers} lines={sher.lines} wide={16200} />
              </Link>
            )}
            <p>
              <Link to={poetBase(poet.slug)}>
                Read {pen}'s {poet.totals.ghazals} ghazals
              </Link>
            </p>
          </div>
        </div>
        <ul className="po-row-of">
          {poets.map((p) => (
            <li key={p.slug} className={p.slug === poet.slug ? "on" : undefined}>
              <Link
                to={poetBase(p.slug)}
                aria-label={`${p.name_en}, ${p.years}`}
                onPointerEnter={(e) => e.pointerType === "mouse" && setOn(p.slug)}
                onFocus={(e) => e.currentTarget.matches(":focus-visible") && setOn(p.slug)}
                onClick={(e) => tap(e, p.slug)}
              >
                <img src={PORTRAITS[p.slug].src} alt="" width={720} height={900} draggable={false} />
                <span>
                  {PORTRAITS[p.slug].pen} <small>{p.years}</small>
                </span>
              </Link>
            </li>
          ))}
        </ul>
      </div>
    </section>
  );
}
