#!/usr/bin/env python3
"""Accessibility landmarks on every page (drafts too).

- A "Skip to content" link as the first thing in <body> (visible when focused by keyboard).
- Everything between the masthead and the footer goes inside <main id="main">, so screen
  readers can jump straight to the page content.
The look of both lives in assets/theme.css. Safe to run again: it replaces its own markup.

build_llm_files.py runs this after theme.py. On its own:

    python3 tools/a11y.py
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from theme import pages, ROOT  # noqa: E402

SKIP = '<a class="skip-link" id="a11y-skip" href="#main">Skip to content</a>'
OPEN = '<main id="main" tabindex="-1">'
OLD = re.compile(r'\n<a class="skip-link" id="a11y-skip"[^>]*>.*?</a>|\n<main id="main" tabindex="-1">|</main><!-- /main -->\n\n', re.S)

SCROLL = re.compile(r'<div class="(scroll|sold-table-wrap|hist-table-wrap)"(?: tabindex="0" role="region" aria-label="[^"]*")?><table')


def apply(path):
    with open(path, encoding="utf-8") as fh:
        s = fh.read()
    s2 = OLD.sub("", s)
    if "<main" in s2 or "</header>" not in s2 or "<footer" not in s2:
        return False
    s2 = re.sub(r"(<body[^>]*>)", lambda m: m.group(1) + "\n" + SKIP, s2, count=1)
    i = s2.index("</header>") + len("</header>")
    s2 = s2[:i] + "\n" + OPEN + s2[i:]
    j = s2.index("<!-- ============ FOOTER") if "<!-- ============ FOOTER" in s2 else s2.index("<footer")
    s2 = s2[:j] + "</main><!-- /main -->\n\n" + s2[j:]
    # tables in sideways-scrolling boxes: keyboard users can focus the box and scroll it
    s2 = SCROLL.sub(lambda m: f'<div class="{m.group(1)}" tabindex="0" role="region" aria-label="Table (scrolls sideways)"><table', s2)
    if s2 != s:
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(s2)
        return True
    return False


def main():
    n = sum(apply(p) for p in pages())
    print(f"a11y: {n} pages updated")


if __name__ == "__main__":
    main()
