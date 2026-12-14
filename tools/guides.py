"""Hand-written copy for area and school pages.

Each page can have tools/guides/<slug>.json, written for that page alone (no shared sentences):

    {
      "lead":  "Intro paragraph under the H1.",
      "sections": [{"h2": "Heading", "paras": ["Paragraph", "..."]}],
      "faq": [["Question?", "Answer with {m12} style numbers filled in from the sales data."]],
      "reviewed": "2026-12-14"
    }

Numbers in braces come from the builder (see the `stats` dicts in build_area.py and build_school.py),
so the words are fixed but the figures stay current. Text may contain simple inline HTML (links, <b>).
Pages without a guide file keep the builder's standard copy.
"""
import datetime
import json
import os

DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "guides")
AUTHOR = "Sez Sezer"
DRE = "01988197"


def load(slug):
    f = os.path.join(DIR, slug + ".json")
    if not os.path.exists(f):
        return None
    with open(f, encoding="utf-8") as fh:
        return json.load(fh)


def fill(text, stats):
    return text.format_map(stats)


def byline(g):
    d = datetime.date.fromisoformat(g["reviewed"])
    return (f'<p class="byline">By {AUTHOR}, Keller Williams Realty &middot; DRE #{DRE} &middot; '
            f'Reviewed <time datetime="{d.isoformat()}">{d.strftime("%B")} {d.day}, {d.year}</time></p>')


CSS = """
  .guide-copy{padding-top:24px;padding-bottom:8px}
  .guide-copy .gc{max-width:760px}
  .guide-copy h2{font-size:22px;font-weight:800;letter-spacing:-.01em;margin:22px 0 8px}
  .guide-copy h2:first-child{margin-top:0}
  .guide-copy p{font-size:16px;line-height:1.65;color:#2e3740;margin-top:10px}
  .byline{font-size:13px;color:#46555f;margin-top:10px}
"""


def sections_html(g, stats):
    if not g.get("sections"):
        return ""
    body = ""
    for s in g["sections"]:
        body += f'<h2>{fill(s["h2"], stats)}</h2>' + "".join(f"<p>{fill(p, stats)}</p>" for p in s["paras"])
    return f'<section class="guide-copy" id="guide">\n  <div class="wrap"><div class="gc">{body}</div></div>\n</section>'


def faqs(g, stats):
    return [(fill(q, stats), fill(a, stats)) for q, a in g.get("faq", [])]
