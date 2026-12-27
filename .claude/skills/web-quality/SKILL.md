---
name: web-quality
description: Web quality rules (performance, SEO, accessibility, best practices) for the Gheymat static site. Use on ANY change to pages/, public/ or build.py, and for SEO, performance, Core Web Vitals, contrast, RTL or hreflang work on this site.
---

# Gheymat web quality

Static site, 4 languages (en fa de tr), built by `build.py`, served by Cloudflare Pages. Conventions live in `README.md`; this skill is the checklist.

## Workflow (in order, once at the end)
1. `python3 build.py out` builds `out/` and runs `check()` (h1, heading order, meta length, img size attrs, JSON-LD types, hreflang, canonical, sitemap, links, Persian/Latin rules). Fix everything it prints.
2. `python3 tools/web_audit.py out [--pages compare,index] [--lang fa]` covers what `check()` does not: image weight, above-the-fold transfer, blocking scripts, LCP hints, fonts, title length, og:image, alt/names, `rel=noopener`, theme-color. Exit 1 = FAIL, WARN is a prompt to look.
3. Browser check (Chrome MCP) at 375px and desktop, light and dark, and `/fa/` for RTL. Look for overflow, clipped text, wrong image per theme, focus rings.
4. Never prefetch `site.js?v=N` before the deploy for that SHA has finished.

## Performance
- Targets (mobile, 75th percentile): LCP under 2.5s, INP under 200ms, CLS under 0.1. Keep JS and CSS small; today `styles.css` ~65 KB (13 KB gz), `site.js` ~16 KB; `api.css` loads only on the API pages.
- Images: under 200 KB each (audit warns at 200, fails at 400), webp with a jpg fallback in `<picture>`, numeric `width`/`height` on every `<img>` (CLS), `loading="lazy"` below the fold, `fetchpriority="high"` plus `loading="eager"` on the LCP image only. Never lazy and fetchpriority together (`check()` fails it).
- `build.py` adds content hashes (`?h=`) to image URLs; never hand-bump images. Bump `styles.css?v=` in `build.py` `head_html()` plus `pages/404.html`, and `site.js?v=` in the closing `<script>` of each `pages/*.html` (not 404), whenever those files change.
- No third-party scripts, no Google Fonts, no CDN CSS. Fonts are self-hosted woff2 in `public/fonts/` (Lexend, Vazirmatn), `font-display: swap`, the latin subset is preloaded in `head_html()`.
- `theme.js` is inlined in the head (sets the theme before paint), and so is the CSS each page uses (`inline_css()`). Anything else in `<head>` needs `defer`.
- Paired `on-light`/`on-dark` images both ship in the HTML; mark only the visible hero pair eager, the rest lazy.

## SEO
- Per page and language, title at most 60 chars and description at most 160, in `META` and `TRANSLATED_META` in `build.py`. One h1 per page. Unique text per language, not machine echoes of English.
- hreflang for all 4 languages plus `x-default` (en), self-canonical, absolute `https://gheymatapp.com` URLs. `check()` enforces these; new pages go into `PAGES` so the sitemap and hreflang include them.
- JSON-LD: one `@graph` per page via `ld_json()`. Allowed types: Organization, WebSite, MobileApplication on index; FAQPage, BlogPosting, BreadcrumbList, AboutPage, WebPage elsewhere. No `aggregateRating`, no `Review`: the app has too few ratings, and fake or thin rating markup risks a manual action. `check()` fails it.
- Sitemap `lastmod` comes from `lastmod()` (git history), so `deploy.yml` needs full history. Do not hand-edit dates.
- `public/llms.txt` summarises the site for AI crawlers; update it when pages or product claims change.
- IndexNow key file `public/fe45005bf86cd602f4d2011ae7089699.txt` must stay (`check()` requires it). Never delete or rename it.
- Claims on the site must match the live product: the AI brief is a template, news is AI-summarised, features and prices follow the shipping app. Check the app repo or API before writing a claim.

## Accessibility (WCAG AA)
- Measure contrast, do not eyeball it: 4.5:1 for text under 18.66px bold or 24px, 3:1 for large text and UI borders. Check both themes, including tinted cells and badges (`--up`, `--down`, `--gold` tokens at the top of `public/styles.css`).
- Skip link to `#main` and an `id="main"` target exist on every page (`check()`). Keep `:focus-visible` rings on links, buttons, summaries; never `outline: none` without a replacement.
- The current nav item and the current language in the language menu carry `aria-current` (language menu: `build.py`, `"true"`; page nav: in `pages/*.html`). Icon-only links and buttons need `aria-label`; the audit fails nameless ones.
- Use logical properties (`margin-inline-start`, `inset-inline-end`, `text-align: start`) so `dir="rtl"` on `/fa/` mirrors correctly; physical left/right only for things that must not flip (charts, phone frames).
- Decorative images: `alt=""` plus `aria-hidden="true"`, or beside a text label. Informative images get real alt text.
- `target="_blank"` needs `rel="noopener"`.

## Best practices
- Persian alt text and aria-labels contain no Latin letters; Persian letters never appear on non-fa pages (`check()`; brand name goes through `قیمت`). Alt text per language lives in `ATTRS` in `build.py`.
- Every user-visible string has all 4 `data-l` spans in `pages/*.html`; `data-l` never survives into `out/`.
- CSS is scoped per page class (for example `.cmp ...`) so one page's rules do not leak into another. Reuse existing tokens; no hard-coded colours.
- Internal links are root-relative; external are `https://`. No inline event handlers.
- Do not add dependencies or build steps; `build.py` and the tools are Python 3 stdlib.
- Commit message and PR notes: say what the audit and `check()` reported (counts), and which browser widths and themes you looked at.
