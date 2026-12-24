import { useEffect, useLayoutEffect, useMemo, useRef, useState, type CSSProperties } from "react";
import { Link } from "react-router-dom";
import { api, useLoad } from "../lib/api";
import type { Atlas, DominantMeter, PoemView } from "../lib/types";
import { Feet } from "../components/Beats";
import { LineCard } from "../components/LineCard";
import { Urdu } from "../components/ui";
import "../components/lines.css";
import "./divan-page.css";
import "./scan.css";

const EXAMPLES: { by: string; name?: string; text: string }[] = [
  {
    by: "Ghalib",
    name: "ہزاروں خواہشیں",
    text: "ہزاروں خواہشیں ایسی کہ ہر خواہش پہ دم نکلے\nبہت نکلے مرے ارمان لیکن پھر بھی کم نکلے",
  },
  {
    by: "Ghalib",
    name: "دلِ ناداں",
    text: "دلِ ناداں تجھے ہوا کیا ہے\nآخر اس درد کی دوا کیا ہے",
  },
  {
    by: "Faiz",
    name: "گلوں میں رنگ بھرے",
    text: "گلوں میں رنگ بھرے بادِ نوبہار چلے\nچلے بھی آؤ کہ گلشن کا کاروبار چلے",
  },
  {
    by: "A broken line",
    text: "ہزاروں خواہشیں ایسی کہ ہر خواہش پہ دم نکلے\nہزاروں خواہشیں ایسی کہ ہر آسمان پہ دم نکلے",
  },
];

const STORE = "aruuz-studio-scan";

/** how many ems the longest line needs, so the writing is as large as its own lines allow */
function useWidest(text: string) {
  const [ready, setReady] = useState(false);
  const [wide, setWide] = useState(0);
  const pen = useRef<CanvasRenderingContext2D | null>(null);
  useEffect(() => {
    let alive = true;
    void document.fonts.load("50px Nastaliq", "دل").finally(() => alive && setReady(true));
    return () => {
      alive = false;
    };
  }, []);
  useLayoutEffect(() => {
    pen.current ??= document.createElement("canvas").getContext("2d");
    if (!pen.current) return;
    pen.current.font = "50px Nastaliq, serif";
    setWide(Math.max(...text.split("\n").map((l) => pen.current!.measureText(l).width / 50)));
  }, [text, ready]);
  return wide;
}

/** misras go in twos; a blank line in the text starts a new sher */
function inShers(text: string, count: number) {
  const out: number[][] = [];
  let i = 0;
  for (const stanza of text.split(/\n\s*\n/)) {
    const n = stanza.split("\n").filter((l) => l.trim()).length;
    for (let k = 0; k < n; k += 2) out.push(k + 1 < n ? [i + k, i + k + 1] : [i + k]);
    i += n;
  }
  if (i === count) return out;
  return Array.from({ length: Math.ceil(count / 2) }, (_, s) => [2 * s, 2 * s + 1].filter((k) => k < count));
}

// two meters can share a name, so the feet decide
function inAtlas(atlas: Atlas | null, name: string, dom?: DominantMeter) {
  const named = atlas?.meters.filter((m) => m.name === name) ?? [];
  return named.find((m) => m.code === dom?.feet.map((f) => f.code).join("")) ?? named[0];
}

