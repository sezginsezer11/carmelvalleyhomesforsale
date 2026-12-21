"""Hand-written copy for area and school pages.

Each page can have tools/guides/<slug>.json, written for that page alone (no shared sentences):

    {
      "lead":  "Intro paragraph under the H1.",
      "hero":  {"img": "area/place/photo.jpg", "wh": [2400, 1350], "alt": "...", "caption": "..."},
      "sections": [{"h2": "Heading", "paras": ["Paragraph", "..."],
                    "media": [{"img": "area/place/photo.jpg", "wh": [w, h], "alt": "...", "caption": "..."}]}],
      "faq": [["Question?", "Answer with {m12} style numbers filled in from the sales data."]],
      "reviewed": "2026-12-14"
    }

Media (optional) comes from the shared photo library at photos.liveincarmelvalley.com, which resizes
each photo for the screen it is going to. A media item is either a photo (`img`) or a short muted
loop (`video`, the key without the -1080/-720 ending, plus `poster`); `wide` puts one item across the
full column, and the rest share a row. `wh` is the file's own pixel size, so the browser keeps the
space before it loads and nothing is cropped. Posters and clips live in the library's `video/` folder.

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
PHOTOS = "https://photos.liveincarmelvalley.com"
WIDTHS = (640, 960, 1280, 1600, 2000)


def photo_src(path, w, q=78, meta="keep"):
    return f"{PHOTOS}/cdn-cgi/image/width={w},format=auto,quality={q},metadata={meta}/{path}"


def srcset(path):
    return ", ".join(f"{photo_src(path, w)} {w}w" for w in WIDTHS)


def _cap(m):
    return f'<figcaption>{m["caption"]}</figcaption>' if m.get("caption") else ""


def photo_fig(m, sizes, eager=False):
    """One photo: the library serves the size the screen needs; height comes from the file's own shape."""
    w, h = m.get("wh", (1600, 900))
    load = ' fetchpriority="high"' if eager else ' loading="lazy"'
    return (f'<figure class="gfig"><img src="{photo_src(m["img"], 1280)}" srcset="{srcset(m["img"])}" sizes="{sizes}" '
            f'width="{w}" height="{h}" alt="{m["alt"]}"{load} decoding="async">{_cap(m)}</figure>')


def video_fig(m, sizes):
    """A short muted loop. The clip itself is fetched only once it is nearly on screen (see LOOP_JS)."""
    w, h = m.get("wh", (1920, 1080))
    return (f'<figure class="gfig"><video class="gloop" width="{w}" height="{h}" muted loop playsinline preload="none" '
            f'poster="{photo_src(m["poster"], 1280)}" data-src="{PHOTOS}/{m["video"]}-1080.mp4" '
            f'data-src-sd="{PHOTOS}/{m["video"]}-720.mp4" aria-label="{m["alt"]}"></video>{_cap(m)}</figure>')


def media_html(items):
    """Lay the section's pictures out: a `wide` one on its own, the others side by side."""
    out, row = "", []

    def flush():
        nonlocal row, out
        if row:
            sizes = "(max-width: 860px) 92vw, 560px" if len(row) == 1 else "(max-width: 860px) 92vw, 380px"
            out += f'<div class="gpair">{"".join(fig(m, sizes) for m in row)}</div>'
            row = []

    def fig(m, sizes):
        return video_fig(m, sizes) if m.get("video") else photo_fig(m, sizes)

    for m in items:
        if m.get("wide"):
            flush()
            out += fig(m, "(max-width: 1200px) 94vw, 1100px")
        else:
            row.append(m)
    flush()
    return f'<div class="gmedia">{out}</div>' if out else ""


