#!/usr/bin/env python3
"""Build the two legal pages: /privacy-policy/ and /terms-of-use/.

    python3 tools/build_legal.py

Shell (CSS, masthead, contact block, footer, scroll script) comes from
tools/community-template.html so the look stays in sync with every other page.
The pages are noindex and stay out of the sitemap and llms files. Footer links
to them live in the template's footer-bottom nav.

Keep the privacy policy true to what the site actually loads. Re-check it when
adding analytics, a pixel, a form or a new embed: today the site's own pages set
no cookies, and the RealScout listings iframe (assets/rs-embed.js) is the only
part that sets cookies or runs a pixel. Stdlib only.
"""
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOOLS = os.path.join(ROOT, "tools")
SITE = "https://www.carmelvalleyhomesforsale.com"
UPDATED = "December 9, 2026"
EMAIL = "sez@carmelvalley.com"

PRIVACY = f"""
<p class="lg-date">Last updated {UPDATED}</p>
<p class="lg-lead">This policy explains what happens to your information when you visit carmelvalleyhomesforsale.com. The short version: the pages of this site set no cookies, run no analytics and have no sign-up forms. The live listings search inside some pages is run by RealScout, which has its own cookies and its own privacy policy. We never sell your personal information.</p>

<h2>Who we are</h2>
<p>This website is run by Sez Sezer, a real estate agent with Keller Williams Realty (California DRE #01988197), 12750 High Bluff Drive, San Diego, CA 92130. In this policy, &ldquo;we&rdquo; and &ldquo;us&rdquo; mean Sez Sezer.</p>

<h2>Information you give us</h2>
<p>You can reach us by phone or email from links on this site. When you do, we receive what you choose to share, such as your name, email address, phone number and what you are looking for in a home. We use it to answer you and to help with your purchase or sale.</p>
<p>If you sign up or save a search inside the RealScout listings search, RealScout collects what you enter there and passes your contact details to Sez Sezer so we can follow up with you.</p>

<h2>Information collected automatically</h2>
<ul>
  <li><strong>Server logs.</strong> The site is hosted on Cloudflare. Like any web host, Cloudflare receives your IP address, browser type and the pages you request, and uses them to deliver the site and protect it from attacks.</li>
  <li><strong>One saved setting.</strong> If you pause the video on the home page, your browser remembers that choice in its own storage, so it stays paused next time. It is never sent to us. Clearing your browser data removes it.</li>
</ul>

<h2 id="cookies">Cookies</h2>
<p>The pages of this site set no cookies of their own. Some parts load from other companies, and those companies may receive your IP address or set their own cookies:</p>
<ul>
  <li><strong>RealScout listings search.</strong> Pages with &ldquo;for sale now&rdquo; listings embed RealScout&rsquo;s home search. It loads once you scroll, tap or open it. RealScout sets its own cookies, for example to keep your session and saved searches, and its pages can include advertising tools such as the Meta (Facebook) Pixel. See <a href="https://www.realscout.com/terms-and-policies" target="_blank" rel="noopener">RealScout&rsquo;s privacy policy</a>.</li>
  <li><strong>Fonts and map tools.</strong> Text fonts come from Google Fonts. The maps use the Leaflet and MapLibre libraries (served by cdnjs and unpkg) with map images from OpenFreeMap and, in satellite view, Esri. These services receive your IP address when they send files to your browser. We don&rsquo;t use them to track you.</li>
  <li><strong>Links.</strong> Links to Google Maps, school districts and our other websites follow those sites&rsquo; own policies once you click.</li>
</ul>
<p>You can block or delete cookies in your browser settings. The site still works without them; only RealScout features such as saved searches may stop working.</p>

<h2>How we use and share information</h2>
<ul>
  <li>To answer your questions and help you buy or sell a home.</li>
  <li>To keep the records a real estate brokerage must keep. Keller Williams Realty, the brokerage Sez Sezer works under, may see those records.</li>
  <li>To keep the site running and secure.</li>
  <li>When the law requires it, for example a valid court order.</li>
</ul>
<p>We don&rsquo;t sell your personal information, and we don&rsquo;t share it with anyone for their own marketing.</p>

<h2>Do Not Track and Global Privacy Control</h2>
<p>The pages of this site don&rsquo;t track you across websites, so they work the same whether or not your browser sends a Do Not Track or Global Privacy Control signal. RealScout handles those signals under its own policy.</p>

<h2>How long we keep it</h2>
<p>We keep emails, notes and transaction records for as long as we are working together and then as long as California real estate law and our brokerage require. Information we no longer need is deleted.</p>

<h2>Your choices and California rights</h2>
<p>You can ask us what personal information we hold about you, ask us to correct it, or ask us to delete it. Email <a href="mailto:{EMAIL}">{EMAIL}</a> or call <a href="tel:+18584366585">(858) 436-6585</a>. We will answer within 45 days, and we won&rsquo;t treat you differently for asking. We may need to keep some records the law requires, and we will tell you if so. To stop emails from us, reply and ask, or use the unsubscribe link in the email.</p>

<h2>Children</h2>
<p>This site is for adults buying or selling homes. We don&rsquo;t knowingly collect information from children under 16.</p>

<h2>Security</h2>
<p>The site is served only over encrypted HTTPS connections. No method of sending or storing information is perfectly secure, so please don&rsquo;t email sensitive financial details such as account numbers.</p>

<h2>Changes to this policy</h2>
<p>If what the site collects changes, for example if we add a contact form or analytics, we will update this page and the date at the top before the change goes live.</p>

<h2>Contact</h2>
<p>Sez Sezer, Keller Williams Realty<br>12750 High Bluff Drive, San Diego, CA 92130<br><a href="tel:+18584366585">(858) 436-6585</a> &middot; <a href="mailto:{EMAIL}">{EMAIL}</a></p>
"""

