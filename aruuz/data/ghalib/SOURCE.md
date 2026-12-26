# Ghalib dataset — source and license

`divan.json` holds the ghazals (غزلیات) of **Mirza Asadullah Khan Ghalib**'s Urdu divan.

- **Source:** Urdu Wikisource, [دیوان غالب/غزلیات](https://ur.wikisource.org/wiki/دیوان_غالب/غزلیات).
  The page revision of every source page is recorded in `divan.json` → `source.revisions`.
- **License:** Ghalib's poetry is in the public domain. The Wikisource transcription
  is © Urdu Wikisource contributors, available under
  [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). If you redistribute
  `divan.json` or a derivative of it, keep this attribution and the same license.
- **Rebuild:** `python scripts/fetch_ghalib.py`

## What is and isn't included

- Ghazal numbers follow Wikisource. Numbers 103 and 265 do not appear there, and the
  last ghazal is numbered 295 in the source (no 275–294).
- Editors' notes, variant readings from other manuscripts (e.g. "نسخۂ حمیدیہ میں مزید شعر")
  and qitʿa markers (ق) are kept per ghazal under `notes`, not as verse.
- Qasidas and masnavis are not included.
