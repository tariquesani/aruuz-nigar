import { useEffect, useMemo, useState } from "react";
import { Link, useParams } from "react-router-dom";
import { api, poetBase, useLoad } from "../lib/api";
import { bahrColor, pct, urduNum } from "../lib/prosody";
import { LineCard } from "../components/LineCard";
import { Chip, ErrorBox, FitMeter, Loading, Rhythm, RhythmLegend, UnitChips, Urdu } from "../components/ui";

export default function Ghazal() {
  const params = useParams();
  const n = Number(params.n);
  const poet = params.poet;
  const base = poetBase(poet);
  const ghazal = useLoad(() => api.ghazal(n, poet), `${poet ?? "ghalib"}:${n}`);
  const divan = useLoad(() => api.divan(poet), `divan:${poet ?? "ghalib"}`);
  const atlas = useLoad(api.atlas, "atlas");
  const feedback = useLoad(() => api.feedback(poet ?? "ghalib", n), `fb:${poet ?? "ghalib"}:${n}`);
  const [openAll, setOpenAll] = useState(false);

  const numbers = useMemo(() => (divan.data?.ghazals ?? []).map((g) => g.number), [divan.data]);
  const pos = numbers.indexOf(n);
  const prev = pos > 0 ? numbers[pos - 1] : null;
  const next = pos >= 0 && pos < numbers.length - 1 ? numbers[pos + 1] : null;
  useEffect(() => {
    // the neighbours are likely the next pages opened
    if (prev) api.prefetchGhazal(prev, poet);
    if (next) api.prefetchGhazal(next, poet);
  }, [prev, next, poet]);

  if (!Number.isFinite(n)) return <ErrorBox error="Not a ghazal number." />;
  if (ghazal.error) return <ErrorBox error={ghazal.error} retry={ghazal.retry} />;
  if (!ghazal.data || ghazal.data.number !== n || (ghazal.data.poet ?? "ghalib") !== (poet ?? "ghalib")) return <Loading lines={6} label={`Scanning ghazal ${n}`} />;

  const g = ghazal.data;
  const dom = g.view.dominant;
  const meter = atlas.data?.meters.find((m) => m.name === g.meter_name);
  const rhyme = g.rhyme;
  const shers: number[][] = [];
  for (let i = 0; i < g.view.lines.length; i += 2) shers.push([i, i + 1].filter((k) => k < g.view.lines.length));
  const misfits = g.view.lines.filter((l) => !l.fits_dominant).length;

  return (
    <div className="fade-in">
      <div className="spread small" style={{ marginBottom: "0.6rem" }}>
        <Link to={base}>← {poet && poet !== "ghalib" ? divan.data?.poet?.name_en ?? "Ghazals" : "Divan"}</Link>
        <span className="row">
          {prev && <Link to={`${base}/${prev}`}>← {prev}</Link>}
          {next && <Link to={`${base}/${next}`}>{next} →</Link>}
        </span>
      </div>

      <div className="card" style={{ borderTop: `4px solid ${bahrColor(g.bahr)}` }}>
        <div className="spread">
          <div>
            <div className="eyebrow">
              Ghazal {g.number} · {g.radeef_section ? `${g.radeef_section} · ` : ""}{g.num_shers} shers
            </div>
            <h1 style={{ margin: "0.1rem 0" }}>
              <Urdu>غزل {urduNum(g.number)}</Urdu>
            </h1>
          </div>
          <div style={{ textAlign: "right" }}>
            <div className="row" style={{ justifyContent: "flex-end" }}>
              <Chip tone={misfits === 0 ? "ok" : misfits <= 2 ? "warn" : "bad"}>
                {g.lines_fit}/{g.num_lines} lines in the bahr ({pct(g.lines_fit, g.num_lines)}%)
              </Chip>
            </div>
            <div style={{ width: 220, marginTop: 6, marginLeft: "auto" }}>
              <FitMeter fit={g.lines_fit} total={g.num_lines} />
            </div>
          </div>
        </div>

        {dom ? (
          <div className="stack" style={{ marginTop: "0.6rem" }}>
            <div className="spread">
              <div>
                <Urdu>
                  <span style={{ fontSize: "1.35rem" }}>{dom.meter_name}</span>
                </Urdu>{" "}
                <span className="muted">{dom.meter_roman}</span>
              </div>
              <Rhythm code={dom.feet.map((f) => f.code).join("/")} />
            </div>
            <div className="taqti" dir="rtl" style={{ paddingTop: 0 }}>
              {dom.feet.map((f, i) => (
                <div key={i} className={`t-foot ${dom.caesura_after === i ? "caesura" : ""}`} style={{ minWidth: 100 }}>
                  <div className="t-foot-name">{f.name}</div>
                  <div style={{ textAlign: "center" }}>
                    <UnitChips parts={f.parts} />
                  </div>
                </div>
              ))}
            </div>
            <div className="row small">
              {rhyme && (
                <>
                  <span>
                    Radeef: <mark className="radeef"><Urdu>{rhyme.radeef || "—"}</Urdu></mark>
                  </span>
                  <span>
                    Qafiya ending: <mark className="qafiya"><Urdu>{rhyme.qafiya_suffix || "—"}</Urdu></mark>
                  </span>
                </>
              )}
              {meter && <Link to={`/bahr/${meter.id}`}>This bahr in the atlas → ({meter.ghalib.length} of Ghalib's ghazals)</Link>}
            </div>
          </div>
        ) : (
          <p className="note">The engine could not settle on a bahr for this ghazal.</p>
        )}
      </div>

      <div className="section-head">
        <h2>Shers</h2>
        <div className="row">
          <span className="muted small">Click a misra for its taqti.</span>
          <button className="btn" onClick={() => setOpenAll((o) => !o)}>
            {openAll ? "Close all" : "Open all taqti"}
          </button>
        </div>
      </div>

      <div className="stack">
        {shers.map((idx, si) => (
          <div key={si} className="card sher" style={{ padding: "0.7rem 0.8rem" }}>
            <div className="sher-num">{si === 0 ? "Matla" : idx.length === 2 && si === shers.length - 1 ? `Sher ${si + 1} · maqta` : `Sher ${si + 1}`}</div>
            {idx.map((i) => {
              const line = g.view.lines[i];
              const q = rhyme?.qafiya_words[String(i)];
              const rhymes = i === 0 || i % 2 === 1;
              return (
                <LineCard
                  key={`${i}-${openAll}`}
                  line={line}
                  index={i}
                  dominantName={dom?.meter_name}
                  qafiya={rhymes ? q?.word : undefined}
                  radeef={rhymes ? rhyme?.radeef : undefined}
                  defaultLevel={openAll ? 1 : 0}
                  source={{ poet: poet ?? "ghalib", ghazal: n }}
                  tally={line.guess ? feedback.data?.tallies[`${poet ?? "ghalib"}:${n}:${i}:${line.guess.word_index}:${line.guess.kind}`] : undefined}
                />
              );
            })}
          </div>
        ))}
      </div>

      {g.notes?.length > 0 && (
        <div className="card" style={{ marginTop: "1.2rem" }}>
          <div className="eyebrow">Notes from the source</div>
          {g.notes.map((t, i) => (
            <Urdu as="p" key={i} className="small">
              {t}
            </Urdu>
          ))}
        </div>
      )}

      <div className="card small" style={{ marginTop: "1.2rem" }}>
        <RhythmLegend />
        <div className="legend" style={{ marginTop: 6 }}>
          <span><mark className="qafiya">qafiya</mark> rhyme word</span>
          <span><mark className="radeef">radeef</mark> refrain</span>
          <span><span className="fitbar fit-exact" style={{ height: 14, display: "inline-block" }} /> in the bahr</span>
          <span><span className="fitbar fit-other" style={{ height: 14, display: "inline-block" }} /> another meter</span>
          <span><span className="fitbar fit-none" style={{ height: 14, display: "inline-block" }} /> no meter</span>
        </div>
      </div>
    </div>
  );
}
