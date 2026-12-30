# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

Static marketing site for the Gheymat AI app (gheymatapp.com), served by Cloudflare Pages. README.md has the full conventions; this file is the working summary.

## Commands

- Build and self-check: `python3 build.py <outdir>`. It needs only the python3 stdlib. Build to a scratch dir, not `out/`, when you only need to verify. It must print `check ok: N pages, widgets section on|off`; any other ending is a failure to fix.
- Re-check an existing build: `python3 build.py <outdir> --check`.
- Extra perf/SEO/a11y audit of a build: `python3 tools/web_audit.py <outdir>`. See `.claude/skills/web-quality`.
- Preview: `cd <outdir> && python3 -m http.server <port>`. Pages are `*.html` locally and extensionless in production. Check at desktop width and in a 375px iframe, in light and dark (`document.documentElement.dataset.theme`), en and fa (RTL).
- There are no unit tests. The gate is the build self-check, plus a browser check of the pages the change touched.
- `worker/` is the separate contact-form Worker (`/api/contact*` route, `wrangler.toml`). It is deployed on its own, not by the site build.
- `worker/rates/` is the optional live-price Worker for `/live/rates.json`. Deploy it with `npx wrangler deploy -c worker/rates/wrangler.toml`, then add its key with `npx wrangler secret put GHEYMAT_API_KEY -c worker/rates/wrangler.toml`. Never put the key in the page.

## Architecture

- `pages/*.html` holds one source file per page that contains all 4 languages (en fa de tr). Every visible text is a run of sibling `<span data-l="xx">` spans. `build.py` keeps only the target language's span and writes one page per language: English at `/`, the others under `/<lang>/`. A new or edited text needs all 4 spans. fa uses the brand «قیمت»; the other languages use "Gheymat AI", with localized forms such as "Gheymat KI".
- Per-language head data lives in `build.py`, not in the pages:
  - `META` / `TRANSLATED_META`: title ≤60 and description ≤160;
  - `ATTRS` / `FA_ATTR`: translated alt and aria-label values;
  - `OG_ALT`, `APP_DESC`, `LANG_NAME`.
  - `PAGES` lists every page, `FAQ_PAGES` decides which pages emit FAQPage JSON-LD from their `div.faq`, and `POST` marks the BlogPosting page.
- `ld_json()` builds the single JSON-LD block per page. `check()` rejects unexpected types and any rating or review data (no aggregateRating).
- `rates.py` generates the price pages with their questions (`FAQ`; no prices in the answers, they go stale beside the card), the footer's Prices column on every page, the dollar history page and the `/embed/dollar*` widget, only when `data/rates.json` exists. CI fetches it with the `GHEYMAT_API_KEY` secret; locally pass a fixture with `RATES_JSON=<file>`.
- The home page is live: `hero.py` writes prices and a year of history into `#homeData`, and `public/home.js` draws the phones, watches, Mac, widgets, charts and cards from it, in all 4 languages (its own string table). It re-reads `/live/rates.json` every minute; the build writes that file from `rates.DATA`, and the Worker replaces it when deployed. Without `data/rates.json` the page shows sample prices marked as example data and does not poll. `public/home.css` styles only this page, every class prefixed `h-` (page) or `p-` (phone screens).
- Every other page loads `public/pages.css` on top of `styles.css` (all rules scoped by `body.in`). `build.py` `finish()` adds the five-band ribbon behind the glass footer. `cards.py` fills `<!--card:<code>:<amount>-->` markers in the guide pages and in `rates.py` with a price card and a two-way converter; `public/pages.js` runs it and re-reads `/live/rates.json` when the build had real data, updating the card and the figures and amounts below it (buy and sell move together, so the feed must carry `buy`). The shared `.gh` colours and footer sit at the end of `styles.css`.
- `public/api.css` holds the API page styles; the build puts `pages.css` after it in the same file, and the API pages load that instead of `pages.css`.
- `/status` draws `/live/status.json` (served by the checker Worker, never written by the build) with `public/status.js`; service names come from that file; the page shows services only, never endpoints (owner 2026-12-27: generic, like status.claude.com). An endpoint change also updates `public/openapi.json` and the endpoint list in Gheymat-API `status/endpoints.json`.
- `public/` is copied to the site root: `styles.css`, `site.js`, `theme.js`, `img/`, `fonts/`, `robots.txt`, `llms.txt`, and the IndexNow key `fe45005bf86cd602f4d2011ae7089699.txt` (keep it).
- Image `src` must be relative (`img/...`). `img_url()` rewrites it to `/img/...?h=<content hash>`. Never add `?v=` to images.
- `inline_css()` writes the CSS each page uses into its `<head>`, and `theme.js` is inlined with its hash in the CSP (`_headers`, written by the build). A selector is kept only when its classes and ids occur in the page or in the scripts it loads, so a class made up in JS must appear there as a whole word or as a prefix ending in `-`. Only `404`, `account` and `api-success` still link the CSS files.
- Asset versions are bumped by hand when a file changes: `styles.css?v=` and `api.css?v=` in `build.py` `head_html()` (`styles.css?v=`, `pages.css?v=` and `theme.js?v=` in `pages/404.html`), `pages.js?v=` in `build.py`, `status.js?v=` in `pages/status.html` and `home.js?v=` in `pages/index.html`; `site.js?v=` in the `<script>` near the end of each `pages/*.html` (not 404). Page `<head>`s are replaced at build time, so `?v=` there does nothing. Parallel branches each bump them: resolve merge conflicts to one new number above all of them.
- `check()` enforces a lot. Read it before fighting a failure:
  - one h1 and no skipped heading levels;
  - meta description ≤160;
  - img width and height;
  - every link and asset resolves;
  - hreflang and canonical sets;
  - sitemap count = languages × pages;
  - no Persian letters on non-fa pages except «قیمت» and «فارسی»;
  - no Latin letters in fa alt or aria-label;
  - no Google Fonts.
