import { useState } from "react";
import { Link, useParams } from "react-router-dom";
import { api, useLoad } from "../lib/api";
import type { Atlas, DivanIndex, Meter } from "../lib/types";
import { Beats, Feet } from "../components/Beats";
import { LetteredSher, loadLetters } from "../components/Lettering";
import { Urdu } from "../components/ui";
import "./divan-page.css";
import "./atlas.css";
import "./single.css";

const FIRST = 10;
const plural = (n: number, one: string) => `${n} ${one}${n === 1 ? "" : "s"}`;

/** One meter: how its feet are made, the ghazals in it, and the meters next to it. */
export default function MeterPage() {
  const id = useParams().id ?? "";
  const atlas = useLoad(api.atlas, "atlas");
  const divan = useLoad(() => api.divan(), "divan");
  const m = atlas.data?.meters.find((x) => x.id === id);

  if (!atlas.data || !m)
    return (
      <section className="bk-top" aria-busy={!atlas.error && !atlas.data}>
        <div className="bk-in bk-wait">
          {atlas.error ? (
            <p role="alert">
              The meter did not load. {atlas.error} <button onClick={atlas.retry}>Try again</button>
            </p>
          ) : atlas.data ? (
            <p>
              There is no meter here. <Link to="/bahr">Go to the bahr atlas</Link>
            </p>
          ) : (
            <p>Loading the meter</p>
          )}
        </div>
      </section>
    );
  // a new meter starts afresh, with its list of ghazals folded
  return <Sheet key={m.id} m={m} atlas={atlas.data} divan={divan.data} />;
}

/** "ḥadhf: drop the final cord"; a zihaf the data explains only by its result is already in the picture */
function notes(m: Meter) {
  const seen = new Map<string, string>();
  for (const d of m.derivation) {
    const [say] = (d.what ?? "").split(":");
    if (d.zihaf_roman && d.zihaf !== "سالم" && /[a-z]/.test(say)) seen.set(d.zihaf_roman, say.replace(/\s*\(\w+\)$/, ""));
  }
  return [...seen];
}

type Near = { m: Meter; foot?: number; mixes?: boolean };

/** variants poets mix in, then meters with one foot changed; failing both, the rest of the bahr, at the same length if it can be */
function nearby(m: Meter, { meters, graph, families }: Atlas) {
  const byId = new Map(meters.map((x) => [x.id, x]));
  const out = new Map<string, Near>();
  for (const name of m.variants) {
    const v = meters.find((x) => x.name === name && x.id !== m.id);
    if (v) out.set(v.id, { m: v, mixes: true });
  }
  for (const e of graph.edges) {
    if (e.kind !== "zihaf" || (e.source !== m.id && e.target !== m.id)) continue;
    const other = byId.get(e.source === m.id ? e.target : e.source);
    if (other && !out.has(other.id)) out.set(other.id, { m: other, foot: e.position });
  }
  if (out.size) return [...out.values()];
  const kin = (families.find((f) => f.bahr === m.bahr)?.meters ?? []).flatMap((id) => (id !== m.id && byId.get(id)) || []);
  const same = kin.filter((x) => x.feet.length === m.feet.length);
  return (same.length ? same : kin).map((x): Near => ({ m: x }));
}

