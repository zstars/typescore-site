# TypeScore site

Public articles for TypeScore (Android typing speed test), at https://zstars.github.io/typescore-site/ (GitHub Pages
from `main`). No domain yet: Luis postponed buying typescore.app (9 Dec 2026).

| Path | What it is |
|---|---|
| `index.html`, `es/index.html` | Home pages (English, Spanish): list of articles and the Google Play link |
| `<slug>/`, `es/<slug>/` | Articles, generated (see below) |
| `site.css`, `icon-192.png`, `feature-*.png` | Style, icon and share images (from the app repository's `play/graphics`) |
| `sitemap.xml` | Generated with the articles; submitted in Search Console |
| `google03d971c0141f7b35.html` | Search Console ownership file (URL-prefix property, personal Google account): do not remove |

## Articles

Sources are in `_src/en/*.html` and `_src/es/*.html` (Jekyll ignores `_src`). Each starts with `key: value` lines
(`title`, `description`, `h1`, `lead`, `order`, `pair` = slug of the same article in the other language), then `---`,
then the HTML body. Rebuild after any change:

```sh
python3 tools/build.py
```

It writes every article, both home pages (with hreflang links between the two languages) and `sitemap.xml`. Each
article gets the study reference and the Google Play box at the end.

Figures come only from Palin, Feit, Kim, Kristensson and Oulasvirta, "How do People Type on Mobile Devices?
Observations from a Study with 37,000 Volunteers", MobileHCI 2019, https://doi.org/10.1145/3338286.3340120 (checked
against the paper's text on 9 Dec 2026). Write them as associations, not causes: the study is observational, with
self-selected volunteers copying mostly English sentences.
