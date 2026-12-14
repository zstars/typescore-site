# TypeScore site

Public articles for TypeScore (Android typing speed test), at https://zstars.github.io/typescore-site/ (GitHub Pages
from `main`). No domain yet: Luis postponed buying typescore.app (9 Dec 2026).

| Path | What it is |
|---|---|
| `index.html`, `<lang>/index.html` | Home pages (English at the root; the other 39 languages in their folder): list of articles and the Google Play link |
| `<slug>/`, `<lang>/<slug>/` | Articles, generated (see below) |
| `site.css`, `icon-192.png`, `feature-*.png` | Style, icon and share images (from the app repository's `play/graphics`) |
| `sitemap.xml` | Generated with the articles; submitted in Search Console |
| `google03d971c0141f7b35.html` | Search Console ownership file (URL-prefix property, personal Google account): do not remove |

## Articles

Sources are in `_src/<lang>/*.html` (Jekyll ignores `_src`). Each starts with `key: value` lines (`title`,
`description`, `h1`, `lead`, `order`, `pair` = slug of the same article in English), then `---`, then the HTML body.
The site texts of each language other than en/es (call to action, home page, footer) are in `tools/texts/<lang>.json`;
`feature-<lang>.png` is the share image (the Play feature graphic of that language).

Added 12 Dec 2026: pt, fr, de, it, nl, pl, tr, id, ru, uk, sv, ro, translated from the English articles with the same
figures (checked by script against the English ones), the app's own words for its features, and the search terms of
each language's Play listing. Added 14 Dec 2026, with the app's 1.5.0: sw, az, kk, lt, lv, et, sl, sq, mk, ka, hy, af (slugs in Latin letters for Cyrillic, Georgian and Armenian; the app's own names for its modes, checked against its strings). Not yet read by native speakers. Rebuild after any change:

```sh
python3 tools/build.py
```

It writes every article, every home page (with hreflang links between all languages and a language list in the
footer) and `sitemap.xml`. Each
article gets the study reference and the Google Play box at the end.

Figures come only from Palin, Feit, Kim, Kristensson and Oulasvirta, "How do People Type on Mobile Devices?
Observations from a Study with 37,000 Volunteers", MobileHCI 2019, https://doi.org/10.1145/3338286.3340120 (checked
against the paper's text on 9 Dec 2026). Write them as associations, not causes: the study is observational, with
self-selected volunteers copying mostly English sentences.