function Sheet({ m, atlas, divan }: { m: Meter; atlas: Atlas; divan: DivanIndex | null }) {
  const letters = useLoad(loadLetters, "lettering");
  const [all, setAll] = useState(false);
  const family = atlas.families.find((f) => f.bahr === m.bahr);
  const bahr = family?.roman.replace(/\s*\(.*\)$/, "") ?? m.bahr;
  const said = notes(m);
  const near = nearby(m, atlas);
  const ghazals = (divan?.ghazals ?? []).filter((g) => m.ghalib.includes(g.number));

  // the meter in use: a sher of Ghalib's, one drawn with kashida if there is one
  const drawn = letters.data?.shers.find((s) => m.ghalib.includes(s.n));
  const sher = ghazals.find((g) => g.number === (drawn?.n ?? m.ghalib[0]));

  return (
    <div className="book">
      <section className="bk-top" aria-labelledby="mt-title">
        <div className={`bk-in ${m.ghalib.length ? "" : "mt-short"}`}>
          <div className="at-head">
            <div>
              <h1 id="mt-title" className="mt-title">
                {m.roman}
              </h1>
              <Urdu as="p" className="mt-urdu">
                {m.name}
              </Urdu>
              <p>
                {m.kind === "special" ? "A Hindi meter, counted by its beats: each split bar is one long syllable or two short ones." : `${plural(m.syllables ?? 0, "syllable")}, ${m.matras} mātrās.`}
                {m.caesura_after !== null && ` The line pauses after foot ${m.caesura_after + 1}.`}{" "}
                <Link to={`/bahr?q=${encodeURIComponent(m.bahr)}`}>All {family?.meters.length} meters in {bahr}</Link>
              </p>
            </div>
            <div className="at-hero">
              <div className="at-write">
                <Feet
                  pattern={m.pattern}
                  names={m.feet.map((f) => f.name)}
                  was={m.derivation.map((d) => (d.zihaf && d.zihaf !== "سالم" ? { sound: d.sound, zihaf: d.zihaf_roman ?? "" } : null))}
                />
              </div>
              {said.length > 0 && (
                <dl className="mt-notes">
                  {said.map(([zihaf, what]) => (
                    <div key={zihaf}>
                      <dt>{zihaf}</dt>
                      <dd>{what}</dd>
                    </div>
                  ))}
                </dl>
              )}
            </div>
          </div>
          {m.ghalib.length > 0 && (
            <div className="bk-verse mt-verse">
              {sher && (letters.data || letters.error) && (
                <Link to={`/ghalib/${sher.number}`} className="bk-sher" onPointerEnter={() => api.prefetchGhazal(sher.number)}>
                  {letters.data && drawn ? (
                    <>
                      <span className="sr-only" lang="ur" dir="rtl">
                        {sher.matla[0]} {sher.matla[1]}
                      </span>
                      <LetteredSher letters={letters.data} lines={drawn.lines} />
                    </>
                  ) : (
                    <span className="bk-plain" lang="ur" dir="rtl">
                      <span>{sher.matla[0]}</span>
                      <span>{sher.matla[1]}</span>
                    </span>
                  )}
                </Link>
              )}
              <p>{sher && <Link to={`/ghalib/${sher.number}`}>Read Ghalib's ghazal {sher.number}</Link>}</p>
            </div>
          )}
        </div>
      </section>

      <section className="bk-list" aria-label="Ghazals and nearby meters">
        <div className="bk-in">
          {m.ghalib.length > 0 && (
            <>
              <h2 className="mt-h2">{m.ghalib.length === 1 ? "Ghalib's one ghazal in this meter" : `Ghalib's ${m.ghalib.length} ghazals in this meter`}</h2>
              <div className="bk-rows">
                {ghazals.slice(0, all ? undefined : FIRST).map((g) => (
                  <Link key={g.number} to={`/ghalib/${g.number}`} className="bk-row" onPointerEnter={() => api.prefetchGhazal(g.number)}>
                    <b>{g.number}</b>
                    <span className="bk-meta">
                      {plural(g.num_shers, "sher")}
                      <small>{g.lines_fit === g.num_lines ? "every line fits" : `${g.lines_fit} of ${g.num_lines} lines fit`}</small>
                    </span>
                    <span className="bk-misras" lang="ur" dir="rtl">
                      <span>{g.matla[0]}</span>
                      <span>{g.matla[1]}</span>
                    </span>
                  </Link>
                ))}
              </div>
              {!all && ghazals.length > FIRST && (
                <button className="bk-more" onClick={() => setAll(true)}>
                  Show all {ghazals.length}
                </button>
              )}
            </>
          )}
          {near.length > 0 && (
            <>
              <h2 className="mt-h2">{near.some((n) => n.mixes || n.foot !== undefined) ? "One step away" : `Other meters in ${bahr}`}</h2>
              <div className="at-bahr mt-near">
                <ul>
                  {near.map(({ m: x, foot, mixes }) => (
                    <li key={x.id}>
                      <Link to={`/bahr/${x.id}`}>
                        <span>{x.roman}</span>
                        <Beats code={x.pattern} />
                        <span>{mixes ? "Poets mix the two" : x.ghalib.length > 0 && `Ghalib, ${plural(x.ghalib.length, "ghazal")}`}</span>
                        <Urdu>
                          {x.feet.map((f, i) => (
                            <span key={i} className={i === foot || (mixes && f.name !== m.feet[i]?.name) ? "moved" : undefined}>
                              {f.name}{" "}
                            </span>
                          ))}
                        </Urdu>
                      </Link>
                    </li>
                  ))}
                </ul>
              </div>
            </>
          )}
        </div>
      </section>
    </div>
  );
}
