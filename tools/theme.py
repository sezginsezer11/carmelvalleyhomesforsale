#!/usr/bin/env python3
"""Site-wide look (the pacifichighlandsranchhomes.com style, chosen Nov 30, 2026).

Every page keeps its own inline styles. This links /assets/theme.css after them on every
page (drafts too), so the theme's colors, header, pill buttons, headings and cards win,
and it sets the header line under the site name to "Sez Sezer · Keller Williams".
Bump VERSION when assets/theme.css changes so phones don't keep the old copy.

build_llm_files.py runs this after the top and bottom menus. On its own:

    python3 tools/theme.py
"""
import glob
import os
import re

TOOLS = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(TOOLS)
VERSION = 2
FONT = ('<link rel="preconnect" href="https://fonts.googleapis.com">\n'
        '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n'
        '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&amp;display=swap">\n')
TAG = f'<link rel="stylesheet" id="theme-css" href="/assets/theme.css?v={VERSION}">'
# header turns from see-through to a white bar with a hairline once the page scrolls
JS = ('<script id="theme-js">(function(){var h=document.querySelector(".masthead");if(!h)return;'
      'function f(){h.classList.toggle("scrolled",window.scrollY>8);}f();'
      'window.addEventListener("scroll",f,{passive:true});})();</script>')
OLD = re.compile(r'\n?<link rel="stylesheet" id="theme-css"[^>]*>|\n?<script id="theme-js">.*?</script>', re.S)
SUB = re.compile(r'(<header class="masthead">.*?<span class="b-sub">)(.*?)(</span>)', re.S)


def pages():
    fs = [os.path.join(ROOT, "index.html")] + sorted(glob.glob(os.path.join(ROOT, "*", "index.html"))) \
        + sorted(glob.glob(os.path.join(ROOT, "_drafts", "*", "index.html")))
    return [f for f in fs if os.path.relpath(f, ROOT).split(os.sep)[0] not in ("tools", "assets", "images")]


def apply(path):
    with open(path, encoding="utf-8") as fh:
        s = fh.read()
    s2 = OLD.sub("", s)
    if "family=Inter" not in s2:
        s2 = s2.replace("</head>", FONT + "</head>", 1)
    s2 = s2.replace("</head>", TAG + "\n</head>", 1)
    i = s2.rfind("</body>")
    s2 = s2[:i] + JS + "\n" + s2[i:]
    s2 = SUB.sub(lambda m: m.group(1) + "Sez Sezer &middot; Keller Williams" + m.group(3), s2, count=1)
    if s2 != s:
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(s2)
        return True
    return False


def main():
    n = sum(apply(p) for p in pages())
    print(f"theme: {n} pages updated")


if __name__ == "__main__":
    main()
