# AskRem AI — askremai.com

Source of **[askremai.com](https://askremai.com)**, the personal site of Rem Morev: vibe coding and AI solutions for business and trading.

It is a static site (plain HTML, CSS and JavaScript, no framework), served by GitHub Pages from this repository with the custom domain in `CNAME`.

## What the site includes today

- **Home page** (`index.html`) in four languages: Russian at the root, English in `en/`, Hebrew in `he/`, Spanish in `es/`.
  - Marketplaces and automation: the Gennady Dvorkin ceramics studio case (online galleries, the Etsy listing pipeline, links to the shop and social accounts) and the "From idea to code" demo video of the [Etsy Assistant](https://github.com/reuspex-lab/etsy-assistant).
  - Algorithmic trading: how the trading bots are built and tested, with a link to the results page.
  - Skills and tools, an "About me" block, WhatsApp and email contact, and a downloadable CV (`cv/`).
- **Results page** (`results.html`, also in four languages): the accounts the bots run on and a calendar of daily results.
- **Daily bot reports** (`reports.txt`): a plain-text table per day (orders, day P/L, balance per account). `results.html` reads this file in the browser, so a new day appears on the site as soon as a new block is committed. The block format is described at the top of the file.
- **Media**: demo videos (`*-demo-*.mp4`), posters, Open Graph images (`og-*.jpg`), screenshots (`car/`) and logos.
- **SEO**: `sitemap.xml`, `robots.txt`, hreflang links between the language versions.

## Project structure

```
index.html, results.html   Russian source pages (edit these)
en/ he/ es/                generated language versions (do not edit by hand)
i18n/index.json            texts for the other languages, per page
i18n/results.json
tools/build.py             builds en/ he/ es/ and sitemap.xml from the sources
reports.txt                daily bot results shown on results.html
cv/  car/                  CV and screenshots
CNAME  .nojekyll           GitHub Pages settings
```

## Preview locally

Python 3 is enough; nothing needs installing.

```bash
git clone https://github.com/reuspex-lab/askremai.git
cd askremai
python3 -m http.server 8000
```

Then open <http://localhost:8000/> (Russian), <http://localhost:8000/en/> and so on. Use a local server rather than opening the file directly, because `results.html` loads `reports.txt` with `fetch`, which browsers block for `file://` pages.

## Editing

1. Change the Russian pages (`index.html`, `results.html`) or the translations in `i18n/*.json`.
2. Rebuild the language versions and the sitemap:

   ```bash
   python3 tools/build.py
   ```

3. Commit the sources and the generated `en/`, `he/`, `es/` and `sitemap.xml` together.

To add a day's bot results, put a new block at the top of `reports.txt` (under the first `=====` line), following the format described in its header.

## Roadmap / Next

Planned, **not built yet**:

- **Voice agent flow**: a voice assistant on the site that answers visitors' questions about the services and collects the details of their task.
- **B2B demo booking**: a way for businesses to book a short demo call directly from the site.
- **Social media pipeline** for the studio (already mentioned on the site as the next stage): reels and captions generated automatically and published after review.

## Contact

[askremai.com](https://askremai.com) · hello@askremai.com
