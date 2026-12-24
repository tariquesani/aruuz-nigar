import { useState, type ReactNode } from "react";
import { Link } from "react-router-dom";
import { Beats } from "../../components/Beats";
import { Urdu } from "../../components/ui";
import { api } from "../../lib/api";
import type { Atlas, DivanIndex, Meter } from "../../lib/types";

export interface TabProps {
  head: ReactNode;
  atlas: Atlas;
  divan: DivanIndex;
  labelledby: string;
}

export const plural = (n: number, one: string) => `${n} ${one}${n === 1 ? "" : "s"}`;
export const romanOf = (atlas: Atlas, bahr: string) => atlas.families.find((f) => f.bahr === bahr)?.roman.replace(/\s*\(.*\)$/, "") ?? bahr;

function More({ n, onClick }: { n: string; onClick: () => void }) {
  return (
    <button className="bk-more" onClick={onClick}>
      Show all {n}
    </button>
  );
}

/** meters as rows, the feet that matter here in blue */
export function MeterRows({ meters, first = 10 }: { meters: { m: Meter; moved: (foot: number) => boolean }[]; first?: number }) {
  const [all, setAll] = useState(false);
  return (
    <>
      <div className="at-bahr mt-near">
        <ul>
          {meters.slice(0, all ? undefined : first).map(({ m, moved }) => (
            <li key={m.id}>
              <Link to={`/bahr/${m.id}`}>
                <span>{m.roman}</span>
                <Beats code={m.pattern} />
                <span>{m.ghalib.length > 0 && `Ghalib, ${plural(m.ghalib.length, "ghazal")}`}</span>
                <Urdu>
                  {m.feet.map((f, i) => (
                    <span key={i} className={moved(i) ? "moved" : undefined}>
                      {f.name}{" "}
                    </span>
                  ))}
                </Urdu>
              </Link>
            </li>
          ))}
        </ul>
      </div>
      {!all && meters.length > first && <More n={`${meters.length} meters`} onClick={() => setAll(true)} />}
    </>
  );
}

export function GhazalRows({ meters, divan, first = 8 }: { meters: Meter[]; divan: DivanIndex; first?: number }) {
  const [all, setAll] = useState(false);
  const inMeter = new Map(meters.flatMap((m) => m.ghalib.map((n) => [n, m] as const)));
  const ghazals = divan.ghazals.filter((g) => inMeter.has(g.number));
  return (
    <>
      <div className="bk-rows">
        {ghazals.slice(0, all ? undefined : first).map((g) => (
          <Link key={g.number} to={`/ghalib/${g.number}`} className="bk-row" onPointerEnter={() => api.prefetchGhazal(g.number)}>
            <b>{g.number}</b>
            <span className="bk-meta">
              {inMeter.get(g.number)!.roman}
              <small>{plural(g.num_shers, "sher")}</small>
            </span>
            <span className="bk-misras" lang="ur" dir="rtl">
              <span>{g.matla[0]}</span>
              <span>{g.matla[1]}</span>
            </span>
          </Link>
        ))}
      </div>
      {!all && ghazals.length > first && <More n={`${ghazals.length} ghazals`} onClick={() => setAll(true)} />}
    </>
  );
}
