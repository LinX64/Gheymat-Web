# Gheymat website

Static site for gheymat.pl (home, privacy, terms, support, faq), English and Persian, dark and light.

- Source: the bilingual files `index.html`, `privacy.html`, `terms.html`, `support.html`, `faq.html` (each text is a pair of `data-l="en"` / `data-l="fa"` spans). Titles, descriptions, Open Graph, hreflang, JSON-LD and Persian alt text live in `build.py`.
- Build: `python3 build.py out` (python3 stdlib only) writes one static page per language and runs the self-check; `python3 build.py out --check` only re-checks an existing `out/`. `out/` is what Cloudflare Pages serves (`deploy.yml`, full git history needed for sitemap `lastmod`).
- URLs: English at `/`, `/privacy`, `/terms`, `/support`, `/faq`; Persian at `/fa/`, `/fa/privacy`, `/fa/terms`, `/fa/support`, `/fa/faq`. The language menu is plain links between the twins; there is no redirect by browser language.
- The Widgets section (`<!--widgets-->` markers in `index.html`) appears only when `img/wg-small.png`, `img/wg-medium.png`, `img/wg-lock-circle.png` and `img/wg-lock-rect.png` all exist.
- Bump `?v=` in `build.py` (head), the sources and `404.html` when `styles.css` or `site.js` change.
- Image URLs carry a content hash (`?h=`), added by `build.py`, so a replaced image is fetched fresh despite `immutable` caching. Never bump a manual `?v=` on images.
