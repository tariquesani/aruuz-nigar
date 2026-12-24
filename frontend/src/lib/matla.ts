/**
 * The opening sher of Ghalib's divan (ghazal 1) with the scansion the engine gives it. Both lines
 * are Ramal Musamman Maḥdhūf. Each word lists the weights of its syllables.
 */
interface MatlaWord {
  text: string;
  code: string;
}

export const MATLA: MatlaWord[][] = [
  [
    { text: "نقش", code: "=-" },
    { text: "فریادی", code: "===" },
    { text: "ہے", code: "-" },
    { text: "کس", code: "=" },
    { text: "کی", code: "=" },
    { text: "شوخئ", code: "=-=" },
    { text: "تحریر", code: "==-" },
    { text: "کا", code: "=" },
  ],
  [
    { text: "کاغذی", code: "=-=" },
    { text: "ہے", code: "=" },
    { text: "پیرہن", code: "=-=" },
    { text: "ہر", code: "=" },
    { text: "پیکرِ", code: "=-=" },
    { text: "تصویر", code: "==-" },
    { text: "کا", code: "=" },
  ],
];

export interface MatlaBeat {
  line: number;
  word: number;
  long: boolean;
}

/** Every syllable of the sher in reading order. */
export const SHER_BEATS: MatlaBeat[] = MATLA.flatMap((words, line) =>
  words.flatMap((w, word) => [...w.code].map((c) => ({ line, word, long: c === "=" }))),
);

const FEET = [4, 4, 4, 3];
const footEnds = new Set(FEET.map((_, i) => FEET.slice(0, i + 1).reduce((a, b) => a + b) - 1));

/** The first line alone, for the header's scroll line; `ends` marks the last beat of a foot. */
export const MATLA_BEATS = SHER_BEATS.filter((b) => b.line === 0).map((b, i) => ({ long: b.long, ends: footEnds.has(i) }));
