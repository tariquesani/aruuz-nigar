import { useEffect, useRef, type KeyboardEvent } from "react";
import { Navigate, useSearchParams } from "react-router-dom";
import { api, useLoad } from "../lib/api";
import { GhalibMeters } from "./analysis/GhalibMeters";
import { MeterMap } from "./analysis/MeterMap";
import { ZihafLab } from "./analysis/ZihafLab";
import "./divan-page.css";
import "./atlas.css";
import "./single.css";
import "./analysis.css";

const TABS = [
  { key: "zihaf", label: "Zihafs", show: ZihafLab },
  { key: "map", label: "Meter map", show: MeterMap },
  { key: "ghalib", label: "Ghalib's meters", show: GhalibMeters },
];

export default function Analysis() {
  const atlas = useLoad(api.atlas, "atlas");
  const divan = useLoad(() => api.divan(), "divan");
  const [params, setParams] = useSearchParams();
  const asked = params.get("tab");
  const at = Math.max(0, TABS.findIndex((t) => t.key === asked));
  const byKey = useRef(false);
  useEffect(() => {
    if (byKey.current) document.getElementById(`an-tab-${TABS[at].key}`)?.focus();
    byKey.current = false;
  }, [at]);

  // the circles live in Learn now; old links land there
  if (asked === "circles") return <Navigate to="/learn#circles" replace />;

  const go = (i: number) => setParams({ tab: TABS[i].key }, { replace: true });
  const onKey = (e: KeyboardEvent) => {
    const to = { ArrowRight: (at + 1) % TABS.length, ArrowLeft: (at + TABS.length - 1) % TABS.length, Home: 0, End: TABS.length - 1 }[e.key];
    if (to === undefined) return;
    e.preventDefault();
    byKey.current = to !== at;
    go(to);
  };
  const head = (
    <div className="an-top">
      <h1>Analysis</h1>
      <div className="an-tabs" role="tablist" aria-label="Analysis" onKeyDown={onKey}>
        {TABS.map((t, i) => (
          <button key={t.key} id={`an-tab-${t.key}`} role="tab" aria-selected={i === at} aria-controls="an-panel" tabIndex={i === at ? 0 : -1} onClick={() => go(i)}>
            {t.label}
          </button>
        ))}
      </div>
    </div>
  );

  const failed = atlas.error ? atlas : divan.error ? divan : null;
  if (!atlas.data || !divan.data)
    return (
      <section className="bk-top" aria-busy={!failed}>
        <div className="bk-in">
          {head}
          <div className="an-wait bk-wait" id="an-panel" role="tabpanel" aria-labelledby={`an-tab-${TABS[at].key}`}>
            {failed ? (
              <p role="alert">
                The analysis did not load. {failed.error} <button onClick={failed.retry}>Try again</button>
              </p>
            ) : (
              <p>Loading the meters</p>
            )}
          </div>
        </div>
      </section>
    );
  const Show = TABS[at].show;
  return <Show head={head} atlas={atlas.data} divan={divan.data} labelledby={`an-tab-${TABS[at].key}`} />;
}