TERMS = f"""
<p class="lg-date">Last updated {UPDATED}</p>
<p class="lg-lead">These terms apply when you use carmelvalleyhomesforsale.com. By using the site you agree to them. If you don&rsquo;t agree, please don&rsquo;t use the site.</p>

<h2>Who runs this site</h2>
<p>The site is run by Sez Sezer, a real estate agent with Keller Williams Realty (California DRE #01988197), 12750 High Bluff Drive, San Diego, CA 92130. Each Keller Williams office is independently owned and operated.</p>

<h2>Information only, not advice</h2>
<p>The site gives general information about Carmel Valley homes, neighborhoods, schools and prices. It is not legal, tax, financial, lending or inspection advice. Talk to the right professional before you make a decision.</p>

<h2>Accuracy of the information</h2>
<ul>
  <li><strong>Prices and sales.</strong> Sold prices, price ranges and market figures come from MLS and public records and are deemed reliable but not guaranteed. They change as homes sell.</li>
  <li><strong>Listings.</strong> Homes for sale are shown through RealScout from MLS data. A listing can sell, change price or be withdrawn before the search updates.</li>
  <li><strong>Schools.</strong> School areas and boundaries can change. Always confirm the school for a specific address with the school district before you rely on it.</li>
  <li><strong>Home sizes and floor plans.</strong> Floor-plan sizes and bedroom counts are estimates from the original floor plans, not measurements of the homes. Homes as built, remodeled or measured for a listing can be larger or smaller.</li>
  <li><strong>Fees and taxes.</strong> HOA dues, Mello-Roos and property tax figures are estimates. Confirm current amounts with the HOA, the county and the title or escrow company.</li>
</ul>
<p>Please check anything that matters to your decision independently. We are not responsible for errors in information that comes from MLS, public records or other third parties.</p>

<h2>No agency relationship from using the site</h2>
<p>Using the site, reading its pages or contacting us does not make Sez Sezer your agent. An agency relationship starts only when you sign a written agreement. This site is not intended to solicit properties that are already listed with another broker, and it is not any homeowners association or its management company.</p>

<h2>Listing search</h2>
<p>The listings search is provided by RealScout under its own <a href="https://www.realscout.com/terms-and-policies" target="_blank" rel="noopener">terms</a>. MLS listing information is for your personal, non-commercial use to find homes you may want to buy. You may not use it for any other purpose.</p>

<h2>Using the content</h2>
<p>The text, maps, charts and photos on this site belong to Sez Sezer or to the people who licensed them to us. You may view and share pages for your own personal use, and you may link to any page. Please don&rsquo;t copy large parts of the site, republish it, or use automated tools to collect its content without written permission.</p>

<h2>Links to other websites</h2>
<p>The site links to other websites, including school districts, Google Maps, RealScout and our other Carmel Valley sites. We don&rsquo;t control other companies&rsquo; websites and aren&rsquo;t responsible for their content or practices.</p>

<h2>No warranties</h2>
<p>The site is provided &ldquo;as is&rdquo; and &ldquo;as available.&rdquo; To the fullest extent the law allows, we make no warranties that the site will be accurate, complete, uninterrupted or free of errors.</p>

<h2>Limit of liability</h2>
<p>To the fullest extent the law allows, Sez Sezer and Keller Williams Realty are not liable for any loss that comes from using or relying on this site or the information on it. Nothing in these terms limits a right that the law says can&rsquo;t be limited.</p>

<h2>Fair housing</h2>
<p>We support the Fair Housing Act and the Equal Opportunity Housing Program. We don&rsquo;t discriminate on the basis of race, color, religion, sex, disability, familial status, national origin or any other status protected by California law.</p>

<h2>Privacy</h2>
<p>Our <a href="/privacy-policy/">Privacy Policy</a> explains what information the site collects and how it is used.</p>

<h2>Governing law</h2>
<p>These terms are governed by California law. Any dispute about the site belongs in the state or federal courts in San Diego County, California.</p>

<h2>Changes to these terms</h2>
<p>We may update these terms. The date at the top shows when they last changed. Using the site after a change means you accept the new terms.</p>

<h2>Contact</h2>
<p>Sez Sezer, Keller Williams Realty<br>12750 High Bluff Drive, San Diego, CA 92130<br><a href="tel:+18584366585">(858) 436-6585</a> &middot; <a href="mailto:{EMAIL}">{EMAIL}</a></p>
"""

