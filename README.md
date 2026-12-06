# Anaesthesia digest

Installable web app summarising each month's issues of five anaesthesia journals
(Anaesthesia, BJA, Anesthesiology, EJA, Anesthesia & Analgesia). Live at
https://anaes-digest.netlify.app

- `site/` – the published app (Netlify publishes this folder; see `netlify.toml`).
- `src/digest-YYYY-MM.md` – each month's digest text.
- `src/site_template.html` and `src/build_site.py` – turn a digest into `site/index.html`.
