import { useMemo, useState } from "react";
import { Beats, Feet } from "../../components/Beats";
import { Urdu } from "../../components/ui";
import type { Meter, ZihafFoot } from "../../lib/types";
import { GhazalRows, MeterRows, plural, type TabProps } from "./parts";

type Form = ZihafFoot["variants"][number] & { meters: Meter[] };

/** a form the engine has no name for is listed by its code; its name is then at the end of the note */
const nameOf = (v: Form) => (/[=-]/.test(v.foot) ? (v.what.split("→").pop() ?? v.foot).trim() : v.foot);
/** "drop the final cord", "kharm + kaff"; some notes only spell out the result, which is already on screen */
const sayOf = (v: Form) => {
  const [say, result] = v.what.split(":");
  return result ? say : "";
};

/** A sound foot, and what each zihaf makes of it. */
export function ZihafLab({ head, atlas, divan, labelledby }: TabProps) {
  const [fi, setFi] = useState(0);
  const [picked, setPicked] = useState(0);
  const [over, setOver] = useState<number | null>(null);
  const foot = atlas.zihafs[fi];
  const forms = useMemo(() => {
    const uses = (code: string) => atlas.meters.filter((m) => m.derivation.some((d) => d.sound_code === foot.code && d.code === code)).sort((a, b) => b.ghalib.length - a.ghalib.length);
    return foot.variants.map((v): Form => ({ ...v, meters: uses(v.code) })).sort((a, b) => Number(b.meters.length > 0) - Number(a.meters.length > 0));
  }, [atlas, foot]);

  const now = forms[over ?? picked];
  const pick = forms[picked];
  const ghazals = (v: Form) => v.meters.reduce((n, m) => n + m.ghalib.length, 0);

  return (
    <div className="book">
      <section className="bk-top">
        <div className="bk-in">
          {head}
          <div id="an-panel" role="tabpanel" aria-labelledby={labelledby} className="an-panel">
            <div className="an-sound" role="group" aria-label="Sound foot">
              {atlas.zihafs.map((z, i) => (
                <button key={z.code} aria-pressed={i === fi} onClick={() => (setFi(i), setPicked(0), setOver(null))}>
                  <Urdu>{z.foot}</Urdu>
                </button>
              ))}
            </div>
            <div className="at-head an-hero">
              <div>
                <p>Pick a foot, then a zihaf: a change poets are allowed to make to it.</p>
              </div>
              <div className="at-hero">
                <div className="an-pair">
                  <Feet key={foot.code} pattern={`${foot.code}/${now.code}`} names={[foot.foot, nameOf(now)]} was={[null, { sound: now.zihaf, zihaf: now.roman }]} />
                </div>
                <p className="an-say" aria-live="polite">
                  {sayOf(now) && <b>{sayOf(now)}</b>}
                  <span>{now.meters.length ? `${plural(now.meters.length, "meter")}, ${plural(ghazals(now), "ghazal")} by Ghalib` : "No meter in the atlas uses it"}</span>
                </p>
              </div>
            </div>
            <div className="an-forms" role="group" aria-label={`Forms of ${foot.foot}`} onPointerLeave={() => setOver(null)}>
              {forms.map((v, i) => (
                <button
                  key={v.zihaf}
                  className={v.meters.length ? undefined : "unused"}
                  aria-pressed={i === picked}
                  onPointerEnter={(e) => e.pointerType === "mouse" && setOver(i)}
                  onClick={() => (setPicked(i), setOver(null))}
                >
                  <Urdu>{nameOf(v)}</Urdu>
                  <Beats code={v.code} />
                  <span>{v.roman}</span>
                </button>
              ))}
            </div>
          </div>
        </div>
      </section>
      <section className="bk-list" aria-label="Where this form is used">
        <div className="bk-in" key={foot.code + pick.zihaf}>
          <h2 className="mt-h2">
            {pick.meters.length ? plural(pick.meters.length, "meter") : "No meter"} with {pick.roman} of <Urdu>{foot.foot}</Urdu>
          </h2>
          {pick.meters.length > 0 ? (
            <MeterRows meters={pick.meters.map((m) => ({ m, moved: (i: number) => m.derivation[i]?.sound_code === foot.code && m.derivation[i]?.code === pick.code }))} />
          ) : (
            <p className="bk-none">The rule books allow this form, but none of the atlas's meters use it.</p>
          )}
          {ghazals(pick) > 0 && (
            <>
              <h2 className="mt-h2">{ghazals(pick) === 1 ? "Ghalib's one ghazal in them" : `Ghalib's ${ghazals(pick)} ghazals in them`}</h2>
              <GhazalRows meters={pick.meters} divan={divan} />
            </>
          )}
        </div>
      </section>
    </div>
  );
}
