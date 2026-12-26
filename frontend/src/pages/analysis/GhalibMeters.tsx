import { useMemo, useState, type CSSProperties } from "react";
import { Link } from "react-router-dom";
import { Beats } from "../../components/Beats";
import { Urdu } from "../../components/ui";
import { pct } from "../../lib/prosody";
import { plural, romanOf, type TabProps } from "./parts";

/** What Ghalib used: line lengths, bahrs, and each of his meters. Meters are matched by id, since some share a name. */
export function GhalibMeters({ head, atlas, divan, labelledby }: TabProps) {
  const { used, lengths, uncounted, bahrs, most } = useMemo(() => {
    const ghazal = new Map(divan.ghazals.map((g) => [g.number, g]));
    const used = atlas.meters
      .filter((m) => m.ghalib.length)
      .map((m) => {
        const own = m.ghalib.flatMap((n) => ghazal.get(n) ?? []);
        const sum = (k: "lines_fit" | "num_lines") => own.reduce((a, g) => a + g[k], 0);
        return { m, n: m.ghalib.length, fit: sum("lines_fit") / Math.max(1, sum("num_lines")) };
      })
      .sort((a, b) => b.n - a.n);
    const counted = used.filter((u) => u.m.syllables);
    const all = counted.map((u) => u.m.syllables!);
    const low = Math.min(...all);
    const lengths = Array.from({ length: Math.max(...all) - low + 1 }, (_, i) => {
      const its = counted.filter((u) => u.m.syllables === low + i);
      const by = new Map<string, number>();
      for (const u of its) by.set(u.m.bahr, (by.get(u.m.bahr) ?? 0) + u.n);
      return { syllables: low + i, n: its.reduce((a, u) => a + u.n, 0), by: [...by].sort((a, b) => b[1] - a[1]) };
    });
    const by = new Map<string, { six: number; eight: number }>();
    for (const g of divan.ghazals) {
      const row = by.get(g.bahr) ?? { six: 0, eight: 0 };
      row[g.size === "مسدس" ? "six" : "eight"] += 1;
      by.set(g.bahr, row);
    }
    const bahrs = [...by].sort((a, b) => b[1].six + b[1].eight - a[1].six - a[1].eight);
    return { used, lengths, uncounted: used.filter((u) => !u.m.syllables).reduce((a, u) => a + u.n, 0), bahrs, most: Math.max(...bahrs.flatMap(([, r]) => [r.six, r.eight])) };
  }, [atlas, divan]);
  const top = lengths.reduce((a, b) => (b.n > a.n ? b : a));
  const [picked, setPicked] = useState(top.syllables);
  const [over, setOver] = useState<number | null>(null);
  const now = lengths.find((l) => l.syllables === (over ?? picked)) ?? top;

  const shade = (n: number): CSSProperties | undefined => (n ? { backgroundColor: `color-mix(in oklab, #24479e ${Math.round(12 + 88 * (n / most) ** 1.5)}%, #fff)`, color: n / most > 0.8 ? "#fff" : "#141b2e" } : undefined);

  return (
    <div className="book">
      <section className="bk-top">
        <div className="bk-in">
          {head}
          <div id="an-panel" role="tabpanel" aria-labelledby={labelledby} className="an-panel">
            <div className="at-head an-wide">
              <div>
                <p>
                  Ghalib wrote in {used.length} of the {atlas.meters.length} meters. Here are his ghazals by the length of their line.
                </p>
                <div className="an-len" aria-live="polite">
                  <b>{now.syllables} syllables</b>
                  <span>{now.n ? plural(now.n, "ghazal") : "no ghazals"}</span>
                  <dl>
                    {now.by.map(([bahr, n]) => (
                      <div key={bahr}>
                        <dt>{romanOf(atlas, bahr)}</dt>
                        <dd>{n}</dd>
                      </div>
                    ))}
                  </dl>
                </div>
              </div>
              <div className="an-cols" style={{ "--most": top.n } as CSSProperties} onPointerLeave={() => setOver(null)}>
                {lengths.map((l) => (
                  <button
                    key={l.syllables}
                    aria-pressed={l === now}
                    aria-label={`${l.syllables} syllables, ${plural(l.n, "ghazal")}`}
                    onPointerEnter={(e) => e.pointerType === "mouse" && setOver(l.syllables)}
                    onFocus={() => setPicked(l.syllables)}
                    onClick={() => setPicked(l.syllables)}
                  >
                    <span>{l.n || ""}</span>
                    <i style={{ "--n": l.n } as CSSProperties} />
                    <b>{l.syllables}</b>
                  </button>
                ))}
              </div>
            </div>
          </div>
        </div>
      </section>
      <section className="bk-list" aria-label="Bahrs and meters">
        <div className="bk-in an-two">
          <div>
            <h2 className="mt-h2">His bahrs</h2>
            <table className="an-heat">
              <thead>
                <tr>
                  <th scope="col">
                    <span className="sr-only">Bahr</span>
                  </th>
                  <th scope="col">Three feet</th>
                  <th scope="col">Four feet</th>
                </tr>
              </thead>
              <tbody>
                {bahrs.map(([bahr, r]) => (
                  <tr key={bahr}>
                    <th scope="row">
                      <Link to={`/ghalib?bahr=${encodeURIComponent(bahr)}`}>
                        {romanOf(atlas, bahr)} <Urdu>{bahr}</Urdu>
                      </Link>
                    </th>
                    <td style={shade(r.six)}>{r.six || ""}</td>
                    <td style={shade(r.eight)}>{r.eight || ""}</td>
                  </tr>
                ))}
              </tbody>
            </table>
            {uncounted > 0 && <p className="bk-source">{uncounted} ghazals are in meters that are free in their number of syllables, so the chart above leaves them out.</p>}
          </div>
          <div>
            <h2 className="mt-h2">His {used.length} meters</h2>
            <ul className="an-used">
              {used.map(({ m, n, fit }) => (
                <li key={m.id}>
                  <Link to={`/bahr/${m.id}`}>
                    <span>{m.roman}</span>
                    <Beats code={m.pattern} />
                    <span className="an-bar">
                      <i style={{ width: `${(100 * n) / used[0].n}%` }} />
                      <b>{n}</b>
                    </span>
                    <span>{pct(fit, 1)}% fit</span>
                  </Link>
                </li>
              ))}
            </ul>
            <p className="bk-source">Fit is the share of lines this engine can scan in the meter. A low number means words it still reads wrongly, not a fault of Ghalib's.</p>
          </div>
        </div>
      </section>
    </div>
  );
}
