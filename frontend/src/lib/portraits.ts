import akbar from "../assets/poets/akbar.webp";
import dagh from "../assets/poets/dagh.webp";
import ghalib from "../assets/poets/ghalib.webp";
import hali from "../assets/poets/hali.webp";
import iqbal from "../assets/poets/iqbal.webp";
import mir from "../assets/poets/mir.webp";
import wali from "../assets/poets/wali.webp";
import zafar from "../assets/poets/zafar.webp";

/** Public-domain pictures from Wikimedia Commons; src/assets/poets/SOURCE.md has the details. */
export const PORTRAITS: Record<string, { src: string; pen: string; about: string; file: string }> = {
  wali: { src: wali, pen: "Wali", about: "a drawing", file: "Wali_Mohammed_Wali_New.svg" },
  mir: { src: mir, pen: "Mir", about: "a painting of 1786", file: "Mir_Taqi_Mir_1786.jpg" },
  zafar: { src: zafar, pen: "Zafar", about: "a painting of 1844, British Library", file: "Reminiscences_of_Imperial_Delhi_Portrait_of_the_Emperor_Bahadur_Shah_II.png" },
  ghalib: { src: ghalib, pen: "Ghalib", about: "a photograph of 1869", file: "Mirza_Ghalib.JPG" },
  dagh: { src: dagh, pen: "Dagh", about: "a photograph from before 1905", file: "DaghDehlviAPoet.jpg" },
  hali: { src: hali, pen: "Hali", about: "a photograph", file: "AltafHussainhali.jpg" },
  akbar: { src: akbar, pen: "Akbar", about: "a photograph from before 1921", file: "Akbar_Allahabadi.jpg" },
  iqbal: { src: iqbal, pen: "Iqbal", about: "a photograph of 1931", file: "Muhammad_Iqbal_in_1931.jpg" },
};