- The sitemap `lastmod` is the last commit touching each page's `<main>`, so CI checks out the full history.
- The Widgets section (the `<!--widgets-->` markers) builds only when all four `public/img/wg-*.png` exist.
- Page-specific CSS is scoped by a class on `section.pg`; for example, `.cmp` scopes the compare pages. Use logical properties so fa (RTL) mirrors.

## Deploy and branches

- `.github/workflows/ci.yml` checks every PR to `develop` and `master`: Python and JavaScript errors, the build, the page audit (`tools/web_audit.py`), the Worker bundles, the workflows, and CodeQL.
- `.github/workflows/deploy.yml` builds and runs `wrangler pages deploy` on every push to `develop` and `master`. It stops when the API key is found in the built pages, and checks that the new build is live.
- The repo is public: no keys, private notes or customer data in code, PRs or screenshots. Keys live in GitHub Secrets, Worker secrets and the Keychain.
  - `master` is production, gheymatapp.com.
  - `develop` deploys as the Pages branch preview (the `develop` alias of the `gheymat-site` project).
- Work goes in a feature branch from `develop`, then a PR to `develop`.
- Releases follow the owner's release flow: `release/vX.Y.Z` from `develop` with a CHANGELOG.md section; PR to `master`; tag; GitHub Release; merge-back PR. The site version tracks the app's MAJOR.MINOR.
- Verify live only after the deploy run for that commit finishes. Fetching a versioned asset early caches the old file.

## Content rules

- No code comments in any file (Python, JS, CSS, HTML). Build markers such as `<!--widgets-->` are functional and stay.

- Claims about the app must match the live product: Gheymat-API `origin/master` and the app repos. Facts that keep coming up:
  - over 50 currencies and over 50 cryptocurrencies, plus gold and coins (count in Gheymat-API `tools/instruments.json`);
  - daily history since 2018, the dollar since 1978;
  - AI news one-liners; the brief headline is a template;
  - both apps are described the same way, with iOS as the reference: no "iPhone only" or "Android only" labels (owner 2026-12-23);
  - no ads; from 2.2 the apps use Google Analytics for Firebase behind the "Share usage data" switch (off by default in the EEA, UK and Switzerland, on elsewhere), so never write "no tracking" or "no analytics" about the apps; the website itself has none.
- Competitor cells on `compare` and `mesghal-alternative` must come from the store listings.
- Screenshots are device frames only (owner rule): never add a background, card fill or glow behind a frame; the CSS device frames on the home page carry a soft shadow from the bottom (owner 2026-12-23), image files never do; outside the device is transparent so the page background shows. Content pages show feature close-ups, not whole phones (owner 2026-12-23): `<!--zoom:name-->` markers filled by `zoom.py` with animated HTML cards in all 4 languages. Copy is one short sentence per text. Text is centred. Opening or tapping a card never moves or resizes anything outside it, except pushing what is below it down (owner 2026-12-23). Dotted connectors only between side-by-side frames. Build them with `tools/frame_shots.py`. The `.phone` CSS frame is for raw screens.
- Every app screenshot except Apple Watch (watchOS is always dark) has a light twin in a `light/` folder beside it (`img/feat/light/`, `img/feat/fa/light/`, `img/fx/light/`, `img/light/`); `build.py` emits both with `on-dark`/`on-light` so the shot matches the page theme. Rebuild twins with `tools/frame_shots.py light` (and `widgets`) from the raws in `~/Documents/gheymat-captures/site-light-2026-12-16`.
