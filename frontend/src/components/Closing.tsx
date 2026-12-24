import { useMemo, useState } from "react";
import { Link } from "react-router-dom";
import { api, useLoad } from "../lib/api";
import type { DivanIndex } from "../lib/types";
import { LetteredSher, loadLetters, type Letters } from "./Lettering";
import "./closing.css";

/** The page opened on a sky brightening from night; it ends with the light going, and one more sher. */
export function Closing() {
  const divan = useLoad(api.divan, "divan");
  const letters = useLoad(loadLetters, "lettering");
  return (
    <section className="closing" aria-labelledby="closing-title">
      <div className="cl-sky" aria-hidden="true" />
      <div className="cl-in">{divan.data && letters.data && <LastSher divan={divan.data} letters={letters.data} />}</div>
    </section>
  );
}

function LastSher({ divan, letters }: { divan: DivanIndex; letters: Letters }) {
  // a shuffled deck, so no sher comes back before all the others have had their turn
  const deck = useMemo(() => {
    const drawn = new Map(letters.shers.map((s) => [s.n, s]));
    const d = divan.ghazals.flatMap((g) => {
      const lines = drawn.get(g.number)?.lines;
      return lines ? [{ g, lines }] : [];
    });
    for (let i = d.length - 1; i > 0; i--) {
      const j = Math.floor(Math.random() * (i + 1));
      [d[i], d[j]] = [d[j], d[i]];
    }
    return d;
  }, [divan, letters]);
  const [i, setI] = useState(0);
  const { g, lines } = deck[i % deck.length];
  const open = `/ghalib/${g.number}`;
  const prefetch = () => api.prefetchGhazal(g.number);

  return (
    <>
      <div className="cl-copy">
        <h2 id="closing-title">One more sher before you go.</h2>
        <p>
          Ghazal {g.number} has {g.num_shers} {g.num_shers === 1 ? "sher" : "shers"}
          {g.meter_roman && <> in {g.meter_roman}</>}.
        </p>
        <div className="cl-actions">
          <button type="button" onClick={() => setI(i + 1)}>
            Another sher
          </button>
          <Link to={open} onPointerEnter={prefetch} onFocus={prefetch}>
            Read and scan this ghazal
          </Link>
        </div>
      </div>
      <div className="cl-verse" aria-live="polite">
        <Link to={open} className="cl-sher" key={g.number} onPointerEnter={prefetch}>
          <span className="sr-only" lang="ur" dir="rtl">
            {g.matla[0]} {g.matla[1]}
          </span>
          <LetteredSher letters={letters} lines={lines} />
        </Link>
      </div>
    </>
  );
}
