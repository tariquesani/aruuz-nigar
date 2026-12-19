# Other poets — source and license

Each folder holds one poet's ghazals (`divan.json`), scanned by
`scripts/precompute_poets.py`.

## Committed (public domain)

- **Iqbal:** 98 ghazals picked out of the full Kulliyat-e-Iqbal (Bang-e-Dara,
  Bal-e-Jibril, Zarb-e-Kalim, Armaghan-e-Hijaz Urdu) by
  `scripts/import_iqbal_kulliyat.py`. Source:
  [Allama Iqbal Poetry (Kulliyat-e-Iqbal)](https://huggingface.co/datasets/muneebable/Allama_Iqbal_Poetry-Kulliyat_e_qbal).
  Ghazals are found by their rhyme (matla plus every second misra), so a few
  ghazals with irregular layout may be missing.
- **Mir Taqi Mir, Dagh Dehlvi, Bahadur Shah Zafar, Akbar Allahabadi, Altaf Hussain
  Hali, Wali Dakhani:** about 50 ghazals each from
  [urdu_ghazals_rekhta](https://github.com/amir9ume/urdu_ghazals_rekhta) (MIT),
  imported by `scripts/import_rekhta_poets.py`. Credit for the transcriptions
  belongs to the Rekhta Foundation. No typed (non-OCR) full divan of Mir was
  found; the archive.org copies are OCR and unreadable.

## Local only (not committed)

Faiz, Faraz, Jaun Elia, Parveen Shakir, Firaq, Jigar, Habib Jalib, Nida Fazli,
Sahir, Waseem Barelvi, Mohsin Naqvi, Jaan Nisar Akhtar and Javed Akhtar are
still under copyright. `python scripts/import_rekhta_poets.py <dataset.zip> --local`
imports them for study on your own machine; their folders are in `.gitignore`
and their `poet.local_only` flag shows a "local only" chip in the studio.

The texts carry few diacritics, so an izafat zer is often not marked; the
studio guesses one when a line fits no other way and asks readers to confirm.
