#!/usr/bin/env python3
"""Every address this site gives for itself must be https://www.

The site answers on both carmelvalleyhomesforsale.com and www.carmelvalleyhomesforsale.com, and the
one without www redirects to www at Cloudflare. A page that names the plain domain anyway hands
Google a second address for the same page, which is how both ended up indexed in December 2026.

Run on its own, or as the last step of build_all.py:

    python3 tools/check_urls.py

It reads what is on disk, changes nothing, and exits non-zero with the file, line and text of
anything wrong. Prose that merely mentions the domain ("when you visit carmelvalleyhomesforsale.com")
is fine and is not reported; only addresses are.
"""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "carmelvalleyhomesforsale.com"
GOOD = f"https://www.{SITE}"
# an address, not a mention: the domain right after a scheme or a scheme-relative //
ADDRESS = re.compile(r"(?:https?:)?//(?:[a-z0-9-]+\.)*" + SITE.replace(".", r"\.") + r"[^\s\"'<>)]*", re.I)
SKIP_DIRS = {"_drafts", "tools", "images", "node_modules", ".git"}
READ = (".html", ".md", ".txt", ".xml", ".json", ".js", ".css")


def files():
    for base, dirs, names in os.walk(ROOT):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS and not d.startswith(".")]
        for n in names:
            if n.endswith(READ) or n == "_headers" or n == "_redirects":
                yield os.path.join(base, n)


def main():
    bad = []
    for path in sorted(files()):
        try:
            text = open(path, encoding="utf-8").read()
        except (UnicodeDecodeError, OSError):
            continue
        for i, line in enumerate(text.splitlines(), 1):
            for url in ADDRESS.findall(line):
                if url.startswith(GOOD):
                    continue
                bad.append((os.path.relpath(path, ROOT), i, url[:110]))
    if bad:
        print(f"{len(bad)} address(es) that are not {GOOD} :\n")
        for path, line, url in bad:
            print(f"  {path}:{line}\n    {url}")
        print("\nFix the builder that writes them, not the built file, then rebuild.")
        return 1
    print(f"URLs: every address is {GOOD}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
