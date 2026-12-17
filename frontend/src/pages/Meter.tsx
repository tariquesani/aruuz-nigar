import { Link, useParams } from "react-router-dom";
import { api, useLoad } from "../lib/api";
import { bahrColor, marks, SIZE_EN } from "../lib/prosody";
import { Chip, ErrorBox, FitMeter, Loading, Rhythm, Urdu } from "../components/ui";

export default function MeterPage() {
  const id = useParams().id ?? "";
  const atlas = useLoad(api.atlas, "atlas");
  const divan = useLoad(api.divan, "divan");

  if (atlas.error) return <ErrorBox error={atlas.error} retry={atlas.retry} />;
  if (!atlas.data) return <Loading lines={4} label="Loading the atlas" />;
  const m = atlas.data.meters.find((x) => x.id === id);
  if (!m) return <ErrorBox error={`No meter with id ${id}.`} />;

  const fam = atlas.data.families.find((f) => f.bahr === m.bahr);
  const byName = new Map(atlas.data.meters.map((x) => [x.name, x]));
  const byId = new Map(atlas.data.meters.map((x) => [x.id, x]));
  const edges = atlas.data.graph.edges.filter((e) => e.source === m.id || e.target === m.id);
  const ghazals = (divan.data?.ghazals ?? []).filter((g) => m.ghalib.includes(g.number));
  const siblings = (fam?.meters ?? []).map((i) => byId.get(i)!).filter((x) => x && x.id !== m.id && x.size === m.size);

  return (
    <div className="fade-in">
      <div className="small" style={{ marginBottom: "0.6rem" }}>
        <Link to="/bahr">← Atlas</Link> · <Link to={`/bahr?q=${encodeURIComponent(m.bahr)}`}><Urdu>{m.bahr}</Urdu></Link>
      </div>

      <div className="card" style={{ borderTop: `4px solid ${bahrColor(m.bahr)}` }}>
        <div className="spread">
          <div>
            <div className="eyebrow">
              {m.kind === "regular" ? `Meter ${m.index + 1} of the engine's table` : m.kind === "rubai" ? "Rubāʿī form" : "Hindi / Zamzama meter"}
              {m.size && ` · ${SIZE_EN[m.size]} per sher`}
              {m.mudaaf && " · doubled (muḍāʿaf), with a caesura"}
            </div>
            <h1 style={{ margin: "0.2rem 0" }}>
              <Urdu>{m.name}</Urdu>
            </h1>
            <div className="muted">{m.roman}</div>
          </div>
          {m.ghalib.length > 0 && <Chip tone="ink">{m.ghalib.length} of Ghalib's ghazals</Chip>}
        </div>
        {m.summary && <p style={{ marginTop: "0.6rem" }}>{m.summary}</p>}

        {m.kind !== "special" ? (
          <>
            <div className="row" style={{ justifyContent: "flex-end", margin: "0.6rem 0" }}>
              <Rhythm code={m.pattern} />
            </div>
            <div className="row small" style={{ justifyContent: "space-between" }}>
              <span>
                <b>{m.syllables}</b> syllables · <b>{m.longs}</b> long · <b>{m.shorts}</b> short · <b>{m.matras}</b> mātrās
              </span>
              <span className="mono ltr" title="first syllable first">
                {m.code} &nbsp;·&nbsp; {marks(m.code)}
              </span>
            </div>
          </>
        ) : (
          <p className="note">
            Hindi and Zamzama meters count mātrās: each <code>(=)</code> place takes a long syllable or two shorts, so the
            line keeps a steady pulse of فعلن rather than fixed feet. Pattern: <code>{m.pattern}</code>
          </p>
        )}
      </div>

      {m.derivation.length > 0 && (
        <>
          <div className="section-head">
            <h2>How it is built</h2>
            <span className="muted small">
              Each foot starts as the bahr's sound foot; a zihaf turns it into the foot this meter uses.
            </span>
          </div>
          <div className="card">
            <div className="derive" dir="rtl">
              {m.derivation.map((d, i) => (
                <div key={i} className={`derive-step ${d.zihaf === "سالم" ? "same" : ""}`}>
                  <div className="from">{d.sound}</div>
                  <div className="arrow" title={d.what ?? ""}>
                    ↓ <span className="urdu" style={{ lineHeight: 1.4 }}>{d.zihaf}</span>
                    <div className="tiny muted ltr">{d.zihaf_roman}</div>
                  </div>
                  <div className="to">{d.foot}</div>
                  <Rhythm code={d.code} small />
                  {m.caesura_after === i && <div className="tiny" style={{ color: "var(--accent)" }}>caesura</div>}
                </div>
              ))}
            </div>
            <ul className="small muted" style={{ marginBottom: 0 }}>
              {[...new Map(m.derivation.filter((d) => d.what && d.zihaf !== "سالم").map((d) => [d.zihaf, d])).values()].map((d) => (
                <li key={d.zihaf}>
                  <b className="urdu" style={{ lineHeight: 1.6 }}>{d.zihaf}</b> ({d.zihaf_roman}): {d.what}
                </li>
              ))}
            </ul>
          </div>
        </>
      )}

      {(m.variants.length > 0 || edges.length > 0) && (
        <>
          <div className="section-head">
            <h2>Neighbours</h2>
            <span className="muted small">Meters one step away: a variant poets may mix in, or one foot changed.</span>
          </div>
          <div className="grid grid-2">
            {m.variants.map((v) => {
              const o = byName.get(v);
              return (
                <Link key={v} to={o ? `/bahr/${o.id}` : `/bahr?q=${encodeURIComponent(v)}`} className="card link">
                  <Chip tone="ok">variant (تسکینِ اوسط)</Chip>
                  <Urdu as="div">{v}</Urdu>
                  {o && <Rhythm code={o.pattern} small />}
                  <div className="tiny muted">Two shorts merged into one long: lines in either form count as this bahr.</div>
                </Link>
              );
            })}
            {edges
              .filter((e) => e.kind === "zihaf")
              .map((e) => {
                const other = byId.get(e.source === m.id ? e.target : e.source)!;
                const [from, to] = e.source === m.id ? [e.from, e.to] : [e.to, e.from];
                return (
                  <Link key={other.id} to={`/bahr/${other.id}`} className="card link">
                    <Chip>foot {(e.position ?? 0) + 1}: <Urdu>{from}</Urdu> → <Urdu>{to}</Urdu></Chip>
                    <Urdu as="div">{other.name}</Urdu>
                    <Rhythm code={other.pattern} small />
                  </Link>
                );
              })}
          </div>
        </>
      )}

      <div className="section-head">
        <h2>Ghalib in this meter</h2>
        <span className="muted small">{m.ghalib.length ? `${m.ghalib.length} ghazals` : "none"}</span>
      </div>
      {m.ghalib.length === 0 ? (
        <p className="muted">
          Ghalib has no ghazal in this exact meter.{" "}
          {siblings.some((s) => s.ghalib.length) && (
            <>
              In the same bahr and size he used:{" "}
              {siblings
                .filter((s) => s.ghalib.length)
                .map((s) => (
                  <Link key={s.id} to={`/bahr/${s.id}`} className="chip outline" style={{ margin: 2 }}>
                    <Urdu>{s.name}</Urdu> {s.ghalib.length}
                  </Link>
                ))}
            </>
          )}
        </p>
      ) : !divan.data ? (
        <Loading lines={2} />
      ) : (
        <div className="grid grid-2">
          {ghazals.map((g) => (
            <Link key={g.number} to={`/ghalib/${g.number}`} className="card link ghazal-card" onMouseEnter={() => api.prefetchGhazal(g.number)}>
              <div className="spread small">
                <b>{g.number}</b>
                <span className="muted">
                  {g.num_shers} shers · {g.lines_fit}/{g.num_lines} fit
                </span>
              </div>
              <Urdu as="div" className="matla">
                {g.matla[0]}
                <br />
                {g.matla[1]}
              </Urdu>
              <FitMeter fit={g.lines_fit} total={g.num_lines} />
            </Link>
          ))}
        </div>
      )}
    </div>
  );
}
