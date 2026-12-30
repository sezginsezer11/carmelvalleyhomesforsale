#!/usr/bin/env python3
"""Build area pages (Pacific Highlands Ranch, Torrey Hills, ...) from one shared design.

    python3 tools/build_area.py phr          # one area (keys: n s cch phr tdm th dmm rp)
    python3 tools/build_area.py              # every area that has a boundary

Inputs
- tools/kml/carmel-valley-areas.kml   area boundaries (your "Carmel Valley Area Maps" export)
- tools/atlas_data.json               neighborhood shapes (tools/build_atlas.py)
- tools/sold_data.py                  single-family sales; a sale belongs to an area when it
                                      sits inside the area boundary, so unnamed sales count too
- tools/schools.py                    elementary attendance areas (Del Mar Union map)
Shell (CSS, masthead, contact, footer) comes from tools/community-template.html. Stdlib only.
"""
import collections
import datetime
import html
import json
import os
import re
import statistics
import sys

TOOLS = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(TOOLS)
sys.path.insert(0, TOOLS)
from sold_data import size_cards, load_sales, AREA_LABELS  # noqa: E402
from schools import _placemarks, _inside, elementary_for, DMUSD_URL, SDUHSD_URL  # noqa: E402
from make_neighborhood import NEIGHBORHOOD_PAGES, SCHOOL_PAGES, slug  # noqa: E402
from build_communities_hub import load as load_hub, AREA_TEXT, COLORS  # noqa: E402
import guides  # noqa: E402

SITE = "https://www.carmelvalleyhomesforsale.com"
HUB = "/carmel-valley-neighborhoods/"
e = html.escape

# KML shape name -> area key (the export calls Torrey Highlands "Torrey Del Mar")
KML_AREA = {"Torrey Del Mar": "tdm", "Torrey Highlands": "tdm", "Pacific Highlands Ranch": "phr", "Del Mar Mesa": "dmm",
            "Carmel Country Highlands": "cch", "Torrey Hills": "th", "South of Del Mar Heights Road": "s",
            "North of Del Mar Heights Road": "n", "Rancho Pacifica": "rp"}
# Extra, hand-checked notes per area (shown under "Good to know"). Keep these factual.
# Areas whose page lists every community with homes, sizes, HOA, Mello-Roos and last sale.
GUIDE_AREAS = {"dmm"}
# Another network site owns "<area> homes for sale" here, so this page leads with the area name.
NAME_FOCUS = {"dmm": ("Del Mar Mesa, Carmel Valley: Communities, Prices &amp; HOA", "Del Mar Mesa, Carmel Valley"),
              # pacifichighlandsranchhomes.com owns "pacific highlands ranch homes for sale" (SEO plan, _network.md)
              "phr": ("Pacific Highlands Ranch Single-Family Neighborhoods &amp; Sold Prices", "Pacific Highlands Ranch Single-Family Neighborhoods"),
              # carmelvalley.com owns "torrey highlands homes for sale"
              "tdm": ("Torrey Highlands, Carmel Valley: Neighborhoods &amp; Sold Prices", "Torrey Highlands, Carmel Valley")}
# carmelvalley.com's own neighborhood pages, linked from this page's table where this site has no page of its
# own. Each address was read off carmelvalley.com's Pacific Highlands Ranch page and answered 200 (Dec 30, 2026).
CV = "https://www.carmelvalley.com/homes-for-sale/pacific-highlands-ranch/"
CV_PAGES = {"phr": {n: CV + s + "/" for n, s in {
    "Arabella": "arabella", "Vista Del Mar": "vista-del-mar", "Portico": "portico", "Casabella": "casabella",
    "Sendero Collection": "sendero-collection", "Almeria": "almeria", "Carmel": "carmel-community", "Cassavia": "casavia",
    "Verana": "verana", "Hampton Lane": "hampton-lane", "Olvera": "olvera", "Bordeaux": "bordeaux",
    "Santa Barbara": "santa-barbara", "Ivy": "elms-ivy", "Elms": "elms-ivy", "Vista Santa Fe": "vista-santa-fe",
    "Rancho Glens Estates": "rancho-glens-estates", "Soleil at Bordeaux": "soleil-bordeaux", "Canterra": "canterra",
    "Watermark": "watermark", "Brightwater": "brightwater", "Costa Del Sol": "costa-del-sol",
    "Manzanita Trail": "manzanita-trail", "Artesana": "artesana", "Santa Rosa": "santa-rosa", "Palomar": "palomar",
    "Sterling": "sterling", "Terraza": "terraza", "Portofino": "portofino", "Meadowood": "meadowood",
    "Sendero": "sendero"}.items()}}
