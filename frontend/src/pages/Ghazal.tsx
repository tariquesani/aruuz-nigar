import { useEffect, useMemo, useRef, useState, type CSSProperties } from "react";
import { Link, useParams } from "react-router-dom";
import { api, poetBase, useLoad } from "../lib/api";
import type { GhazalFull } from "../lib/types";
import { Feet } from "../components/Beats";
import { LetteredSher, loadLetters, type LetteredLines, type Letters } from "../components/Lettering";
import { LineCard } from "../components/LineCard";
import { Urdu } from "../components/ui";
import "./divan-page.css";
import "./atlas.css";
import "../components/lines.css";
import "./single.css";

/** the opening sher drawn with kashida, for the ghazals that have one: many of Ghalib's, one of each other poet's */
type Drawn = { letters: Pick<Letters, "glyphs">; lines: LetteredLines; w: number } | null;
async function drawing(poet: string, n: number): Promise<Drawn> {
  if (poet === "ghalib") {
    const letters = await loadLetters();
    const sher = letters.shers.find((s) => s.n === n);
    return sher ? { letters, lines: sher.lines, w: sher.w } : null;
  }
  const letters = (await import("../lib/poetShers.json")).default;
  const sher = letters.shers.find((s) => s.poet === poet && s.n === n);
  return sher ? { letters, lines: sher.lines, w: sher.w } : null;
}

export default function Ghazal() {
  const params = useParams();
  const n = Number(params.n);
  const poet = params.poet ?? "ghalib";
  const ghazal = useLoad(() => (Number.isFinite(n) ? api.ghazal(n, poet) : Promise.reject(new Error("That is not a ghazal number."))), `${poet}:${n}`);
  const g = ghazal.data;

  if (!g || g.number !== n || (g.poet ?? "ghalib") !== poet)
    return (
      <section className="bk-top" aria-busy={!ghazal.error}>
        <div className="bk-in bk-wait">
          {ghazal.error ? (
            <p role="alert">
              The ghazal did not load. {ghazal.error} <button onClick={ghazal.retry}>Try again</button>
            </p>
          ) : (
            <p>Scanning ghazal {n}</p>
          )}
        </div>
      </section>
    );
  return <Leaf key={`${poet}:${n}`} g={g} poet={poet} />;
}

