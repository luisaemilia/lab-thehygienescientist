# Source of both welcome labs

One master builds two sites:

| Site | Repository | Language | Market |
|---|---|---|---|
| https://lab.thehygienescientist.com | luisaemilia/lab-thehygienescientist | English | Saudi Arabia only (wayakit.sa, sa.wayakit.com) |
| https://lab.lacientificadehigiene.com | luisaemilia/lab-lacientificadehigiene | Spanish | Mexico only (wayakit.mx, mx.wayakit.com) |

- `app.template` holds design and logic. Do not edit it for content changes.
- `data/*.json` holds the content: `sources` (every study, numbered), `spots` (each point on the plans, with finding and protocol in ES and EN, citing sources as [n]), `scenes`, `products`, `product_map`, `pro_spots`, `business_links`, `quote_links`, `extra_points`.
- Build: clone both repositories side by side, then run `python3 source/build.py` from this repository. It writes `index.html` here and in `../lab-lacientificadehigiene`. Commit and push both.
- Content rules: every number carries its source; never recommend bleach or chlorine; no medical or food safety advice; products appear only where their own product page lists that use, and only in their own market.
- Printable kit: `python3 source/docs/make_docs.py` writes eight PDFs into `docs/` of each repository (EN in A4, ES in Letter) from the same data. `data/docs.json` lists them for the Checklist station. Rebuild the kit whenever `spots.json` or `sources.json` change.