# Live listings for just this area, on a network site (RealScout's own neighborhood outlines miss most of PHR).
AREA_LISTINGS = {"phr": CV}
NOTES = {
    "dmm": ["Some Del Mar Mesa neighborhoods pay Mello-Roos (a special tax, such as a school or facilities CFD) on top of regular "
            "property tax, and others don't. It shows as a separate line on the property tax bill, so check the bill on every listing."],
    "phr": ["Many Pacific Highlands Ranch neighborhoods pay Mello-Roos (a special tax for local infrastructure) on top of "
            "regular property tax. The amount differs by neighborhood and year, so check the tax bill on every listing."],
}


def area_path(key):
    return f"/{slug(AREA_LABELS[key])}-homes-for-sale/"


def years_ago(n):
    t = datetime.date.today()
    try:
        return t.replace(year=t.year - n)
    except ValueError:
        return t.replace(year=t.year - n, day=28)


def short(n):
    return "${}M".format(("%.2f" % (n / 1e6 + 1e-9)).rstrip("0").rstrip(".")) if n >= 1e6 else "${:,.0f}K".format(n / 1e3)


def money(n):
    return "${:,.0f}".format(n)


def med(v):
    v = [x for x in v if x is not None]
    return statistics.median(v) if v else None


def span(p):
    """Low-high sold price, for showing what homes sold for (history, not an average)."""
    return f"{short(min(p))}&ndash;{short(max(p))}" if max(p) > min(p) else short(p[0])


def fmt_date(d):
    return f"{d.strftime('%b')} {d.day}, {d.year}"


def extras():
    """Builder, build years, gated status, the closest elementary and the map pins, where an area has them.

    tools/area_extras.json holds Sez's own neighborhood facts (see the file's own note on where they come
    from). An area that is not in it simply gets a map without those filters, pins and card lines.
    """
    with open(os.path.join(TOOLS, "area_extras.json"), encoding="utf-8") as f:
        return json.load(f)["areas"]


def area_shapes():
    out = {}
    for name, polys in _placemarks(os.path.join(TOOLS, "kml", "carmel-valley-areas.kml")):
        k = KML_AREA.get(name)
        if k:
            out.setdefault(k, []).extend(p for p in polys if len(p) > 4)  # drop stray slivers
    return out


EXTRAS = {}


def reels_html(ex, label):
    """A row of tall cards, one short muted drone loop each (assets/reels.js, assets/reels.css).

    The clips and their posters are Sez's own, in the photo library under <area>/video/reels/. Without
    JavaScript each card is simply a link to the page it names; reduced-motion and data-saver visitors
    keep the still. An area with no reels in tools/area_extras.json gets no row at all.
    """
    rl = ex.get("reels")
    if not rl:
        return ""
    cards = ""
    for r in rl:
        v = f"pacific-highlands-ranch/video/reels/phr-reel-{r['key']}"
        poster = v + "-poster.jpg"
        ss = ", ".join(f"{guides.photo_src(poster, w, 45, 'none')} {w}w" for w in (360, 540, 720))
        cards += (f'<a class="reel" href="{r["href"]}" data-cta="{r["cta"]}">'
                  f'<img src="{guides.photo_src(poster, 540, 45, "none")}" srcset="{ss}" sizes="(max-width: 760px) 41vw, 236px" '
                  f'width="720" height="1280" alt="{r["alt"]}" loading="lazy" decoding="async">'
                  f'<video muted playsinline loop preload="none" aria-hidden="true" tabindex="-1" data-src="{guides.PHOTOS}/{v}.mp4"></video>'
                  f'<span class="reel-label">{r["label"]}</span></a>')
    intro = ex.get("reels_intro", f"Short drone clips Sez shot around {label}. Tap one to watch full screen.")
    return (f'<section class="reels-sec" id="from-above">\n  <div class="wrap"><h2 class="h3">{label} from above</h2>'
            f'<p class="note">{intro} <button class="reels-pause" type="button" aria-pressed="false" hidden>Pause videos</button></p></div>'
            f'<div class="reels">{cards}</div>\n</section>')