export default function Scan() {
  const [text, setText] = useState(() => localStorage.getItem(STORE) ?? EXAMPLES[0].text);
  const [result, setResult] = useState<{ of: string; view: PoemView } | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);
  const [auto, setAuto] = useState(true);
  // the reader's choice; until then a sher or less comes open and a longer poem folded
  const [open, setOpen] = useState<{ all: boolean; turn: number } | null>(null);
  const ctrl = useRef<AbortController | null>(null);
  const atlas = useLoad(api.atlas, "atlas");
  const wide = useWidest(text);

  const run = (t: string) => {
    const body = t.trim();
    ctrl.current?.abort(); // or the answer for the old text would come back
    if (!body) {
      setBusy(false);
      setResult(null);
      setError(null);
      return;
    }
    const c = new AbortController();
    ctrl.current = c;
    setBusy(true);
    api.taqti(body, c.signal).then(
      (view) => {
        if (c.signal.aborted) return;
        setResult({ of: body, view });
        setError(null);
        setBusy(false);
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

  const lines = result?.view.lines ?? [];
  const dom = result?.view.dominant ?? null;
  const fits = lines.filter((l) => l.fits_dominant).length;
  const shers = useMemo(() => (result ? inShers(result.of, result.view.lines.length) : []), [result]);
  const meter = dom && inAtlas(atlas.data, dom.meter_name, dom);
  const to = dom && (meter ? `/bahr/${meter.id}` : `/bahr?q=${encodeURIComponent(dom.meter_name)}`);
  const pattern = dom?.feet.map((f, i) => f.code + (dom.caesura_after === i ? "+" : "/")).join("") ?? "";
  const old = busy || !!error || (result !== null && result.of !== text.trim());
  const shown = open?.all ?? lines.length <= 2;

  const meterName = (name: string) => {
    const m = inAtlas(atlas.data, name);
    return <Link to={m ? `/bahr/${m.id}` : `/bahr?q=${encodeURIComponent(name)}`}>{m ? m.roman : <Urdu>{name}</Urdu>}</Link>;
  };

  return (
    <div className="book">
      <section className="bk-top" aria-labelledby="sc-title">
        <div className="bk-in sc-top">
          <div className="sc-intro">
            <h1 id="sc-title">Scan</h1>
            <p id="sc-how">Write or paste Urdu verse, one misra to a line, and see its meter.</p>
          </div>

          <div className={`sc-poem ${text.split("\n").length > 2 ? "many" : ""}`} style={{ "--wide": (Math.max(wide, 9) + 0.95).toFixed(2) } as CSSProperties}>
            <div className="sc-field">
              {/* the same words behind the field give it its height */}
              <div className="sc-size" aria-hidden="true">
                {text || "\n"}{" "}
              </div>
              <textarea
                value={text}
                onChange={(e) => setText(e.target.value)}
                onKeyDown={(e) => {
                  if (e.key === "Enter" && (e.metaKey || e.ctrlKey)) run(text);
                }}
                dir="rtl"
                lang="ur"
                spellCheck={false}
                aria-label="Urdu poetry, one misra per line"
                aria-describedby="sc-how"
                placeholder="ایک مصرع فی سطر"
              />
            </div>
            <div className="sc-tools">
              <label>
                <input type="checkbox" checked={auto} onChange={(e) => setAuto(e.target.checked)} /> Scan as I type
              </label>
              <button className="sc-go" onClick={() => run(text)} disabled={!text.trim()}>
                Scan
              </button>
            </div>
          </div>

          <div className="sc-meter" aria-busy={busy}>
            {error ? (
              <p role="alert">
                The lines were not scanned. {error} <button onClick={() => run(text)}>Try again</button>
              </p>
            ) : dom && to ? (
              <div className={old ? "sc-old" : undefined}>
                <Link to={to} className="at-write" key={dom.meter_name + pattern} aria-label={dom.meter_roman}>
                  <Feet pattern={pattern} names={dom.feet.map((f) => f.name)} />
                </Link>
                <p role="status">
                  <Link to={to}>{dom.meter_roman}</Link>
                  <span>{fits < lines.length ? `${fits} of ${lines.length} lines fit` : lines.length === 1 ? "the line fits" : lines.length === 2 ? "both lines fit" : "every line fits"}</span>
                </p>
              </div>
            ) : result ? (
              <p role="status" className={old ? "sc-old" : undefined}>
                No one bahr covers {lines.length === 1 ? "this line" : "these lines"}. {lines.length > 1 && "Each line below shows what was found for it."}
              </p>
            ) : (
              busy && <p role="status">Scanning</p>
            )}
          </div>

          <ul className="sc-examples" aria-label="Examples">
            {EXAMPLES.map((ex) => (
              <li key={ex.text}>
                <button aria-pressed={text === ex.text} onClick={() => setText(ex.text)}>
                  {ex.by} {ex.name && <Urdu>{ex.name}</Urdu>}
                </button>
              </li>
            ))}
          </ul>
        </div>
      </section>

      {result && lines.length > 0 && (
        <section className="bk-list lines" aria-labelledby="sc-lines">
          <div className="bk-in">
            <div className="bk-bar">
              <h2 id="sc-lines">{lines.length === 1 ? "1 line" : `${lines.length} lines`}</h2>
              <button className="ln-all" aria-pressed={shown} onClick={() => setOpen({ all: !shown, turn: (open?.turn ?? 0) + 1 })}>
                {shown ? "Hide the scansion" : "Show the scansion"}
              </button>
            </div>
            <ol className={`ln-shers ${shers.length === 1 ? "sc-one" : ""} ${old ? "sc-old" : ""}`}>
              {shers.map((idx, s) => (
                <li key={s}>
                  {shers.length > 1 && <b>{s + 1}</b>}
                  <div>
                    {idx.map((i) => (
                      <LineCard key={`${i}-${lines[i].text}-${open?.turn ?? 0}`} line={lines[i]} index={i} dominantName={dom?.meter_name} defaultLevel={shown ? 1 : 0} />
                    ))}
                  </div>
                </li>
              ))}
            </ol>
            <p className="bk-source">
              {dom?.engine_choice && dom.engine_choice !== dom.meter_name && (
                <>This meter was chosen over {meterName(dom.engine_choice)} because more of the lines fit it. </>
              )}
              {dom?.variants && dom.variants.length > 0 && (
                <>
                  Poets may mix it with{" "}
                  {dom.variants.map((v, i) => (
                    <span key={v}>
                      {i > 0 && (i === dom.variants!.length - 1 ? " and " : ", ")}
                      {meterName(v)}
                    </span>
                  ))}
                  , by taskīn-e-ausat.{" "}
                </>
              )}
              Open a line to see it cut into feet. There, a blue bar marks a peg (watad) and a grey one a cord (sabab).
            </p>
          </div>
        </section>
      )}
    </div>
  );
}
