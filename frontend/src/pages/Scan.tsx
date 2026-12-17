import { useEffect, useMemo, useRef, useState } from "react";
import { Link } from "react-router-dom";
import { api } from "../lib/api";
import type { PoemView } from "../lib/types";
import { LineCard } from "../components/LineCard";
import { Chip, ErrorBox, Loading, Rhythm, RhythmLegend, UnitChips, UnitLegend, Urdu } from "../components/ui";

const EXAMPLES: { label: string; text: string }[] = [
  {
    label: "Ghalib · ہزاروں خواہشیں",
    text: "ہزاروں خواہشیں ایسی کہ ہر خواہش پہ دم نکلے\nبہت نکلے مرے ارمان لیکن پھر بھی کم نکلے",
  },
  {
    label: "Ghalib · دلِ ناداں",
    text: "دلِ ناداں تجھے ہوا کیا ہے\nآخر اس درد کی دوا کیا ہے",
  },
  {
    label: "Faiz · گلوں میں رنگ بھرے",
    text: "گلوں میں رنگ بھرے بادِ نوبہار چلے\nچلے بھی آؤ کہ گلشن کا کاروبار چلے",
  },
  {
    label: "A broken line",
    text: "ہزاروں خواہشیں ایسی کہ ہر خواہش پہ دم نکلے\nہزاروں خواہشیں ایسی کہ ہر آسمان پہ دم نکلے",
  },
];

const STORE = "aruuz-studio-scan";

export default function Scan() {
  const [text, setText] = useState(() => localStorage.getItem(STORE) ?? EXAMPLES[0].text);
  const [result, setResult] = useState<PoemView | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);
  const [auto, setAuto] = useState(true);
  const [ms, setMs] = useState<number | null>(null);
  const ctrl = useRef<AbortController | null>(null);

  const run = (t: string) => {
    const body = t.trim();
    if (!body) {
      ctrl.current?.abort(); // or the answer for the old text would come back
      setBusy(false);
      setResult(null);
      setError(null);
      return;
    }
    ctrl.current?.abort();
    const c = new AbortController();
    ctrl.current = c;
    setBusy(true);
    const t0 = performance.now();
    api.taqti(body, c.signal).then(
      (r) => {
        if (c.signal.aborted) return;
        setResult(r);
        setError(null);
        setBusy(false);
        setMs(Math.round(performance.now() - t0));
      },
      (e: unknown) => {
        if (c.signal.aborted) return;
        setError(e instanceof Error ? e.message : String(e));
        setBusy(false);
      },
    );
  };

  // scan as the poem is typed, after a short pause
  useEffect(() => {
    localStorage.setItem(STORE, text);
    if (!auto) return;
    const id = window.setTimeout(() => run(text), 550);
    return () => window.clearTimeout(id);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [text, auto]);

  const dom = result?.dominant ?? null;
  const fitCount = useMemo(() => result?.lines.filter((l) => l.fits_dominant).length ?? 0, [result]);
  const domCode = dom ? dom.feet.map((f) => f.code).join("/") : "";

  return (
    <div className="fade-in">
      <div className="spread">
        <div>
          <h1>Scan</h1>
          <p className="muted">Type or paste up to 40 lines of Urdu verse. Each line is a card: click it to open its taqti.</p>
        </div>
        <label className="row small muted" style={{ gap: "0.4rem" }}>
          <input type="checkbox" checked={auto} onChange={(e) => setAuto(e.target.checked)} /> scan as I type
        </label>
      </div>

      <div className="card stack">
        <textarea
          className="urdu-input"
          value={text}
          onChange={(e) => setText(e.target.value)}
          dir="rtl"
          lang="ur"
          aria-label="Urdu poetry, one misra per line"
          placeholder="ایک مصرع فی سطر"
        />
        <div className="spread">
          <div className="row" style={{ gap: "0.4rem" }}>
            {EXAMPLES.map((ex) => (
              <button key={ex.label} className="btn ghost small" onClick={() => setText(ex.text)}>
                {ex.label}
              </button>
            ))}
          </div>
          <div className="row">
            {busy && <span className="spinner" aria-label="Scanning" />}
            {ms !== null && !busy && <span className="muted tiny">{ms} ms</span>}
            <button className="btn primary" onClick={() => run(text)} disabled={busy}>
              Scan
            </button>
          </div>
        </div>
      </div>

      {error && (
        <div style={{ marginTop: "1rem" }}>
          <ErrorBox error={error} retry={() => run(text)} />
        </div>
      )}

      {!result && !error && busy && (
        <div style={{ marginTop: "1rem" }}>
          <Loading label="Scanning" />
        </div>
      )}

      {result && (
        <div className="stack" style={{ marginTop: "1.2rem", opacity: busy ? 0.6 : 1, transition: "opacity 0.2s" }}>
          {dom ? (
            <div className="card fade-in">
              <div className="spread">
                <div>
                  <div className="eyebrow">The poem's bahr</div>
                  <Urdu className="" >
                    <span style={{ fontSize: "1.45rem" }}>{dom.meter_name}</span>
                  </Urdu>{" "}
                  <span className="muted">{dom.meter_roman}</span>
                </div>
                <Chip tone={fitCount === result.lines.length ? "ok" : "warn"}>
                  {fitCount} / {result.lines.length} lines fit
                </Chip>
              </div>
              <div className="row" style={{ justifyContent: "flex-end", margin: "0.3rem 0 0.6rem" }}>
                <Rhythm code={domCode} />
              </div>
              <div className="taqti" dir="rtl">
                {dom.feet.map((f, i) => (
                  <div key={i} className={`t-foot ${dom.caesura_after === i ? "caesura" : ""}`} style={{ minWidth: 110 }}>
                    <div className="t-foot-name">{f.name}</div>
                    <div style={{ textAlign: "center" }}>
                      <UnitChips parts={f.parts} />
                    </div>
                  </div>
                ))}
              </div>
              <div className="spread small">
                <div className="muted">
                  {dom.variants && dom.variants.length > 0 && (
                    <>
                      Variants allowed by تسکینِ اوسط:{" "}
                      {dom.variants.map((v) => (
                        <Urdu key={v} className="chip outline">
                          {v}
                        </Urdu>
                      ))}
                    </>
                  )}
                  {dom.engine_choice && dom.engine_choice !== dom.meter_name && (
                    <span> · chosen over <Urdu>{dom.engine_choice}</Urdu> because more lines fit</span>
                  )}
                </div>
                <Link to={`/bahr?q=${encodeURIComponent(dom.meter_name)}`}>Open in the bahr atlas →</Link>
              </div>
            </div>
          ) : (
            <div className="note">No single bahr covers these lines. Open a line to see what the engine found for it.</div>
          )}

          <div className="stack" style={{ gap: "0.5rem" }}>
            {result.lines.map((l, i) => (
              <LineCard key={`${i}-${l.text}`} line={l} index={i} dominantName={dom?.meter_name} defaultLevel={result.lines.length <= 2 ? 1 : 0} />
            ))}
          </div>

          <div className="card stack small">
            <RhythmLegend />
            <UnitLegend />
          </div>
        </div>
      )}
    </div>
  );
}
