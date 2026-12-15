#!/usr/bin/env python3
"""Builds the TypeScore site from _src/<lang>/*.html (en, es, and the languages in tools/texts/<lang>.json).

Each source starts with `key: value` lines, then `---`, then the HTML body:
  title, description   <title> and meta description (keep the description under ~155 characters)
  h1, lead             the page heading and the line under it
  order                position in the article list
  pair                 slug of the same article in English (for hreflang links; English pages: any value)

English pages go to /<slug>/, the others to /<lang>/<slug>/. The script also writes every home page and sitemap.xml
(a project site cannot have its own robots.txt). Usage: python3 tools/build.py
"""
import html, json, re, urllib.parse
from pathlib import Path

SITE = Path(__file__).resolve().parent.parent
BASE = "https://zstars.github.io/typescore-site/"
PLAY = "https://play.google.com/store/apps/details?id=com.lr.typescore"


def play(lang, where):
    """The Play link of a page, tagged so Play Console's acquisition reports show the site as the source: campaign is
    the page language, medium the button (cta) or the footer link. The app reads only `c=` from the install referrer
    (challenge links), so these tags never reach it."""
    tags = f"utm_source=typescore_site&utm_medium={where}&utm_campaign={lang}"
    return f"{PLAY}{T[lang]['play_hl']}&referrer={urllib.parse.quote(tags, safe='')}"
PAPER = "https://doi.org/10.1145/3338286.3340120"

T = {
    "en": dict(
        prefix="", locale="en_US", play_hl="&hl=en",
        nav="Articles", lang_link="English",
        cta_h="Measure yours with TypeScore",
        cta=("TypeScore is a free typing speed test for Android, with no ads. It measures your words per minute with "
             "the keyboard you already use and remembers how you typed: which keyboard app, tapping or swiping, with "
             "or without autocorrect. After a few tests it tells you which way is faster for you."),
        cta_btn="Get it on Google Play",
        more="More articles",
        source=("Figures from Palin, Feit, Kim, Kristensson and Oulasvirta, “How do People Type on Mobile Devices? "
                "Observations from a Study with 37,000 Volunteers”, MobileHCI 2019"),
        foot="TypeScore is a personal project by LR.",
        home_title="TypeScore: typing speed on your phone, explained",
        home_desc="Short articles on phone typing speed, backed by a 37,000-person study: what a good WPM is, swipe "
                  "versus tap, autocorrect, and how to type faster.",
        home_h1="Typing on your phone, by the numbers",
        home_lead="Short answers to the questions people ask about typing on a phone, from a university study of "
                  "37,000 people, and an app to measure your own.",
    ),
    "es": dict(
        prefix="es/", locale="es_ES", play_hl="&hl=es",
        nav="Artículos", lang_link="Español",
        cta_h="Mide la tuya con TypeScore",
        cta=("TypeScore es un test de velocidad de escritura gratis para Android, sin anuncios. Mide tus palabras "
             "por minuto con el teclado que ya usas y recuerda cómo escribiste: con qué app de teclado, tocando o "
             "deslizando, con o sin autocorrector. Tras unos cuantos tests te dice qué forma es más rápida para ti."),
        cta_btn="Descárgala en Google Play",
        more="Más artículos",
        source=("Datos de Palin, Feit, Kim, Kristensson y Oulasvirta, «How do People Type on Mobile Devices? "
                "Observations from a Study with 37,000 Volunteers», MobileHCI 2019"),
        foot="TypeScore es un proyecto personal de LR.",
        home_title="TypeScore: la velocidad de escritura en el móvil, explicada",
        home_desc="Artículos breves sobre la velocidad de escritura en el móvil, con datos de un estudio de 37.000 "
                  "personas: qué es rápido, deslizar o tocar, el autocorrector y cómo escribir más rápido.",
        home_h1="Escribir en el móvil, en números",
        home_lead="Respuestas breves a lo que la gente se pregunta sobre escribir en el móvil, con datos de un "
                  "estudio universitario de 37.000 personas, y una app para medir la tuya.",
    ),
}
# Order of the language list; texts of the other languages in tools/texts/<lang>.json (same keys as T["en"]).
ORDER = ["en", "es", "pt", "fr", "de", "it", "nl", "pl", "tr", "id", "ru", "uk", "sv", "ro",
         "cs", "sk", "hu", "el", "bg", "da", "fi", "nb", "ms", "fil", "hr", "sr", "ca", "vi",
         "sw", "az", "kk", "lt", "lv", "et", "sl", "sq", "mk", "ka", "hy", "af"]
for _code in ORDER[2:]:
    _f = SITE / "tools" / "texts" / f"{_code}.json"
    if _f.exists():
        T[_code] = {**json.loads(_f.read_text(encoding="utf-8")), "prefix": f"{_code}/"}
T = {c: T[c] for c in ORDER if c in T}


def parse(path):
    head, body = path.read_text().split("\n---\n", 1)
    meta = dict(l.split(": ", 1) for l in head.strip().splitlines())
    meta["slug"], meta["order"] = path.stem, int(meta.get("order", 99))
    return meta, body.strip()


def url(lang, slug=""):
    return BASE + T[lang]["prefix"] + (slug + "/" if slug else "")