function Leaf({ g, poet }: { g: GhazalFull; poet: string }) {
  const n = g.number;
  const base = poetBase(poet);
  const divan = useLoad(() => api.divan(poet), `divan:${poet}`);
  const atlas = useLoad(api.atlas, "atlas");
  const feedback = useLoad(() => api.feedback(poet, n), `fb:${poet}:${n}`);
  const drawn = useLoad<Drawn>(() => drawing(poet, n), `drawn:${poet}:${n}`);
  const [open, setOpen] = useState(false);

  const numbers = useMemo(() => (divan.data?.ghazals ?? []).map((x) => x.number), [divan.data]);
  const pos = numbers.indexOf(n);
  const prev = pos > 0 ? numbers[pos - 1] : null;
  const next = pos >= 0 && pos < numbers.length - 1 ? numbers[pos + 1] : null;
  useEffect(() => {
    // the neighbours are likely the next pages opened
    if (prev) api.prefetchGhazal(prev, poet);
    if (next) api.prefetchGhazal(next, poet);
  }, [prev, next, poet]);

  // the sher is set as large as its own longer line allows
  const plain = useRef<HTMLSpanElement>(null);
  const [wide, setWide] = useState(0);
  useEffect(() => {
    if (drawn.loading || drawn.data) return;
    let alive = true;
    void document.fonts.load("64px Nastaliq", g.matla[0]).then(() => {
      const el = plain.current;
      if (!alive || !el) return;
      const range = document.createRange();
      const widths = [...el.children].map((line) => (range.selectNodeContents(line), range.getBoundingClientRect().width));
      setWide(Math.max(...widths) / parseFloat(getComputedStyle(el).fontSize) + 0.6);
    });
    return () => {
      alive = false;
    };
  }, [drawn.loading, drawn.data, g]);

  const { dominant: dom, lines } = g.view;
  const pattern = dom?.feet.map((f, i) => f.code + (dom.caesura_after === i ? "+" : "/")).join("") ?? "";
  // two meters can share a name, so the feet decide
  const named = atlas.data?.meters.filter((m) => m.name === g.meter_name) ?? [];
  const meter = named.find((m) => m.code === dom?.feet.map((f) => f.code).join("")) ?? named[0];
  const rhyme = g.rhyme;
  const shers = Array.from({ length: Math.ceil(lines.length / 2) }, (_, i) => [2 * i, 2 * i + 1].filter((k) => k < lines.length));
  const name = divan.data?.poet?.name_en;

  const feet = dom && <Feet pattern={pattern} names={dom.feet.map((f) => f.name)} />;

  return (
    <div className="book">
      <section className="bk-top gz-top" aria-labelledby="gz-title">
        <div className="bk-in">
          <div className="gz-head">
            <h1 id="gz-title">Ghazal {n}</h1>
            <p>
              <Link to={base}>{poet === "ghalib" ? "Dīwān-e-Ghālib" : (name ?? "All ghazals")}</Link>
            </p>
          </div>
          <div className="bk-verse" style={{ "--wide": drawn.data ? drawn.data.w / 1000 + 0.42 : wide || undefined } as CSSProperties}>
            {!drawn.loading && (
              <div className="bk-sher">
                {drawn.data ? (
                  <>
                    <span className="sr-only" lang="ur" dir="rtl">
                      {g.matla[0]} {g.matla[1]}
                    </span>
                    <LetteredSher letters={drawn.data.letters} lines={drawn.data.lines} wide={drawn.data.w} />
                  </>
                ) : (
                  <span className="bk-plain" lang="ur" dir="rtl" ref={plain} style={{ opacity: wide ? 1 : 0 }}>
                    <span>{g.matla[0]}</span>
                    <span>{g.matla[1]}</span>
                  </span>
                )}
              </div>
            )}
          </div>
          <div className="gz-foot">
            <nav aria-label="Ghazals">
              {prev && (
                <Link to={`${base}/${prev}`} rel="prev">
                  Previous
                </Link>
              )}
              {next && (
                <Link to={`${base}/${next}`} rel="next">
                  Next
                </Link>
              )}
            </nav>
            <div className="at-hero">
              {dom ? (
                <>
                  {meter ? (
                    <Link to={`/bahr/${meter.id}`} className="at-write" aria-label={dom.meter_roman}>
                      {feet}
                    </Link>
                  ) : (
                    <div className="at-write">{feet}</div>
                  )}
                  <p>{meter ? <Link to={`/bahr/${meter.id}`}>{dom.meter_roman}</Link> : dom.meter_roman}</p>
                </>
              ) : (
                <p>No one bahr fits this ghazal.</p>
              )}
            </div>
          </div>
        </div>
      </section>

      <section className="bk-list lines" aria-labelledby="gz-shers">
        <div className="bk-in">
          <div className="bk-bar">
            <h2 id="gz-shers">
              {g.num_shers} {g.num_shers === 1 ? "sher" : "shers"}
              {dom && <small>{g.lines_fit === g.num_lines ? "every line fits the bahr" : `${g.lines_fit} of ${g.num_lines} lines fit the bahr`}</small>}
            </h2>
            <button className="ln-all" aria-pressed={open} onClick={() => setOpen((o) => !o)}>
              {open ? "Hide the scansion" : "Show the scansion"}
            </button>
          </div>
          <ol className="ln-shers">
            {shers.map((idx, si) => (
              <li key={si}>
                <b>{si + 1}</b>
                <div>
                  {idx.map((i) => {
                    const line = lines[i];
                    const rhymes = i === 0 || i % 2 === 1;
                    return (
                      <LineCard
                        key={`${i}-${open}`}
                        line={line}
                        index={i}
                        dominantName={dom?.meter_name}
                        qafiya={rhymes ? rhyme?.qafiya_words[String(i)]?.word : undefined}
                        radeef={rhymes ? rhyme?.radeef : undefined}
                        defaultLevel={open ? 1 : 0}
                        source={{ poet, ghazal: n }}
                        tally={line.guess ? feedback.data?.tallies[`${poet}:${n}:${i}:${line.guess.word_index}:${line.guess.kind}`] : undefined}
                      />
                    );
                  })}
                </div>
              </li>
            ))}
          </ol>
          {g.notes?.length > 0 && (
            <div className="gz-notes">
              {g.notes.map((t, i) => (
                <Urdu as="p" key={i}>
                  {t}
                </Urdu>
              ))}
            </div>
          )}
          <p className="bk-source">
            Open a line to see it cut into feet.{" "}
            {rhyme && (
              <>
                The rhyme, or qafiya, is in <mark className="qafiya">blue</mark>
                {rhyme.radeef && (
                  <>
                    , and the words repeated after it, the radeef, are <mark className="radeef">underlined</mark>
                  </>
                )}
                .{" "}
              </>
            )}
            In an open line, a blue bar marks a peg (watad) and a grey one a cord (sabab).
          </p>
        </div>
      </section>
    </div>
  );
}
