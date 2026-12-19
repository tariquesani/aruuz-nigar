import type { Circle } from "../lib/types";

const UNIT_COLOR: Record<string, string> = { W: "var(--wm)", F: "var(--wf)", S: "var(--sk)", T: "var(--ss)" };

export function Ring({ circle, start }: { circle: Circle; start: number }) {
  const R = 150;
  const C = 190;
  const n = circle.units.length;
  // each unit gets an arc proportional to its letters: pegs 3, light cord 2, heavy cord 2
  const weights = circle.units.map((u) => (u.unit === "S" ? 2 : u.unit === "T" ? 2 : 3));
  const total = weights.reduce((a, b) => a + b, 0);
  const angles: number[] = [];
  let acc = 0;
  for (const w of weights) {
    angles.push(acc);
    acc += (w / total) * 360;
  }
  const rotation = -(angles[start] + ((weights[start] / total) * 360) / 2);
  const arc = (a0: number, a1: number, r: number) => {
    const rad = (d: number) => ((d - 90) * Math.PI) / 180;
    const p = (d: number) => [C + r * Math.cos(rad(d)), C + r * Math.sin(rad(d))];
    const [x0, y0] = p(a0);
    const [x1, y1] = p(a1);
    return `M ${x0} ${y0} A ${r} ${r} 0 ${a1 - a0 > 180 ? 1 : 0} 1 ${x1} ${y1}`;
  };
  return (
    <svg viewBox="0 0 380 380" style={{ width: "100%", maxWidth: 420 }} role="img" aria-label={`The circle ${circle.roman}`}>
      <circle cx={C} cy={C} r={R + 26} fill="#fbf5e8" stroke="var(--line)" />
      <g style={{ transform: `rotate(${rotation}deg)`, transformOrigin: `${C}px ${C}px`, transition: "transform 0.7s cubic-bezier(.4,1.4,.5,1)" }}>
        {circle.units.map((u, i) => {
          const a0 = angles[i] + 1.5;
          const a1 = angles[i] + (weights[i] / total) * 360 - 1.5;
          const mid = (a0 + a1) / 2;
          const rad = ((mid - 90) * Math.PI) / 180;
          const lx = C + (R - 38) * Math.cos(rad);
          const ly = C + (R - 38) * Math.sin(rad);
          return (
            <g key={i}>
              <path d={arc(a0, a1, R)} stroke={UNIT_COLOR[u.unit]} strokeWidth={i === start ? 30 : 22} fill="none" strokeLinecap="butt" opacity={i === start ? 1 : 0.85} />
              <text x={lx} y={ly} textAnchor="middle" dominantBaseline="middle" fontSize="16" fontWeight="700" fill="var(--ink)" fontFamily="ui-monospace, monospace" style={{ transform: `rotate(${-rotation}deg)`, transformOrigin: `${lx}px ${ly}px`, transition: "transform 0.7s" }}>
                {u.code}
              </text>
            </g>
          );
        })}
      </g>
      <path d={`M ${C} ${C - R - 30} l -9 -14 h 18 z`} fill="var(--accent)" />
      <text x={C} y={C - 8} textAnchor="middle" fontFamily="var(--urdu)" fontSize="26" fill="var(--ink)">
        {circle.name}
      </text>
      <text x={C} y={C + 26} textAnchor="middle" fontSize="12" fill="var(--ink-3)">
        {n} units · read from the arrow
      </text>
    </svg>
  );
}
