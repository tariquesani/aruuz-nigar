import { Link } from "react-router-dom";
import { api, useLoad } from "../lib/api";
import { bahrColor, pct } from "../lib/prosody";
import { Rhythm, Urdu } from "../components/ui";

export default function Home() {
  const divan = useLoad(api.divan, "divan");
  const byBahr = new Map<string, number>();
  for (const g of divan.data?.ghazals ?? []) byBahr.set(g.bahr || "—", (byBahr.get(g.bahr || "—") ?? 0) + 1);
  const top = [...byBahr.entries()].sort((a, b) => b[1] - a[1]).slice(0, 6);
  const max = top[0]?.[1] ?? 1;
  const t = divan.data?.totals;

  return (
    <div className="fade-in">
      <section className="hero">
        <div className="eyebrow" style={{ color: "#d9b98a" }}>
          ʿarūḍ · the measure of Urdu verse
        </div>
        <h1>See the meter inside the line.</h1>
        <Urdu as="p" className="verse">
          دلِ ناداں تجھے ہوا کیا ہے
        </Urdu>
        <div className="row" style={{ margin: "0.2rem 0 1rem" }}>
          <Rhythm code="=-==/-=-=/==" />
          <span className="small" style={{ color: "#e6d6bf" }}>
            فاعلاتن مفاعلن فعلن · Khafīf, six feet
          </span>
        </div>
        <p>
          Scan a line and the studio lays its syllables under the classical feet, shows the cords and pegs each
          foot is made of, and names the word that breaks a line that does not fit. Browse all of Ghalib's divan
          by bahr, and see how every meter is derived from Khalil's circles.
        </p>
        <div className="row">
          <Link to="/scan" className="btn primary" style={{ background: "#f7efe2", color: "#2b2118" }}>
            Scan a poem
          </Link>
          <Link to="/ghalib" className="btn" style={{ background: "transparent", color: "#f7efe2", borderColor: "#8c6a4a" }}>
            Open Ghalib's divan
          </Link>
        </div>
        {t && (
          <div className="stats">
            <div className="stat">
              <b>{t.ghazals}</b>
              <span>ghazals</span>
            </div>
            <div className="stat">
              <b>{t.shers.toLocaleString()}</b>
              <span>shers</span>
            </div>
            <div className="stat">
              <b>{pct(t.lines_fit, t.lines)}%</b>
              <span>lines in their bahr</span>
            </div>
            <div className="stat">
              <b>{byBahr.size}</b>
              <span>bahrs used</span>
            </div>
          </div>
        )}
      </section>

      <div className="grid grid-3">
        <Link to="/scan" className="card link">
          <div className="eyebrow">Scan</div>
          <h3>Classical taqti, layer by layer</h3>
          <p className="muted small">
            The rhythm at a glance, then feet with their letters, then moving and still letters and each word's
            weight. Misfit lines point to the word at fault.
          </p>
        </Link>
        <Link to="/ghalib" className="card link">
          <div className="eyebrow">Ghalib</div>
          <h3>The divan, scanned in full</h3>
          <p className="muted small">
            Every ghazal with its bahr, radeef and qafiya marked, and a map of the whole divan coloured by meter.
          </p>
        </Link>
        <Link to="/bahr" className="card link">
          <div className="eyebrow">Bahr atlas</div>
          <h3>Every meter the engine knows</h3>
          <p className="muted small">
            152 meters in 23 bahrs, each derived foot by foot from its sound form, with Ghalib's ghazals in it.
          </p>
        </Link>
        <Link to="/analysis" className="card link">
          <div className="eyebrow">Analysis</div>
          <h3>Circles, zihafs and the meter map</h3>
          <p className="muted small">
            Rotate Khalil's five circles, try every zihaf on a foot, and explore how the meters connect.
          </p>
        </Link>
        <div className="card">
          <div className="eyebrow">Ghalib's favourite bahrs</div>
          {divan.loading && <div className="skeleton" style={{ height: 120, marginTop: 8 }} />}
          {top.map(([b, n]) => (
            <div key={b} className="hbar" style={{ gridTemplateColumns: "70px 1fr 30px" }}>
              <Urdu className="label">{b}</Urdu>
              <div className="track">
                <div className="fill" style={{ width: `${(100 * n) / max}%`, background: bahrColor(b) }} />
              </div>
              <span className="val">{n}</span>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