def build(key, shapes, hub_comms, all_rows):
    global EXTRAS
    if not EXTRAS:
        EXTRAS = extras()
    label, path = AREA_LABELS[key], area_path(key)
    rings = shapes[key]
    inside = lambda r: r.get("lat") and any(_inside(r["lng"], r["lat"], p) for p in rings)  # noqa: E731
    rows = [r for r in all_rows if inside(r)]
    five = [r for r in rows if r["_d"] >= years_ago(5)]
    t12 = [r for r in rows if r["_d"] >= years_ago(1)]
    cv5 = [r for r in all_rows if r["_d"] >= years_ago(5)]
    if len(five) < 10:
        raise SystemExit(f"{label}: only {len(five)} sales in 5 years")
    if not t12:
        raise SystemExit(f"{label}: no sales in the last 12 months")
    # Medians, $/sq ft and days on market use the last 12 months; 5 years is only for sales history.
    cv12 = [r for r in cv5 if r["_d"] >= years_ago(1)]
    m12, cv_m12 = med([r["close_price"] for r in t12]), med([r["close_price"] for r in cv12])
    psf = med([r["close_price"] / r["living_area"] for r in t12 if r.get("living_area")])
    dom = med([r.get("days_on_market") for r in t12])
    yb = sorted(r["year_built"] for r in five if r.get("year_built"))
    today = datetime.date.today()
    stamp = f'{today.strftime("%B")} {today.day}, {today.year}'

    # neighborhoods in this area (the hub's single-family list)
    comms = [c for c in hub_comms if c.get("sub") == key]
    by_name = collections.defaultdict(list)
    for r in five:
        by_name[(r.get("community_name") or "").strip().lower()].append(r)
    nb = []
    for c in comms:
        g = by_name.get(c["n"].lower(), [])
        ybs = [r["year_built"] for r in g if r.get("year_built")]
        g12 = [r["close_price"] for r in g if r["_d"] >= years_ago(1)]  # prices shown: last 12 months only
        nb.append({"n": c["n"], "homes": c.get("homes"), "sales": len(g), "prices": [r["close_price"] for r in g],
                   "med": med(g12), "n12": len(g12), "p12": g12,
                   "built": (f"{min(ybs)}" if min(ybs) == max(ybs) else f"{min(ybs)}&ndash;{max(ybs)}") if ybs else "",
                   "yrs": [min(ybs), max(ybs)] if ybs else None,
                   "url": NEIGHBORHOOD_PAGES.get(c["n"]) or CV_PAGES.get(key, {}).get(c["n"]), "p": c["p"]})
    nb.sort(key=lambda x: (-x["n12"], -x["sales"], x["n"]))
    nb_rows = ""
    for x in nb:
        name_html = '<a href="%s">%s</a>' % (x["url"], e(x["n"])) if x["url"] else e(x["n"])
        meta = " &middot; ".join(s for s in ["%s homes" % x["homes"] if x["homes"] else "",
                                             "built " + x["built"] if x["built"] else ""] if s)
        nb_rows += ('<tr id="n-%s"><td class="nm">%s<span>%s</span></td><td class="num">%s</td><td class="num">%s</td></tr>'
                    % (slug(x["n"]), name_html, meta, x["n12"] or "&mdash;", span(x["p12"]) if x["p12"] else "&mdash;"))
    priced = [x for x in nb if x["n12"] >= 3]
    lo = min(priced, key=lambda x: x["med"]) if priced else None
    hi = max(priced, key=lambda x: x["med"]) if priced else None

    # every community: homes, sizes, HOA, Mello-Roos, last sale (all years, so small enclaves still show)
    guide_html, hoa_faq = "", None
    if key in GUIDE_AREAS:
        from build_communities import hoa_info, hoa_fee_text, MELLO_TEXT
        all_by = collections.defaultdict(list)
        for r in all_rows:  # by community name: some homes sit just outside the drawn area outline
            all_by[(r.get("community_name") or "").strip().lower()].append(r)
        cards, known_fee = [], []
        for x in sorted(nb, key=lambda x: (-(x["homes"] or 0), x["n"])):
            g = all_by.get(x["n"].lower(), [])
            h = hoa_info(x["n"])
            sizes = sorted(r["living_area"] for r in g if r.get("living_area"))
            hoa_txt = ("No HOA" if h["status"] == "no" else f'HOA {hoa_fee_text(h)}/mo' if h["status"] == "yes" and h.get("fee_low")
                       else "HOA: yes" if h["status"] == "yes" else "HOA: ask me")
            if h["status"] == "yes" and h.get("fee_low"):
                known_fee.append(f'{x["n"]} ({hoa_fee_text(h).replace("&ndash;", " to ")} a month)')
            bits = [b for b in [f'{x["homes"]} homes' if x["homes"] else "", f'built {x["built"]}' if x["built"] else "",
                                (f"{sizes[0]:,}&ndash;{sizes[-1]:,} sq ft" if sizes[-1] > sizes[0] else f"{sizes[0]:,} sq ft") if sizes else ""] if b]
            last = f'Last sale {short(g[0]["close_price"])}, {g[0]["_d"].strftime("%b")} {g[0]["_d"].year}' if g else "No recent MLS sales"
            mello = f'Mello-Roos: {MELLO_TEXT[h["mello"]].lower()}' if h.get("mello") in MELLO_TEXT else ""
            name_html = f'<a href="{x["url"]}">{e(x["n"])}</a>' if x["url"] else e(x["n"])
            cards.append(f'<div class="bc"><div class="bc-h"><h3>{name_html}</h3><b>{hoa_txt}</b></div>'
                         f'<div class="bc-m">{" &middot; ".join(bits)}</div>'
                         f'<div class="bc-m">{" &middot; ".join(b for b in [last, mello] if b)}</div></div>')
        guide_html = f'''<section id="communities" style="padding-top:8px">
  <div class="wrap">
    <h2 class="h3">Every community in {e(label)}: HOA, sizes and last sale</h2>
    <div class="bcs guide">{"".join(cards)}</div>
    <p class="note">Sizes and last sale come from single-family MLS sales (all years on record). HOA fees are from recent listings; confirm the current amount with the HOA.</p>
  </div>
</section>'''
        hoa_faq = (f"Do homes in {label} have an HOA?",
                   "It depends on the community. " + (f"Recent listings show HOA dues in {', '.join(known_fee)}. " if known_fee else "")
                   + "Several of the smaller custom-home enclaves have small or no associations, so check each listing; the community list on this page shows what we know for each one.")

    # price by home size
    bed_cards = size_cards(t12, span, short, min_sales=2)

    # schools
    elem = collections.Counter(elementary_for(r.get("lat"), r.get("lng")) for r in five)
    known = [(s, n) for s, n in elem.most_common() if s]
    unknown = elem.get(None, 0)
    school_rows = "".join(
        '<li><span>%s</span><span class="cnt">%d%% of sales</span></li>'
        % ('<a href="%s">%s</a>' % (SCHOOL_PAGES[s], e(s)) if s in SCHOOL_PAGES else e(s), round(100 * n / len(five)))
        for s, n in known)
    if unknown:
        school_rows += (f'<li><span>Other schools, mostly Solana Beach School District</span>'
                        f'<span class="cnt">{round(100 * unknown / len(five))}% of sales</span></li>')

    recent = "".join(
        f'<tr><td class="addr">{e(r.get("address") or "")}<span>{e(r.get("community_name") or "")}</span></td>'
        f'<td class="num">{r.get("beds_total") or "&mdash;"} / {r.get("baths_total") or "&mdash;"}</td>'
        f'<td class="num price">{money(r["close_price"])}</td><td class="num">{fmt_date(r["_d"])}</td></tr>' for r in rows[:10])

    vs = "above" if m12 > cv_m12 else "below"
    notes = " ".join(e(n) for n in NOTES.get(key, []))
    faqs = [
        (f"How much does a house in {label} cost?",
         f"In the last 12 months, {len(t12)} single-family homes in {label} sold at a median of {money(m12)} (about {money(psf)} per sq ft), "
         f"{vs} the Carmel Valley median of {money(cv_m12)}. They sold for between "
         f"{money(min(r['close_price'] for r in t12))} and {money(max(r['close_price'] for r in t12))}."),
        (f"Which neighborhoods are in {label}?",
         f"{label} has {len(comms)} single-family neighborhoods, including {', '.join(x['n'] for x in nb[:6])}."
         + (f" Among those with at least three sales in the last 12 months, {lo['n']} had the lowest median ({short(lo['med'])}) and {hi['n']} the highest ({short(hi['med'])})."
            if lo and hi and lo is not hi else "")),
        (f"How old are the homes in {label}?",
         f"Homes that sold in the last 5 years were built between {yb[0]} and {yb[-1]}, with a median year of {yb[len(yb) // 2]}."),
        (f"What schools serve {label}?",
         ("Elementary school depends on the street: " + ", ".join(f"{s} ({round(100 * n / len(five))}% of recent sales)" for s, n in known[:4])
          + (", and Solana Beach School District schools for much of the rest" if unknown else "") + ". "
          if known else "Most homes are served by Solana Beach School District elementary schools. ")
         + "High school is Torrey Pines High, with Canyon Crest Academy and San Dieguito Academy by lottery. Confirm any address with the district."),
        (f"How fast do homes sell in {label}?",
         f"Over the last 12 months, the median home sold in {round(dom)} days on market."),
    ]
    if key in NOTES:
        faqs.insert(3, (f"Do homes in {label} pay Mello-Roos?", NOTES[key][0]))
    if hoa_faq:
        faqs.insert(3, hoa_faq)
    guide = guides.load(path.strip("/"))
    if guide:
        p12 = [r["close_price"] for r in t12]
        stats = {"m12": money(m12), "m12s": short(m12), "psf": money(psf), "n12": len(t12), "dom": round(dom),
                 "cv_m12": money(cv_m12), "lo": money(min(p12)), "hi": money(max(p12)), "comms": len(comms)}
        faqs = guides.faqs(guide, stats)
    faq_html = "\n".join(f'      <details><summary>{e(q)}</summary><p>{e(a)}</p></details>' for q, a in faqs)
    ld = [
        {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": SITE + "/"},
            {"@type": "ListItem", "position": 2, "name": "Neighborhoods", "item": SITE + HUB},
            {"@type": "ListItem", "position": 3, "name": label, "item": SITE + path}]},
        {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faqs]},
    ]
    jsonld = "\n".join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>' for x in ld)

    tpl = open(os.path.join(TOOLS, "community-template.html"), encoding="utf-8").read()
    css = re.search(r"<style>(.*?)</style>", tpl, re.S).group(1)
    masthead = tpl[tpl.index("<!-- ============ PRIMARY NAVIGATION"):tpl.index("</header>") + len("</header>")]
    contact_footer = tpl[tpl.index("<!-- ============ CONTACT BLOCK"):tpl.index("</footer>") + len("</footer>")]
    contact_footer = contact_footer.replace("Thinking About {{name}}?", f"Looking in {label}?").replace(
        "{{contact_lead}}", f"Tell me your budget and must-haves and I&rsquo;ll send you the {label} homes that fit, including ones that haven&rsquo;t hit the market yet.")
    hide_js = tpl[tpl.rindex("<script>"):tpl.rindex("</script>") + len("</script>")]

    title = html.unescape(NAME_FOCUS[key][0]) if key in NAME_FOCUS else f"{label} Homes for Sale | Carmel Valley, San Diego 92130"
    h1 = NAME_FOCUS[key][1] if key in NAME_FOCUS else f"{label} Homes for Sale"
    desc = f"{label} single-family homes in Carmel Valley: 12-month median {short(m12)}, {len(comms)} neighborhoods, sold prices, schools and a map."
    if len(desc) > 160:
        desc = f"{label} homes in Carmel Valley: 12-month median {short(m12)}, {len(comms)} neighborhoods, sold prices and a map."
    color = COLORS.get(key, "#0b5c8c")
    # ---- the neighborhood map (assets/nmap.js): the area outline, every neighborhood with the facts this
    # area has, and the school/park/shopping pins that fall inside it. Anything missing is simply left out.
    area_ring = [[[round(y, 5), round(x, 5)] for x, y in p] for p in rings]
    ex = EXTRAS.get(key, {})
    facts = ex.get("facts", {})
    nbd = []
    for x in nb:
        f = facts.get(x["n"], {})
        o = {"n": x["n"], "p": x["p"]}
        if x["url"]:
            o["u"] = x["url"]
        if f.get("gated"):
            o["g"] = 1
        for src, dst in (("builder", "b"), ("years", "y"), ("school", "s"), ("miles", "d")):
            if f.get(src):
                o[dst] = f[src]
        if x["homes"] or f.get("homes"):
            o["h"] = x["homes"] or f["homes"]
        if x["yrs"]:
            o["yr"] = x["yrs"]
        if x["n12"]:
            o["k"] = x["n12"]
            if x["med"]:
                o["m"] = short(x["med"])
            if x["p12"]:
                o["r"] = span(x["p12"])
        elif x["sales"]:
            o["f"] = x["sales"]
        nbd.append(o)
    here = lambda la, ln: any(_inside(ln, la, p) for p in rings)  # noqa: E731
    sch = [{"n": s["name"], "lat": s["lat"], "lng": s["lng"], "d": s["district"], "g": s["grades"]}
           for s in ex.get("schools", []) if here(s["lat"], s["lng"])]
    pl = [{"n": p_["name"], "lat": p_["lat"], "lng": p_["lng"], "k": p_["kind"]}
          for p_ in ex.get("places", []) if here(p_["lat"], p_["lng"])]
    mapdata = json.dumps({"area": area_ring, "nb": nbd, "sch": sch, "pl": pl}, separators=(",", ":"))

    page = f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{SITE}{path}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Carmel Valley Homes for Sale">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{SITE}{path}">