def page(lang, title, description, canonical, alts, h1, lead, content, depth, kind="article"):
    """alts: {lang: url} of the same page in every language that has it (this one included)."""
    t, up = T[lang], "../" * depth
    ld = ""
    if kind == "article":
        ld = ('<script type="application/ld+json">{"@context":"https://schema.org","@type":"Article",'
              f'"headline":{json_str(h1)},"description":{json_str(description)},"inLanguage":"{lang}",'
              f'"url":"{canonical}","author":{{"@type":"Person","name":"LR"}}}}</script>')
    else:
        ld = ('<script type="application/ld+json">{"@context":"https://schema.org","@type":"MobileApplication",'
              '"name":"TypeScore: Typing Speed Test","operatingSystem":"Android","applicationCategory":"UtilitiesApplication",'
              f'"offers":{{"@type":"Offer","price":"0","priceCurrency":"EUR"}},"installUrl":"{PLAY}","url":"{BASE}"}}</script>')
    hreflang = "\n".join(f'<link rel="alternate" hreflang="{l}" href="{u}">' for l, u in alts.items())
    default = alts.get("en", canonical)
    langs = " · ".join(f'<a href="{u}" hreflang="{l}" lang="{l}">{html.escape(T[l]["lang_link"])}</a>' if l != lang
                       else f'<strong>{html.escape(T[l]["lang_link"])}</strong>' for l, u in alts.items())
    return f"""<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(description)}">
<link rel="canonical" href="{canonical}">
{hreflang}
<link rel="alternate" hreflang="x-default" href="{default}">
<link rel="icon" type="image/png" href="{up}icon-192.png">
<meta property="og:type" content="{'article' if kind == 'article' else 'website'}">
<meta property="og:title" content="{html.escape(title)}">
<meta property="og:description" content="{html.escape(description)}">
<meta property="og:url" content="{canonical}">
<meta property="og:image" content="{BASE}feature-{lang}.png">
<meta property="og:locale" content="{t['locale']}">
<link rel="stylesheet" href="{up}site.css">
{ld}
</head>
<body>
<header><a class="logo" href="{up}{t['prefix']}"><img src="{up}icon-192.png" alt="" width="28" height="28">TypeScore</a>
<nav><a href="#languages">{html.escape(t['lang_link'])}</a></nav></header>
<main>
<h1>{html.escape(h1)}</h1>
<p class="lead">{html.escape(lead)}</p>
{content}
</main>
<footer>
<p class="langs" id="languages">{langs}</p>
<p>{t['foot']} <a href="{play(lang, 'footer')}">Google Play</a></p>
</footer>
</body>
</html>
"""


def json_str(s):
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"') + '"'


def cta(lang):
    t = T[lang]
    return (f'<section class="cta"><h2>{t["cta_h"]}</h2><p>{t["cta"]}</p>'
            f'<a class="btn" href="{play(lang, "cta")}">{t["cta_btn"]}</a></section>')


def items(lang, metas, current=None):
    return "".join(f'<li><a href="{url(lang, m["slug"])}">{html.escape(m["h1"])}<span>{html.escape(m["lead"])}</span></a></li>'
                   for m in metas if m["slug"] != current)


def main():
    arts = {lang: sorted((parse(p) for p in (SITE / "_src" / lang).glob("*.html")), key=lambda a: a[0]["order"])
            for lang in T}
    metas = {lang: [m for m, _ in arts[lang]] for lang in T}
    key = lambda lang, m: m["slug"] if lang == "en" else m["pair"]  # an article's id is its English slug
    english = {m["slug"] for m in metas["en"]}
    group = {}
    for lang in T:
        for m in metas[lang]:
            assert key(lang, m) in english, f"{lang}/{m['slug']}: pair {m['pair']} is not an English slug"
            group.setdefault(key(lang, m), {})[lang] = url(lang, m["slug"])
    homes = {lang: url(lang) for lang in T}
    urls = []
    for lang in T:
        t = T[lang]
        depth_home = int(lang != "en")
        for meta, body in arts[lang]:
            src = (f'<p class="source">{t["source"]} (<a href="{PAPER}">DOI 10.1145/3338286.3340120</a>).</p>')
            content = (body + "\n" + src + "\n" + cta(lang) +
                       f'\n<h2>{t["more"]}</h2>\n<ul class="more">{items(lang, metas[lang], meta["slug"])}</ul>')
            d = SITE / t["prefix"] / meta["slug"]
            d.mkdir(parents=True, exist_ok=True)
            (d / "index.html").write_text(page(lang, meta["title"], meta["description"], url(lang, meta["slug"]),
                                               group[key(lang, meta)], meta["h1"], meta["lead"], content, depth_home + 1))
            urls.append(url(lang, meta["slug"]))
        home = f'<ul class="more">{items(lang, metas[lang])}</ul>\n' + cta(lang)
        (SITE / t["prefix"]).mkdir(exist_ok=True)
        (SITE / t["prefix"] / "index.html").write_text(page(lang, t["home_title"], t["home_desc"], url(lang), homes,
                                                            t["home_h1"], t["home_lead"], home, depth_home, "home"))
        urls.append(url(lang))
    (SITE / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n'
                                      '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
                                      + "".join(f"<url><loc>{u}</loc></url>\n" for u in sorted(urls)) + "</urlset>\n")
    print(f"{sum(len(m) for m in metas.values())} articles in {len(T)} languages, {len(urls)} URLs")


if __name__ == "__main__":
    main()
