#!/usr/bin/env python3
"""Audit a built out/ for performance, SEO and a11y issues that build.py check() does not cover.

Usage: python3 tools/web_audit.py out [--pages compare,index] [--lang fa]
Exit 0 if no FAIL, 1 otherwise. Python 3 stdlib only.
"""
import argparse
import html
import os
import re
import sys
import zlib
from html.parser import HTMLParser

IMG_WARN, IMG_FAIL = 200 * 1024, 400 * 1024
TRANSFER_WARN = 600 * 1024      # gzipped html+css+js plus above-the-fold images
ABOVE_FOLD_IMGS = 3             # first N non-icon images count as above the fold
LARGE_IMG_W = 200               # width attr at/above which an img is a content image, not an icon
TITLE_MAX = 60
MAX_STYLESHEETS = 2
BLOCKING_OK = ("/theme.js",)    # intentionally blocking: sets the theme before paint
VOID = {"img", "meta", "link", "br", "hr", "input", "source", "area", "base", "col", "embed", "track", "wbr"}
LANGS = ["en", "fa", "de", "fr", "es", "it", "nl", "tr"]


class Page(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack, self.head, self.metas, self.links = [], True, [], []
        self.head_scripts, self.imgs, self.issues = [], [], []
        self.title, self._in_title = "", False
        self.names = []  # [tag, attrs, text, has_named_child] for a/button

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "body":
            self.head = False
        if tag == "title":
            self._in_title = True
        if tag == "meta":
            self.metas.append(a)
        elif tag == "link":
            self.links.append(a)
        elif tag == "script" and self.head and a.get("type") != "application/ld+json":
            self.head_scripts.append(a)
        elif tag == "img":
            hidden = any(t[1].get("aria-hidden") == "true" or t[1].get("role") == "presentation" for t in self.stack)
            in_named = any(t[0] in ("a", "button") for t in self.stack)
            a["_decor_ctx"] = hidden or in_named
            a["_parent"] = self.stack[-1][1] if self.stack else {}
            self.imgs.append(a)
            for n in self.names:  # an img with alt names its link/button
                n[3] = n[3] or bool(a.get("alt"))
        elif tag in ("a", "button"):
            rec = [tag, a, "", bool(a.get("aria-label") or a.get("aria-labelledby") or a.get("title"))]
            self.names.append(rec)
        if tag not in VOID:
            self.stack.append((tag, a))

    def handle_endtag(self, tag):
        if tag == "title":
            self._in_title = False
        for i in range(len(self.stack) - 1, -1, -1):
            if self.stack[i][0] == tag:
                del self.stack[i:]
                break

    def handle_data(self, d):
        if self._in_title:
            self.title += d
        if d.strip():
            for t in self.stack:
                t[1]["_txt"] = True
            for n in self.names:
                if any(t[0] == n[0] and t[1] is n[1] for t in self.stack):
                    n[2] += d.strip()


def size(path):
    try:
        return os.path.getsize(path)
    except OSError:
        return 0


def gz(path):
    try:
        with open(path, "rb") as fh:
            return len(zlib.compress(fh.read(), 6))
    except OSError:
        return 0


def local(out, url):
    return os.path.join(out, url.split("#")[0].split("?")[0].lstrip("/"))


def pages(out, only, lang):
    res = []
    for lg in LANGS:
        if lang and lg != lang:
            continue
        d = out if lg == "en" else os.path.join(out, lg)
        if not os.path.isdir(d):
            continue
        for f in sorted(os.listdir(d)):
            name = f[:-5]
            if f.endswith(".html") and name != "404" and (not only or name in only):
                res.append((lg, name, os.path.join(d, f)))
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--pages", default="")
    ap.add_argument("--lang", default="")
    args = ap.parse_args()
    out = os.path.abspath(args.out)
    only = {p for p in args.pages.split(",") if p}
    rows, seen_imgs = [], set()

    def add(level, where, msg):
        rows.append((level, where, msg))

    css_all = ""
    for f in os.listdir(out):
        if f.endswith(".css"):
            with open(os.path.join(out, f), encoding="utf-8") as fh:
                css_all += fh.read()
    faces = re.findall(r"@font-face\s*{[^}]*}", css_all)
    for fc in faces:
        if "font-display" not in fc or "swap" not in fc:
            add("FAIL", "styles.css", "@font-face without font-display: swap")
    for f in sorted(os.listdir(os.path.join(out, "fonts"))) if os.path.isdir(os.path.join(out, "fonts")) else []:
        if f.endswith((".woff", ".ttf", ".otf")):
            add("FAIL", "fonts/" + f, "font is not woff2")

    for lg, name, path in pages(out, only, args.lang):
        where = os.path.relpath(path, out)
        with open(path, encoding="utf-8") as fh:
            s = fh.read()
        p = Page()
        p.feed(s)
        title = html.unescape(p.title.strip())
        if len(title) > TITLE_MAX:
            add("WARN", where, "title %d chars (max %d)" % (len(title), TITLE_MAX))
        exp_dir = "rtl" if lg == "fa" else "ltr"
        if not re.search(r'<html lang="%s" dir="%s"' % (lg, exp_dir), s):
            add("FAIL", where, "html lang/dir not %s/%s" % (lg, exp_dir))
        if not any(m.get("name") == "theme-color" for m in p.metas):
            add("FAIL", where, "no theme-color meta")
        og = next((m.get("content") for m in p.metas if m.get("property") == "og:image"), None)
        if not og:
            add("FAIL", where, "og:image missing")
        else:
            m = re.match(r"https://[^/]+(/[^?#]*)", og)
            if not m or not os.path.isfile(local(out, m.group(1))):
                add("FAIL", where, "og:image does not resolve: " + og)
        for sc in p.head_scripts:
            src = sc.get("src", "")
            if not any(k in sc for k in ("defer", "async")) and sc.get("type") != "module" and not src.startswith(BLOCKING_OK):
                add("WARN", where, "render-blocking script in head: " + (src or "inline"))
        sheets = [l for l in p.links if l.get("rel") == "stylesheet"]
        if len(sheets) > MAX_STYLESHEETS:
            add("WARN", where, "%d stylesheets in head (max %d)" % (len(sheets), MAX_STYLESHEETS))
        if not any(l.get("rel") == "preload" and l.get("as") == "font" and ".woff2" in l.get("href", "") for l in p.links):
            add("WARN", where, "no woff2 font preload")
        # images: alt, weight, LCP, above the fold
        big = [i for i in p.imgs if i.get("width", "0").isdigit() and int(i["width"]) >= LARGE_IMG_W]
        if big:
            first = big[0]
            if first.get("loading") == "lazy" and p.imgs.index(first) < 2:
                add("WARN", where, "first large image is lazy (ok only if below the fold): " + first.get("src", ""))
            elif first.get("fetchpriority") != "high":
                add("WARN", where, "LCP candidate lacks fetchpriority=high: " + first.get("src", ""))
        for i in p.imgs:
            alt = i.get("alt")
            if alt is None:
                add("FAIL", where, "img without alt: " + i.get("src", ""))
            elif alt == "" and not i["_decor_ctx"] and i.get("aria-hidden") != "true" and not i["_parent"].get("_txt"):
                add("WARN", where, "empty alt, not marked decorative: " + i.get("src", ""))
            if i.get("src", "").startswith("/") and i["src"] not in seen_imgs:
                seen_imgs.add(i["src"])
                n = size(local(out, i["src"]))
                if n > IMG_FAIL:
                    add("FAIL", i["src"].split("?")[0], "image %d KB (max %d)" % (n // 1024, IMG_FAIL // 1024))
                elif n > IMG_WARN:
                    add("WARN", i["src"].split("?")[0], "image %d KB (warn over %d)" % (n // 1024, IMG_WARN // 1024))
        fold = [i for i in big if i.get("loading") != "lazy" and "on-dark" not in i.get("class", "")][:ABOVE_FOLD_IMGS]
        total = gz(path)
        for l in sheets:
            total += gz(local(out, l["href"]))
        for m in re.finditer(r'<script[^>]*\ssrc="(/[^"]+)"', s):
            total += gz(local(out, m.group(1)))
        total += sum(size(local(out, i["src"])) for i in fold)
        if total > TRANSFER_WARN:
            add("WARN", where, "above-the-fold transfer ~%d KB (warn over %d)" % (total // 1024, TRANSFER_WARN // 1024))
        for tag_m in re.finditer(r"<a\s[^>]*>", s):
            t = tag_m.group(0)
            if 'target="_blank"' in t and "noopener" not in t:
                add("FAIL", where, "target=_blank without rel=noopener: " + t[:80])
        for tag, a, text, named in p.names:
            if not (text or named):
                add("FAIL", where, "<%s> without accessible name: %s" % (tag, (a.get("href") or a.get("class") or "")[:60]))

    assets = {f: size(os.path.join(out, f)) for f in os.listdir(out) if f.endswith((".css", ".js"))}
    rows.sort(key=lambda r: (r[0] != "FAIL", r[2].split(":")[0], r[1]))
    # collapse identical messages across language twins
    grouped = {}
    for lv, w, m in rows:
        key = (lv, re.sub(r"^[a-z]{2}/", "", w), m)
        grouped.setdefault(key, []).append(w)
    for (lv, w, m), ws in grouped.items():
        extra = " (+%d twins)" % (len(ws) - 1) if len(ws) > 1 else ""
        print("%-4s %-34s %s%s" % (lv, w[:34], m, extra))
    print("assets: " + ", ".join("%s %d KB (gz %d KB)" % (f, n // 1024, gz(os.path.join(out, f)) // 1024) for f, n in sorted(assets.items())))
    fails = sum(1 for r in rows if r[0] == "FAIL")
    print("web_audit: %d fail, %d warn over %d pages" % (fails, len(rows) - fails, len(pages(out, only, args.lang))))
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