<meta name="twitter:card" content="{"summary_large_image" if guide and guide.get("hero") else "summary"}">
{guides.hero_og(guide) if guide else ""}
<link rel="alternate" type="text/markdown" href="{SITE}{path}index.md">
<link rel="stylesheet" href="/assets/nmap.css">{'<link rel="stylesheet" href="/assets/reels.css">' if ex.get("reels") else ""}
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=IBM+Plex+Mono:wght@500;600&display=swap" media="print" onload="this.media='all'">
<link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/leaflet.min.css" integrity="sha384-c6Rcwz4e4CITMbu/NBmnNS8yN2sC3cUElMEMfP3vqqKFp7GOYaaBBCqmaWBjmkjb" crossorigin="anonymous" referrerpolicy="no-referrer">
<link rel="stylesheet" href="/assets/rs-embed.css?v=3">
<script src="/assets/rs-embed.js?v=3" defer></script>
<style>{css}{guides.CSS}
  /* ============ AREA PAGE ============ */
  .ar-hero{{padding:28px 0 8px}}
  .ar-shot+.ar-hero{{padding-top:20px}}
  .ar-hero .eyebrow{{display:inline-flex;align-items:center;gap:7px;font-size:12.5px;color:var(--lake);background:#e6f0f6;padding:5px 12px;border-radius:6px;font-weight:700;margin-bottom:12px}}
  .ar-hero .eyebrow i{{width:10px;height:10px;border-radius:50%;background:{color}}}
  .ar-hero h1{{font-size:clamp(28px,4.4vw,44px);font-weight:800;line-height:1.1;letter-spacing:-.02em;max-width:820px}}
  .ar-hero p{{font-size:16px;color:#3f4852;margin-top:12px;max-width:720px}}
  .leaflet-tooltip.lbl{{background:none;border:0;box-shadow:none;padding:0;color:#101418;font-weight:700;font-size:11px;text-shadow:0 0 3px #fff,0 0 3px #fff;white-space:nowrap}}
  .leaflet-tooltip.lbl::before{{display:none}}
  .note{{font-size:13px;color:var(--label);margin-top:10px}}
  .two{{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:28px;align-items:start}}
  .tbl{{width:100%;border-collapse:collapse;font-size:15px}}
  .tbl th{{text-align:left;font-size:12.5px;color:var(--label);font-weight:600;padding:0 8px 8px;border-bottom:1px solid var(--line)}}
  .tbl td{{padding:11px 8px;border-bottom:1px solid var(--mist);vertical-align:top}}
  .tbl tr[id]{{scroll-margin-top:90px}}
  .tbl tr:target td{{background:#eef5fa}}
  .tbl .num,.tbl th.num{{text-align:right;font-variant-numeric:tabular-nums;white-space:nowrap}}
  .tbl .nm{{font-weight:700}}
  .tbl .nm span,.tbl .addr span{{display:block;font-weight:400;font-size:12.5px;color:var(--label)}}
  .tbl .addr{{font-weight:600}}
  .tbl .price{{font-weight:700}}
  .bcs{{display:grid;gap:10px}}
  .bc{{border:1px solid var(--line);border-radius:12px;padding:12px 14px}}
  .bc-h{{display:flex;justify-content:space-between;align-items:baseline}}
  .bc h3{{font-size:15.5px;font-weight:700}}
  .bc-bar{{height:6px;background:#e6f0f6;border-radius:3px;margin:8px 0 6px}}
  .bc-bar i{{display:block;height:6px;background:var(--lake);border-radius:3px}}
  .bc-m{{font-size:13px;color:var(--label)}}
  .bcs.guide{{grid-template-columns:repeat(auto-fill,minmax(300px,1fr))}}
  .bcs.guide .bc-h{{gap:10px}}
  .bcs.guide .bc-h b{{font-size:13px;white-space:nowrap;color:var(--lake-dark)}}
  .bcs.guide .bc-m+.bc-m{{margin-top:2px}}
  .sch{{list-style:none;border:1px solid var(--line);border-radius:12px;overflow:hidden}}
  .sch li{{display:flex;justify-content:space-between;gap:12px;padding:12px 14px;border-top:1px solid var(--mist);font-weight:600}}
  .sch li:first-child{{border-top:0}}
  .sch .cnt{{font-weight:500;color:var(--label);white-space:nowrap}}
  .know{{background:#f2f7fa;border:1px solid #d3e4ee;border-radius:12px;padding:14px 16px;margin-top:14px;font-size:15px}}
  .h3{{font-size:18px;font-weight:800;margin-bottom:10px}}
  .scroll{{overflow-x:auto}}
  @media(max-width:760px){{
    .two{{grid-template-columns:minmax(0,1fr)}}
    .tbl{{font-size:13.5px}}
    .tbl td{{padding:10px 5px}}
  }}
</style>
</head>
<body>

{masthead}

<nav class="breadcrumb" aria-label="Breadcrumb">
  <div class="wrap"><a href="/">Home</a><span class="sep">/</span><a href="{HUB}">Neighborhoods</a><span class="sep">/</span><span class="current">{e(label)}</span></div>
</nav>

{guides.hero_html(guide) if guide else ""}

<section class="ar-hero" style="padding-left:0;padding-right:0">
  <div class="wrap">
    <span class="eyebrow"><i></i>Carmel Valley &middot; San Diego 92130</span>
    <h1>{e(h1)}</h1>
    <p>{guides.fill(guide["lead"], stats) if guide else e(AREA_TEXT.get(key, ""))}</p>
    {guides.byline(guide) if guide else ""}
  </div>
</section>

<section class="facts" style="padding-top:12px">
  <div class="wrap facts-grid">
    <div class="fact"><div class="num">{short(m12)}</div><div class="lbl">Median sale, last 12 mo</div></div>
    <div class="fact"><div class="num">{len(t12)}</div><div class="lbl">Sold, last 12 mo</div></div>
    <div class="fact"><div class="num">{len(comms)}</div><div class="lbl">Neighborhoods</div></div>
    <div class="fact"><div class="num">{round(dom)} days</div><div class="lbl">On market, last 12 mo</div></div>
  </div>
</section>

{guides.sections_html(guide, stats) if guide else ""}

<section id="map-section" style="padding-top:28px;padding-bottom:20px">
  <div class="wrap">
    <h2 class="h3">{e(label)} neighborhoods on the map</h2>
    <div class="nmap" data-key="{key}" data-label="Map of {e(label)} and its neighborhoods"></div>
    <p class="note">Tap a neighborhood for what its homes sold for. Boundaries are approximate.</p>
  </div>
</section>

{reels_html(ex, label)}

<section class="listings" id="listings" style="padding-top:12px;padding-bottom:16px">
  <div class="wrap">
    <div class="listings-head"><h2 class="listings-title">Carmel Valley houses for sale now</h2><span class="listings-tag">Live MLS</span></div>
    <p class="note" style="margin:-6px 0 12px">This search shows all of 92130. {f'For {e(label)} only, see the <a href="{AREA_LISTINGS[key]}">current {e(label)} listings</a> on carmelvalley.com, or ask me for every listing inside it.' if key in AREA_LISTINGS else f'Zoom the map to {e(label)}, or ask me for every listing inside it.'}</p>
    <div class="rs-embed" style="max-width:1100px;margin:0 auto">
      <iframe data-src="https://sezsezer.realscout.com/homesearch/map?ptype=SFR&amp;geo_type=zipcode&amp;geo_id=92130&amp;for_sale=1&amp;for_rent=0" title="Carmel Valley Single-Family Homes for Sale"></iframe>
    </div>
  </div>
</section>

<section id="neighborhoods">
  <div class="wrap two">
    <div>
      <h2 class="h3">Neighborhoods in {e(label)}</h2>
      <table class="tbl"><thead><tr><th>Neighborhood</th><th class="num">Sales, 12 mo</th><th class="num">Sold for, 12 mo</th></tr></thead>
      <tbody>{nb_rows}</tbody></table>
    </div>
    <div id="prices">
      <h2 class="h3">Prices by home size</h2>
      <div class="bcs">{bed_cards}</div>
      <p class="note">{len(t12)} single-family sales inside {e(label)}, last 12 months, as of {stamp}.</p>
    </div>
  </div>
</section>

{guide_html}

<section id="schools" style="padding-top:8px">
  <div class="wrap two">
    <div>
      <h2 class="h3">Elementary schools</h2>
      <ul class="sch">{school_rows}</ul>
      <p class="note">Share of the last 5 years of sales inside each attendance area. High school is Torrey Pines High; Canyon Crest Academy and San Dieguito Academy by lottery. Confirm any address with <a href="{DMUSD_URL}" target="_blank" rel="noopener">Del Mar Union</a>, Solana Beach SD or <a href="{SDUHSD_URL}" target="_blank" rel="noopener">San Dieguito Union HSD</a>.</p>
      {'<div class="know"><strong>Good to know.</strong> ' + notes + '</div>' if notes else ""}
    </div>
    <div id="sold">
      <h2 class="h3">Recently sold in {e(label)}</h2>
      <div class="scroll"><table class="tbl"><thead><tr><th>Address</th><th class="num">Bd / Ba</th><th class="num">Price</th><th class="num">Closed</th></tr></thead>
      <tbody>{recent}</tbody></table></div>
    </div>
  </div>
</section>

<section class="faq" id="faq">
  <div class="wrap">
    <div class="sec-head"><h2>{e(label)}{"" if key in NAME_FOCUS else " Homes"}: Common Questions</h2></div>
    <div class="faq-list">
{faq_html}
    </div>
  </div>
</section>

{contact_footer}

{jsonld}

<nav class="bottom-nav" aria-label="Jump to section">
  <a href="#map-section"><svg viewBox="0 0 24 24"><path d="M12 21s7-7.1 7-12a7 7 0 0 0-14 0c0 4.9 7 12 7 12z"/><circle cx="12" cy="9" r="2.5"/></svg>Map</a>
  <a href="#neighborhoods"><svg viewBox="0 0 24 24"><rect x="3" y="3" width="7" height="7" rx="1"/><rect x="14" y="3" width="7" height="7" rx="1"/><rect x="3" y="14" width="7" height="7" rx="1"/><rect x="14" y="14" width="7" height="7" rx="1"/></svg>Areas</a>
  <a href="#schools"><svg viewBox="0 0 24 24"><path d="M2 9l10-5 10 5-10 5z"/><path d="M6 11v5c0 1.5 2.7 3 6 3s6-1.5 6-3v-5"/></svg>Schools</a>
  <a href="#contact"><svg viewBox="0 0 24 24"><path d="M22 16.9v3a2 2 0 0 1-2.2 2 19.8 19.8 0 0 1-8.6-3.1 19.5 19.5 0 0 1-6-6A19.8 19.8 0 0 1 2.1 4.2 2 2 0 0 1 4.1 2h3a2 2 0 0 1 2 1.7c.1.9.4 1.8.7 2.7a2 2 0 0 1-.5 2.1L8 9.8a16 16 0 0 0 6 6l1.3-1.3a2 2 0 0 1 2.1-.4c.9.3 1.8.6 2.7.7a2 2 0 0 1 1.7 2z"/></svg>Contact</a>
  <a href="#" class="bn-menu" onclick="event.preventDefault();window.__showMasthead&&window.__showMasthead();document.getElementById('pnav').classList.toggle('open')"><svg viewBox="0 0 24 24"><path d="M3 6h18M3 12h18M3 18h18"/></svg>Menu</a>
</nav>

<script src="https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/leaflet.min.js" integrity="sha384-NElt3Op+9NBMCYaef5HxeJmU4Xeard/Lku8ek6hoPTvYkQPh3zLIrJP7KiRocsxO" crossorigin="anonymous" referrerpolicy="no-referrer"></script>
<script src="/assets/basemap.js"></script>
<script>window.NMAP=window.NMAP||{{}};window.NMAP['{key}']={mapdata};</script>
<script src="/assets/nmap.js" defer></script>{'<script src="/assets/reels.js" defer></script>' if ex.get("reels") else ""}
{f"<script>{guides.LOOP_JS}</script>" if guides.has_video(guide) else ""}
{hide_js}
</body>
</html>
'''
    left = re.findall(r"\{\{\w+\}\}", page)
    if left:
        raise SystemExit(f"unfilled placeholders: {sorted(set(left))}")
    dest = os.path.join(ROOT, path.strip("/"), "index.html")
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    open(dest, "w", encoding="utf-8").write(page)
    print(f"wrote {path}: {len(five)} sales in 5 yrs, {len(comms)} neighborhoods, {len(page)//1024} KB")


if __name__ == "__main__":
    EXTRAS = extras()
    shapes = area_shapes()
    _, hub_comms, _ = load_hub()
    rows = load_sales()
    for k in sys.argv[1:] or [k for k in AREA_LABELS if k in shapes]:
        if k not in shapes:
            raise SystemExit(f"no boundary for {k} in tools/kml/carmel-valley-areas.kml")
        build(k, shapes, hub_comms, rows)
