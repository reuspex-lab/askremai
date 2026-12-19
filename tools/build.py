#!/usr/bin/env python3
"""Builds the language versions of askremai.com.

Source pages are the Russian ones in the repo root (index.html, results.html).
Texts for other languages live in i18n/<page>.json: every element with
data-k="key" gets its text from there, plus the meta tags (_title, _desc, _locale)
and literal replacements (_replace).

Run from the repo root after any change to index.html, results.html or i18n/*.json:
    python3 tools/build.py
It writes en/, he/, es/ and sitemap.xml. Do not edit the generated files by hand.
"""
import html, json, re, datetime, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
SITE = "https://askremai.com/"
LANGS = ["ru", "en", "he", "es"]          # ru = root, the rest get their own folder
DEFAULT = "en"                             # x-default
PAGES = {"index.html": "", "results.html": "results.html"}   # file -> path part of its URL
LANG_LABEL = {l: l.upper() for l in LANGS}


def url(lang, page):
    return SITE + ("" if lang == "ru" else lang + "/") + PAGES[page]


def rel(from_lang, to_lang, page):
    """Relative link from a page in from_lang to the same page in to_lang."""
    up = "" if from_lang == "ru" else "../"
    path = ("" if to_lang == "ru" else to_lang + "/") + PAGES[page]
    return up + path if (up + path) else "./"


def hreflang_block(page):
    lines = [f'<link rel="alternate" hreflang="{l}" href="{url(l, page)}">' for l in LANGS]
    lines.append(f'<link rel="alternate" hreflang="x-default" href="{url(DEFAULT, page)}">')
    return "<!--HREFLANG-->" + "\n".join(lines) + "<!--/HREFLANG-->"


def langs_block(lang, page):
    out = []
    for l in LANGS:
        cur = ' aria-current="page"' if l == lang else ""
        out.append(f'<a href="{rel(lang, l, page)}" hreflang="{l}" lang="{l}"{cur}>{LANG_LABEL[l]}</a>')
    return "<!--LANGS-->" + "".join(out) + "<!--/LANGS-->"


def set_meta(s, attr, name, value):
    pat = re.compile(rf'(<meta {attr}="{re.escape(name)}" content=")[^"]*(")')
    assert pat.search(s), name
    return pat.sub(lambda m: m.group(1) + html.escape(value, quote=True) + m.group(2), s, count=1)


def common(s, lang, page):
    s = re.sub(r"<!--HREFLANG-->.*?<!--/HREFLANG-->", lambda m: hreflang_block(page), s, flags=re.S)
    s = re.sub(r"<!--LANGS-->.*?<!--/LANGS-->", lambda m: langs_block(lang, page), s, flags=re.S)
    return s


def translate(src, lang, page, tr):
    s = common(src, lang, page)
    missing = []

    def sub_text(m):
        key = m.group(3)
        if key not in tr:
            missing.append(key)
            return m.group(0)
        return f"<{m.group(1)}{m.group(2)}>{html.escape(tr[key], quote=False)}</{m.group(1)}>"

    s = re.sub(r'<(\w+)([^>]*\sdata-k="([^"]+)"[^>]*)>(.*?)</\1>', sub_text, s, flags=re.S)
    if missing:
        raise SystemExit(f"{page} [{lang}]: no translation for {missing}")

    s = s.replace('<html lang="ru" dir="ltr">', f'<html lang="{lang}" dir="{"rtl" if lang == "he" else "ltr"}">', 1)
    s = re.sub(r"<title>.*?</title>", "<title>" + html.escape(tr["_title"], quote=False) + "</title>", s, count=1)
    s = set_meta(s, "name", "description", tr["_desc"])
    s = set_meta(s, "property", "og:title", tr["_title"])
    s = set_meta(s, "property", "og:description", tr["_desc"])
    s = set_meta(s, "property", "og:locale", tr["_locale"])
    s = set_meta(s, "property", "og:url", url(lang, page))
    s = set_meta(s, "property", "og:image", f"{SITE}og-{lang}.jpg")
    s = re.sub(r'(<link rel="canonical" href=")[^"]*(")', lambda m: m.group(1) + url(lang, page) + m.group(2), s, count=1)
    s = s.replace('<span class="lcl">RU</span>', f'<span class="lcl">{LANG_LABEL[lang]}</span>')
    s = s.replace("etsy-demo-ru.mp4", f"etsy-demo-{lang}.mp4").replace("etsy-poster-ru.jpg", f"etsy-poster-{lang}.jpg")
    for a, b in tr.get("_replace", []):
        s = s.replace(a, b)

    # files of the site root are one level up from /xx/
    def fix(m):
        v = m.group(3)
        if re.match(r"(https?:|mailto:|tel:|#|/|data:|\.\./|\./)", v) or v == "":
            return m.group(0)
        if re.split(r"[?#]", v)[0] in PAGES:      # links between pages stay in the same language
            return m.group(0)
        return f'{m.group(1)}{m.group(2)}../{v}{m.group(2)}'
    s = re.sub(r'(\s(?:src|href|poster)=)(["\'])([^"\']*)\2', fix, s)
    s = s.replace('fetch("reports.txt', 'fetch("../reports.txt')
    return s


def main():
    for page in PAGES:
        src_path = ROOT / page
        src = src_path.read_text(encoding="utf-8")
        src_new = common(src, "ru", page)
        if src_new != src:
            src_path.write_text(src_new, encoding="utf-8")
        tr_all = json.loads((ROOT / "i18n" / (page.replace(".html", ".json"))).read_text(encoding="utf-8"))
        for lang in LANGS[1:]:
            out = ROOT / lang / page
            out.parent.mkdir(exist_ok=True)
            out.write_text(translate(src_new, lang, page, tr_all[lang]), encoding="utf-8")

    today = datetime.date.today().isoformat()
    xs = ['<?xml version="1.0" encoding="UTF-8"?>',
          '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">']
    for page in PAGES:
        for lang in LANGS:
            xs.append("  <url>")
            xs.append(f"    <loc>{url(lang, page)}</loc>")
            xs.append(f"    <lastmod>{today}</lastmod>")
            for l in LANGS:
                xs.append(f'    <xhtml:link rel="alternate" hreflang="{l}" href="{url(l, page)}"/>')
            xs.append(f'    <xhtml:link rel="alternate" hreflang="x-default" href="{url(DEFAULT, page)}"/>')
            xs.append("  </url>")
    xs.append("</urlset>")
    (ROOT / "sitemap.xml").write_text("\n".join(xs) + "\n", encoding="utf-8")
    print("built:", ", ".join(f"{l}/{p}" for p in PAGES for l in LANGS[1:]), "+ sitemap.xml")


if __name__ == "__main__":
    main()
