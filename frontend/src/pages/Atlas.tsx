import { useMemo } from "react";
import { Link, useSearchParams } from "react-router-dom";
import { api, useLoad } from "../lib/api";
import { bahrColor, SIZE_EN } from "../lib/prosody";
import type { Meter } from "../lib/types";
import { Chip, ErrorBox, Loading, Rhythm, UnitChips, UnitLegend, Urdu } from "../components/ui";

function hit(m: Meter, q: string): boolean {
  if (!q) return true;
  const s = q.toLowerCase();
  return m.name === q || m.name.includes(q) || m.roman.toLowerCase().includes(s) || m.bahr.includes(q) || m.code === q;
}

export default function Atlas() {
  const atlas = useLoad(api.atlas, "atlas");
  const [params, setParams] = useSearchParams();
  const q = params.get("q") ?? "";
  const onlyGhalib = params.get("ghalib") === "1";
  const set = (k: string, v: string) => {
    const p = new URLSearchParams(params);
    if (v) p.set(k, v);
    else p.delete(k);
    setParams(p, { replace: true });
  };

  const byId = useMemo(() => new Map((atlas.data?.meters ?? []).map((m) => [m.id, m])), [atlas.data]);

  if (atlas.error) return <ErrorBox error={atlas.error} retry={atlas.retry} />;
  if (!atlas.data) return <Loading lines={5} label="Loading the atlas" />;
  const { meters, families } = atlas.data;
  const ghalibTotal = families.reduce((a, f) => a + f.ghalib_ghazals, 0);
  const maxG = Math.max(...families.map((f) => f.ghalib_ghazals), 1);
  const exact = meters.find((m) => m.name === q);

  return (
    <div className="fade-in">
      <h1>Bahr atlas</h1>
      <p className="muted">
        All {meters.length} meters the engine can match ({meters.filter((m) => m.kind === "regular").length} regular,{" "}
        {meters.filter((m) => m.kind === "rubai").length} rubāʿī, {meters.filter((m) => m.kind === "special").length} Hindi/Zamzama), grouped into{" "}
        {families.length} bahrs. Each meter is a sound (sālim) foot pattern changed by zihafs; open one to see how.
      </p>

      <div className="grid" style={{ gridTemplateColumns: "minmax(0, 1.2fr) minmax(0, 1fr)", alignItems: "start" }}>
        <div className="card">
          <div className="eyebrow">Ghalib's ghazals per bahr ({ghalibTotal})</div>
          {families
            .filter((f) => f.ghalib_ghazals > 0)
            .map((f) => (
              <button
                key={f.bahr}
                className="hbar"
                onClick={() => set("q", q === f.bahr ? "" : f.bahr)}
                style={{ width: "100%", background: "none", border: 0, cursor: "pointer", gridTemplateColumns: "150px 1fr 40px" }}
              >
                <span className="label">
                  <Urdu>{f.bahr}</Urdu> <span className="muted tiny">{f.roman.split(" ")[0]}</span>
                </span>
                <span className="track">
                  <span className="fill" style={{ display: "block", width: `${(100 * f.ghalib_ghazals) / maxG}%`, background: bahrColor(f.bahr) }} />
                </span>
                <span className="val">{f.ghalib_ghazals}</span>
              </button>
            ))}
        </div>
        <div className="card stack">
          <div className="eyebrow">How to read a foot</div>
          <p className="small">
            Every foot (rukn) is built from <b>cords</b> (sabab) and <b>pegs</b> (watad). Cords are the weak part and
            zihafs change them; pegs carry the beat and stay, except at the line's end.
          </p>
          <UnitLegend />
          <div className="row" style={{ justifyContent: "flex-end" }}>
            <span className="muted small">مفاعیلن =</span>
            <UnitChips parts={[{ type: "Wm", code: "-=" }, { type: "Sk", code: "=" }, { type: "Sk", code: "=" }]} />
          </div>
          <Link to="/analysis" className="small">
            See how the bahrs come from Khalil's circles →
          </Link>
        </div>
      </div>

      <div className="section-head">
        <div className="row">
          <input type="search" placeholder="Search a meter, bahr or code (e.g. =-==/=-==)" value={q} onChange={(e) => set("q", e.target.value)} style={{ minWidth: 300 }} />
          <label className="row small" style={{ gap: "0.3rem" }}>
            <input type="checkbox" checked={onlyGhalib} onChange={(e) => set("ghalib", e.target.checked ? "1" : "")} /> only meters Ghalib used
          </label>
        </div>
        {exact && (
          <Link to={`/bahr/${exact.id}`} className="btn primary">
            Open <Urdu>{exact.name}</Urdu>
          </Link>
        )}
      </div>

      <div className="grid grid-2">
        {families.map((f) => {
          const ms = f.meters.map((id) => byId.get(id)!).filter((m) => m && hit(m, q) && (!onlyGhalib || m.ghalib.length > 0));
          if (!ms.length) return null;
          return (
            <div key={f.bahr} className="card family" style={{ ["--fam" as string]: bahrColor(f.bahr) }}>
              <div className="card-title">
                <div>
                  <Urdu>
                    <span style={{ fontSize: "1.5rem" }}>{f.bahr}</span>
                  </Urdu>{" "}
                  <b>{f.roman}</b>
                  {f.meaning && <div className="muted small">“{f.meaning}”</div>}
                </div>
                <div style={{ textAlign: "right" }}>
                  {f.ghalib_ghazals > 0 && <Chip tone="ink">{f.ghalib_ghazals} Ghalib</Chip>}
                  {f.circle && (
                    <div className="tiny muted" style={{ marginTop: 4 }}>
                      circle <Urdu>{f.circle}</Urdu>
                    </div>
                  )}
                </div>
              </div>
              {f.sound_feet.length > 0 && (
                <div className="row small" style={{ justifyContent: "flex-end", marginBottom: 6 }}>
                  <span className="muted">sound feet</span>
                  {f.sound_feet.map((s, i) => (
                    <span key={i} className="row" style={{ gap: "0.3rem" }}>
                      <Urdu>{s.name}</Urdu>
                      <UnitChips parts={s.parts} />
                    </span>
                  ))}
                </div>
              )}
              {ms.map((m) => (
                <Link key={m.id} to={`/bahr/${m.id}`} className="meter-row" style={m.name === q ? { background: "#fbf0dc" } : undefined}>
                  <span>
                    <Urdu>{m.name}</Urdu>
                    <span className="tiny muted ltr" style={{ display: "block", lineHeight: 1.2 }}>
                      {m.roman}
                      {m.size && ` · ${SIZE_EN[m.size] ?? ""}`}
                      {m.kind !== "regular" && ` · ${m.kind}`}
                    </span>
                  </span>
                  <span className="row" style={{ gap: "0.5rem", justifyContent: "flex-end" }}>
                    {m.code && m.kind !== "special" ? <Rhythm code={m.pattern} small /> : <code className="tiny">{m.pattern}</code>}
                    {m.ghalib.length > 0 && <Chip tone="ink">{m.ghalib.length}</Chip>}
                  </span>
                </Link>
              ))}
            </div>
          );
        })}
      </div>
    </div>
  );
}
