import { useMemo, useState } from "react";
import { Link, useParams, useSearchParams } from "react-router-dom";
import { api, poetBase, useLoad } from "../lib/api";
import { bahrColor, pct } from "../lib/prosody";
import type { GhazalSummary } from "../lib/types";
import { Chip, ErrorBox, FitMeter, Loading, Urdu, useTooltip } from "../components/ui";

type Sort = "number" | "fit" | "length";

function matches(g: GhazalSummary, q: string): boolean {
  if (!q) return true;
  const hay = [g.matla[0], g.matla[1], g.meter_name ?? "", g.meter_roman ?? "", g.rhyme?.radeef ?? "", String(g.number)].join(" ");
  return hay.toLowerCase().includes(q.toLowerCase());
}

export default function Divan() {
  const poet = useParams().poet;
  const base = poetBase(poet);
  const divan = useLoad(() => api.divan(poet), `divan:${poet ?? "ghalib"}`);
  const [params, setParams] = useSearchParams();
  const q = params.get("q") ?? "";
  const bahr = params.get("bahr") ?? "";
  const section = params.get("radeef") ?? "";
  const [sort, setSort] = useState<Sort>("number");
  const [limit, setLimit] = useState(48);
  const tip = useTooltip();

  const set = (k: string, v: string) => {
    const p = new URLSearchParams(params);
    if (v) p.set(k, v);
    else p.delete(k);
    setParams(p, { replace: true });
    setLimit(48);
  };

  const rows = divan.data?.ghazals ?? [];
  const bahrs = useMemo(() => {
    const m = new Map<string, number>();
    rows.forEach((g) => m.set(g.bahr, (m.get(g.bahr) ?? 0) + 1));
    return [...m.entries()].sort((a, b) => b[1] - a[1]);
  }, [rows]);
  const sections = useMemo(() => [...new Set(rows.map((g) => g.radeef_section))], [rows]);

  const shown = useMemo(() => {
    const out = rows.filter((g) => (!bahr || g.bahr === bahr) && (!section || g.radeef_section === section) && matches(g, q));
    if (sort === "fit") out.sort((a, b) => a.lines_fit / a.num_lines - b.lines_fit / b.num_lines);
    if (sort === "length") out.sort((a, b) => b.num_shers - a.num_shers);
    return out;
  }, [rows, bahr, section, q, sort]);
  const shownSet = useMemo(() => new Set(shown.map((g) => g.number)), [shown]);

  if (divan.error) return <ErrorBox error={divan.error} retry={divan.retry} />;
  if (!divan.data) return <Loading lines={5} label="Loading the divan" />;
  const t = divan.data.totals;

  return (
    <div className="fade-in">
      <div className="spread">
        <div>
          {poet && poet !== "ghalib" ? (
            <>
              <div className="eyebrow">
                <Link to="/poets">Poets</Link> · {divan.data.poet?.years}
              </div>
              <h1>
                {divan.data.poet?.name_en} <Urdu>{divan.data.poet?.name ?? ""}</Urdu>
              </h1>
            </>
          ) : (
            <h1>Dīwān-e-Ghālib</h1>
          )}
          <p className="muted">
            {t.ghazals} ghazals · {t.shers.toLocaleString()} shers · {pct(t.lines_fit, t.lines)}% of lines scan in their
            ghazal's bahr. Source:{" "}
            <a href={divan.data.source.url} target="_blank" rel="noreferrer">
              {poet && poet !== "ghalib" ? "Rekhta (a selection)" : "Urdu Wikisource"}
            </a>
            .
          </p>
        </div>
        {divan.data.stale && <Chip tone="warn" title="The engine changed since the index was built; run scripts/precompute_ghalib.py">index out of date</Chip>}
      </div>

      <div className="card">
        <div className="spread" style={{ marginBottom: "0.6rem" }}>
          <div className="eyebrow">The divan at a glance: one square per ghazal, coloured by bahr</div>
          <span className="muted tiny">{shown.length} shown</span>
        </div>
        <div className="divan-map" onMouseLeave={tip.hide}>
          {rows.map((g) => (
            <Link
              key={g.number}
              to={`${base}/${g.number}`}
              className={shownSet.has(g.number) ? "" : "dim"}
              style={{ background: bahrColor(g.bahr), opacity: shownSet.has(g.number) ? 0.35 + 0.65 * (g.lines_fit / g.num_lines) : undefined }}
              aria-label={`Ghazal ${g.number}`}
              onMouseEnter={() => api.prefetchGhazal(g.number, poet)}
              onMouseMove={(e) =>
                tip.show(
                  e,
                  <>
                    <b>
                      {g.number} · {g.meter_roman ?? "no bahr"}
                    </b>
                    <Urdu as="div">{g.matla[0]}</Urdu>
                    <span className="tiny">
                      {g.lines_fit}/{g.num_lines} lines fit
                    </span>
                  </>,
                )
              }
            />
          ))}
        </div>
        <div className="legend" style={{ marginTop: "0.7rem" }}>
          {bahrs.map(([b, n]) => (
            <button key={b} className={`chip ${bahr === b ? "ink" : "outline"}`} style={{ cursor: "pointer" }} onClick={() => set("bahr", bahr === b ? "" : b)}>
              <span className="dot" style={{ background: bahrColor(b) }} />
              <Urdu>{b || "—"}</Urdu> {n}
            </button>
          ))}
          <span className="muted tiny">fainter squares: fewer lines in the bahr</span>
        </div>
      </div>
      {tip.node}

      <div className="section-head">
        <div className="row">
          <input type="search" placeholder="Search a word, radeef, bahr or number" value={q} onChange={(e) => set("q", e.target.value)} style={{ minWidth: 260 }} />
          {sections.filter(Boolean).length > 1 && (
            <select value={section} onChange={(e) => set("radeef", e.target.value)} aria-label="Radeef section">
              <option value="">All radeef sections</option>
              {sections.map((s) => (
                <option key={s} value={s}>
                  {s}
                </option>
              ))}
            </select>
          )}
          {(q || bahr || section) && (
            <button className="btn ghost" onClick={() => setParams({}, { replace: true })}>
              Clear
            </button>
          )}
        </div>
        <div className="seg" role="group" aria-label="Sort">
          {(["number", "fit", "length"] as Sort[]).map((s) => (
            <button key={s} className={sort === s ? "on" : ""} onClick={() => setSort(s)}>
              {s === "number" ? "By number" : s === "fit" ? "Least fitting first" : "Longest first"}
            </button>
          ))}
        </div>
      </div>

      {shown.length === 0 && <p className="muted">No ghazal matches.</p>}
      <div className="grid grid-2">
        {shown.slice(0, limit).map((g) => (
          <Link key={g.number} to={`${base}/${g.number}`} className="card link ghazal-card" onMouseEnter={() => api.prefetchGhazal(g.number, poet)} style={{ borderTop: `3px solid ${bahrColor(g.bahr)}` }}>
            <div className="spread small">
              <span className="row" style={{ gap: "0.4rem" }}>
                <b style={{ fontFamily: "var(--serif)", fontSize: "1.1rem" }}>{g.number}</b>
                <Urdu className="muted">{g.radeef_section}</Urdu>
              </span>
              <span className="muted">{g.num_shers} shers</span>
            </div>
            <Urdu as="div" className="matla">
              {g.matla[0]}
              <br />
              {g.matla[1]}
            </Urdu>
            <div className="spread small" style={{ marginBottom: "0.35rem" }}>
              <span>
                <Urdu>{g.meter_name ?? "—"}</Urdu>
              </span>
              <span className="muted">
                {g.lines_fit}/{g.num_lines}
              </span>
            </div>
            <FitMeter fit={g.lines_fit} total={g.num_lines} />
          </Link>
        ))}
      </div>
      {shown.length > limit && (
        <div style={{ textAlign: "center", marginTop: "1rem" }}>
          <button className="btn" onClick={() => setLimit((l) => l + 48)}>
            Show more ({shown.length - limit} left)
          </button>
        </div>
      )}
    </div>
  );
}
