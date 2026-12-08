# Gheymat website

Static site for gheymat.pl (home, pro, watch, widgets, about, privacy, terms, support, faq), in English, Persian, German, French, Spanish, Italian, Dutch and Turkish, dark and light.

- Source: the multilingual files `index.html`, `privacy.html`, `terms.html`, `support.html`, `faq.html` (each text has one `data-l` span per language (`en`, `fa`, `de`, `fr`, `es`, `it`, `nl`, `tr`)). Titles, descriptions, Open Graph, hreflang, JSON-LD, language names and alt text per language live in `build.py` (`META`, `ATTRS`, `LANG_NAME`, `SYSTEM_WORD`, `TRANSLATED_META`).
- Build: `python3 build.py out` (python3 stdlib only) writes one static page per language and runs the self-check; `python3 build.py out --check` only re-checks an existing `out/`. `out/` is what Cloudflare Pages serves (`deploy.yml`, full git history needed for sitemap `lastmod`).
- URLs: English at `/`, `/privacy`, `/terms`, `/support`, `/faq` (and the other pages); every other language under its code, e.g. `/fa/`, `/de/privacy`, `/tr/support`. The language menu is plain links between the twins; there is no redirect by browser language.
- The Widgets section (`<!--widgets-->` markers in `index.html`) appears only when `img/wg-small.png`, `img/wg-medium.png`, `img/wg-lock-circle.png` and `img/wg-lock-rect.png` all exist.
- Bump `?v=` in `build.py` (head), the sources and `404.html` when `styles.css` or `site.js` change.
- Image URLs carry a content hash (`?h=`), added by `build.py`, so a replaced image is fetched fresh despite `immutable` caching. Never bump a manual `?v=` on images.
- Site screenshots come from the iOS v2 raw captures (`scripts/appstore_raw.sh` in Gheymat-iOS): `demo-list-dark` and `demo-prices-light` from `v2-prices-dark` / `v2-prices-light`, `demo-detail-usd-dark` from `v2-detail-usd-dark`, `demo-convert-light` from `v2-convert-light`, `fa-demo-convert-dark` from `fa-v2-convert-dark`. Keep the file names; replace the images (jpg + webp, 560 x 1218).