PAGES = [
    ("/privacy-policy/", "Privacy Policy",
     "Privacy Policy | Carmel Valley Homes for Sale",
     "What carmelvalleyhomesforsale.com collects, the cookies set by the RealScout listings search, and how to ask about or delete your information.",
     PRIVACY),
    ("/terms-of-use/", "Terms of Use",
     "Terms of Use | Carmel Valley Homes for Sale",
     "The terms for using carmelvalleyhomesforsale.com: information only, accuracy of listings and sold data, no agency relationship, and California law.",
     TERMS),
]

CSS = """
  /* ============ LEGAL PAGES ============ */
  .legal{padding:22px 0 56px}
  .legal .wrap{max-width:760px}
  .legal h1{font-size:clamp(28px,4vw,38px);font-weight:800;letter-spacing:-.015em;line-height:1.15;margin-bottom:6px}
  .legal .lg-date{font-size:13.5px;font-weight:600;color:var(--label);margin-bottom:18px}
  .legal .lg-lead{font-size:17px;line-height:1.65;margin-bottom:8px}
  .legal h2{font-size:clamp(19px,2.4vw,22px);font-weight:800;letter-spacing:-.01em;margin:32px 0 10px;scroll-margin-top:90px}
  .legal p,.legal li{font-size:16px;line-height:1.7}
  .legal p{margin:0 0 12px}
  .legal ul{margin:0 0 12px;padding-left:20px}
  .legal li{margin-bottom:8px}
  .legal a{color:var(--ac);text-decoration:underline;text-underline-offset:2px}
"""


def main():
    tpl = open(os.path.join(TOOLS, "community-template.html"), encoding="utf-8").read()
    css = re.search(r"<style>(.*?)</style>", tpl, re.S).group(1)
    masthead = tpl[tpl.index("<!-- ============ PRIMARY NAVIGATION"):tpl.index("</header>") + len("</header>")]
    contact_footer = tpl[tpl.index("<!-- ============ CONTACT BLOCK"):tpl.index("</footer>") + len("</footer>")]
    contact_footer = contact_footer.replace("Thinking About {{name}}?", "Questions About Buying or Selling?").replace(
        "{{contact_lead}}", "Call or email Sez with any question about a Carmel Valley home, a neighborhood or your information on this site.")
    hide_js = tpl[tpl.rindex("<script>"):tpl.rindex("</script>") + len("</script>")]
    bottom_nav = tpl[tpl.index('<nav class="bottom-nav"'):]
    bottom_nav = bottom_nav[:bottom_nav.index("</nav>") + len("</nav>")]

    for path, h1, title, desc, body in PAGES:
        assert len(desc) <= 155, (path, len(desc))
        page = f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<meta name="robots" content="noindex, follow">
<link rel="canonical" href="{SITE}{path}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=IBM+Plex+Mono:wght@500;600&display=swap" media="print" onload="this.media='all'">
<style>{css}{CSS}</style>
</head>
<body>

{masthead}

<nav class="breadcrumb" aria-label="Breadcrumb">
  <div class="wrap"><a href="/">Home</a><span class="sep">/</span><span class="current">{h1}</span></div>
</nav>

<div class="legal">
  <div class="wrap">
    <h1>{h1}</h1>
{body}
  </div>
</div>

{contact_footer}

{bottom_nav}

{hide_js}
</body>
</html>
'''
        out = os.path.join(ROOT, path.strip("/"), "index.html")
        os.makedirs(os.path.dirname(out), exist_ok=True)
        open(out, "w", encoding="utf-8").write(page)
        print(f"wrote {os.path.relpath(out, ROOT)}")


if __name__ == "__main__":
    main()
