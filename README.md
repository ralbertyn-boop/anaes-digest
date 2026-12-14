# Anaesthesia digest

Installable web app summarising each month's issues of five anaesthesia journals
(Anaesthesia, BJA, Anesthesiology, EJA, Anesthesia & Analgesia). Live at
https://anaes-digest.netlify.app

- `site/` – the published app (Netlify publishes this folder; see `netlify.toml`).
- `src/digest-YYYY-MM.md` – each month's digest text.
- `src/site_template.html` and `src/build_site.py` – turn a digest into `site/index.html`.

## Critical care digest (`icu/`)

A second app with the same design covering five intensive care journals (Intensive Care
Medicine, AJRCCM, Critical Care Medicine, Critical Care, Annals of Intensive Care) plus
critical care articles in NEJM and The Lancet. Published at https://anaes-digest.netlify.app/icu/ (the build mirrors `icu/site` into
`site/icu`). Rebuild with: `cd icu && python3 src/build_site.py src/digest-YYYY-MM.md`