def has_video(g):
    return bool(g) and any(m.get("video") for s in g.get("sections", []) for m in s.get("media", []))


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
  /* the text column and the pictures share one centre line: the pictures are wider than the text,
     so a left-aligned column would leave them hanging off to the right */
  .guide-copy .gc{max-width:760px;margin-left:auto;margin-right:auto}
  .guide-copy h2{font-size:22px;font-weight:800;letter-spacing:-.01em;margin:22px 0 8px}
  .guide-copy .gc:first-child h2{margin-top:0}
  .guide-copy p{font-size:16px;line-height:1.65;color:#2e3740;margin-top:10px}
  .byline{font-size:13px;color:#46555f;margin-top:10px}

  /* ---- pictures in the copy: wider than the text column, never cropped ---- */
  .gmedia{margin:22px auto 30px;display:grid;gap:18px;max-width:1100px}
  .gpair{display:grid;grid-template-columns:repeat(auto-fit,minmax(290px,1fr));gap:18px}
  .gfig{margin:0;min-width:0}
  .gfig img,.gfig video{width:100%;height:auto;display:block;border-radius:14px;background:var(--mist)}
  .gfig figcaption{font-size:13px;line-height:1.5;color:var(--label);margin-top:10px;padding-left:12px;
    border-left:2px solid #c9a96e}
  /* the page hero: full width, its own shape */
  .ar-shot{margin:0;position:relative;background:var(--mist)}
  .ar-shot img{width:100%;height:auto;display:block}
  .ar-shot figcaption{font-size:12.5px;color:var(--label);padding:10px 0 0}
  @media(max-width:760px){
    .gmedia{margin:18px 0 24px}
    .gfig figcaption{font-size:12.5px}
  }
"""

# The loops are muted, 4-5 seconds and silent decoration, so they load only when they are nearly on
# screen, pause off screen, and never start for a visitor who asked for less motion.
LOOP_JS = """
(function(){
  var v=[].slice.call(document.querySelectorAll('video.gloop'));
  if(!v.length)return;
  var still=window.matchMedia&&window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var save=navigator.connection&&(navigator.connection.saveData||/2g/.test(navigator.connection.effectiveType||''));
  if(still||save)return;                       /* the poster stays, nothing is downloaded */
  var small=window.matchMedia&&window.matchMedia('(max-width: 900px)').matches;
  function start(el){
    if(!el.getAttribute('src')){
      el.setAttribute('src',(small&&el.dataset.srcSd)||el.dataset.src);
    }
    var p=el.play();if(p&&p.catch)p.catch(function(){});
  }
  if(!('IntersectionObserver' in window))return;
  var io=new IntersectionObserver(function(es){
    es.forEach(function(e){ if(e.isIntersecting)start(e.target); else if(e.target.getAttribute('src'))e.target.pause(); });
  },{rootMargin:'200px 0px'});
  v.forEach(function(el){io.observe(el);});
})();
"""


def hero_html(g):
    """Full-width picture under the breadcrumb, at its own proportions."""
    h = g and g.get("hero")
    if not h:
        return ""
    w, ht = h.get("wh", (2400, 1350))
    cap = f'<figcaption><div class="wrap">{h["caption"]}</div></figcaption>' if h.get("caption") else ""
    return (f'<figure class="ar-shot"><img src="{photo_src(h["img"], 1600)}" srcset="{srcset(h["img"])}" '
            f'sizes="100vw" width="{w}" height="{ht}" alt="{h["alt"]}" fetchpriority="high" decoding="async">{cap}</figure>')


def hero_og(g):
    """The hero doubles as the picture shown when the page is shared."""
    h = g and g.get("hero")
    if not h:
        return ""
    src = photo_src(h["img"], 1600).replace("format=auto", "format=jpeg")
    return f'<meta property="og:image" content="{src}">\n<meta property="og:image:alt" content="{h["alt"]}">'



def sections_html(g, stats):
    if not g.get("sections"):
        return ""
    body = ""
    for s in g["sections"]:
        body += (f'<div class="gc"><h2>{fill(s["h2"], stats)}</h2>'
                 + "".join(f"<p>{fill(p, stats)}</p>" for p in s["paras"]) + "</div>")
        body += media_html(s.get("media", []))
    return f'<section class="guide-copy" id="guide">\n  <div class="wrap">{body}</div>\n</section>'


def faqs(g, stats):
    return [(fill(q, stats), fill(a, stats)) for q, a in g.get("faq", [])]
