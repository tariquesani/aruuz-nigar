import { Link } from "react-router-dom";
import { api, poetBase, useLoad } from "../lib/api";
import { bahrColor, pct } from "../lib/prosody";
import { ErrorBox, FitMeter, Loading, Urdu } from "../components/ui";

/** Every poet in the studio: Ghalib's full divan, and selections of other classical poets. */
export default function Poets() {
  const list = useLoad(api.poets, "poets");
  if (list.error) return <ErrorBox error={list.error} retry={list.retry} />;
  if (!list.data) return <Loading lines={4} label="Loading the poets" />;
  const poets = list.data.poets;
  const lines = poets.reduce((a, p) => a + p.totals.lines, 0);
  const fit = poets.reduce((a, p) => a + p.totals.lines_fit, 0);
  return (
    <div className="fade-in">
      <h1>Poets</h1>
      <p className="muted" style={{ maxWidth: 760 }}>
        {poets.length} poets, {poets.reduce((a, p) => a + p.totals.ghazals, 0)} ghazals, {lines.toLocaleString()} lines
        scanned; {pct(fit, lines)}% of lines fit their ghazal's bahr. Ghalib's divan is complete (Urdu Wikisource); the
        others are selections of about 50 ghazals from Rekhta. Poets marked “local only” are still under copyright:
        their text is on this machine for study and is kept out of the repository.
      </p>
      <div className="poet-grid">
        {poets.map((p) => (
          <Link key={p.slug} to={poetBase(p.slug)} className="card link poet-card">
            <div className="spread">
              <div>
                <h3 style={{ margin: 0 }}>{p.name_en}</h3>
                <div className="muted tiny">
                  {p.years}
                  {p.local_only && (
                    <span className="chip" style={{ marginLeft: "0.4rem" }} title="Under copyright: kept out of the repository">
                      local only
                    </span>
                  )}
                </div>
              </div>
              <Urdu className="poet-ur">{p.name}</Urdu>
            </div>
            <div className="muted small" style={{ margin: "0.5rem 0" }}>
              {p.totals.ghazals} ghazals · {p.totals.shers} shers
            </div>
            <FitMeter fit={p.totals.lines_fit} total={p.totals.lines} />
            <div className="row" style={{ marginTop: "0.6rem", gap: "0.35rem", flexWrap: "wrap" }}>
              {p.top_bahrs.map((b) => (
                <span key={b.bahr} className="chip" style={{ borderColor: bahrColor(b.bahr) }}>
                  <Urdu>{b.bahr}</Urdu> ×{b.ghazals}
                </span>
              ))}
            </div>
          </Link>
        ))}
      </div>
    </div>
  );
}
