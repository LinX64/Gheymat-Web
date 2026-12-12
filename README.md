# Gheymat website

Static site for gheymatapp.com (home, pro, watch, widgets, about, privacy, terms, support, faq), in English, Persian, German, French, Spanish, Italian, Dutch and Turkish, dark and light.

- Source: the multilingual files `index.html`, `privacy.html`, `terms.html`, `support.html`, `faq.html` (each text has one `data-l` span per language (`en`, `fa`, `de`, `fr`, `es`, `it`, `nl`, `tr`)). Titles, descriptions, Open Graph, hreflang, JSON-LD, language names and alt text per language live in `build.py` (`META`, `ATTRS`, `LANG_NAME`, `TRANSLATED_META`).
- Build: `python3 build.py out` (python3 stdlib only) writes one static page per language and runs the self-check; `python3 build.py out --check` only re-checks an existing `out/`. `out/` is what Cloudflare Pages serves (`deploy.yml`, full git history needed for sitemap `lastmod`).
- URLs: English at `/`, `/privacy`, `/terms`, `/support`, `/faq` (and the other pages); every other language under its code, e.g. `/fa/`, `/de/privacy`, `/tr/support`. The language menu is plain links between the twins; there is no redirect by browser language. `site.js` reads the visitor's IP and country from Cloudflare's same-origin `/cdn-cgi/trace` (nothing stored): the footer shows the IP, and a dismissible bottom bar suggests the twin page in the language of that country (`COUNTRY_LANG`, falling back to the browser's languages).
- The Widgets section (`<!--widgets-->` markers in `index.html`) appears only when `img/wg-small.png`, `img/wg-medium.png`, `img/wg-lock-circle.png` and `img/wg-lock-rect.png` all exist.
- Bump `?v=` in `build.py` (head), the sources and `404.html` when `styles.css` or `site.js` change.
- Image URLs carry a content hash (`?h=`), added by `build.py`, so a replaced image is fetched fresh despite `immutable` caching. Never bump a manual `?v=` on images.
- Site screenshots are the top half of the approved App Store composites (`Gheymat/fastlane/screenshots/en-US/appstore-01 … 10`), cropped to 1320x1434 and exported at 720 wide as `img/store-NN-<slug>.{jpg,webp}`, one image for light and dark. Replace the images and keep the file names.
