#!/usr/bin/env python3
"""Restoration Direct — static site builder.
Wraps each fragment in _src/pages/ with the shared shell and writes to site/.
Run:  python3 _src/build.py
"""
import json, os, re, pathlib, html

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "_src"
OUT = ROOT / "docs"
CSS = (SRC / "site.css").read_text()

DOMAIN = "https://www.restorationdirect.com.au"   # <-- change if the domain differs

NAV = [
    ("index.html", "Home"),
    ("fire-smoke-damage-restoration.html", "Fire &amp; Smoke"),
    ("water-flood-damage-restoration.html", "Water &amp; Flood"),
    ("contents-soft-furnishings-restoration.html", "Contents"),
    ("pack-out-inventory-storage.html", "Pack-Out"),
    ("assessment-and-reporting.html", "Reporting"),
    ("for-insurers-adjusters-builders.html", "For Insurers"),
    ("capability-and-capacity.html", "Capability"),
    ("case-studies.html", "Case Studies"),
    ("resources.html", "Resources"),
]

LOCALBUSINESS = {
    "@context": "https://schema.org",
    "@type": "LocalBusiness",
    "@id": DOMAIN + "/#business",
    "name": "Restoration Direct",
    "alternateName": "Restoration Direct — Insurance Textile & Contents Restoration",
    "description": "Insurance restoration of textiles, soft furnishings and contents after fire, smoke, flood and water damage. Backed by the Master Dry Cleaners commercial plant.",
    "url": DOMAIN + "/",
    "telephone": "TBC — main claims line",
    "email": "TBC — claims intake inbox",
    "priceRange": "$$",
    "image": DOMAIN + "/images/plant-exterior.jpg",
    "logo": DOMAIN + "/images/logo.png",
    "address": {
        "@type": "PostalAddress",
        "streetAddress": "TBC — plant street address",
        "addressLocality": "TBC — suburb",
        "addressRegion": "VIC",
        "postalCode": "TBC",
        "addressCountry": "AU",
    },
    "geo": {"@type": "GeoCoordinates", "latitude": "TBC", "longitude": "TBC"},
    "areaServed": [{"@type": "State", "name": "Victoria"}],
    "parentOrganization": {
        "@type": "Organization",
        "name": "Master Dry Cleaners",
        "url": "https://www.masterdrycleaners.com.au/",
    },
    "openingHoursSpecification": [{
        "@type": "OpeningHoursSpecification",
        "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"],
        "opens": "TBC", "closes": "TBC",
    }],
    "sameAs": ["TBC — LinkedIn company page URL"],
}


def service_schema(name, desc, slug):
    return {
        "@context": "https://schema.org",
        "@type": "Service",
        "name": name,
        "description": desc,
        "serviceType": name,
        "url": f"{DOMAIN}/{slug}",
        "provider": {"@type": "LocalBusiness", "@id": DOMAIN + "/#business", "name": "Restoration Direct"},
        "areaServed": [{"@type": "State", "name": "Victoria"}],
        "audience": {"@type": "BusinessAudience", "audienceType": "Insurers, loss adjusters, claims managers and insurance builders"},
    }


def article_schema(title, desc, slug):
    return {
        "@context": "https://schema.org",
        "@type": "Article",
        "headline": title,
        "description": desc,
        "url": f"{DOMAIN}/{slug}",
        "author": {"@type": "Organization", "name": "Restoration Direct"},
        "publisher": {"@type": "Organization", "name": "Restoration Direct", "logo": {"@type": "ImageObject", "url": DOMAIN + "/images/logo.png"}},
        "isPartOf": {"@type": "WebSite", "name": "Restoration Direct", "url": DOMAIN + "/"},
    }


HEADER = """<a class="skip" href="#main">Skip to content</a>
<div class="topbar"><div class="wrap">
  <span>Claim intake <span class="dot">&bull;</span> <a href="tel:TBC"><span class="tbc">03 XXXX XXXX</span></a></span>
  <span>After hours <span class="dot">&bull;</span> <a href="tel:TBC"><span class="tbc">04XX XXX XXX</span></a></span>
</div></div>
<header class="masthead"><div class="wrap">
  <a class="brand" href="index.html"><b>Restoration&nbsp;Direct</b><small>Insurance textile &amp; contents restoration</small></a>
  <div class="mast-actions">
    <a class="btn btn--ghost" href="capability-statement.html">Capability statement</a>
    <a class="btn btn--primary" href="refer-a-claim.html">Refer a claim</a>
  </div>
</div></header>
<nav class="primary" id="nav" aria-label="Primary"><div class="wrap">
  <button class="navtoggle" type="button" aria-expanded="false" aria-controls="navlist">Menu</button>
  <ul id="navlist">
{items}
  </ul>
</div></nav>
"""

FOOTER = """<footer><div class="wrap">
  <div class="foot-grid">
    <div>
      <h4>Restoration Direct</h4>
      <p>Insurance restoration of textiles, soft furnishings and contents, operating from the Master Dry Cleaners commercial plant in Victoria.</p>
    </div>
    <div>
      <h4>What we restore</h4>
      <ul>
        <li><a href="fire-smoke-damage-restoration.html">Fire &amp; smoke damage</a></li>
        <li><a href="water-flood-damage-restoration.html">Water &amp; flood damage</a></li>
        <li><a href="contents-soft-furnishings-restoration.html">Contents &amp; soft furnishings</a></li>
        <li><a href="pack-out-inventory-storage.html">Pack-out, inventory &amp; storage</a></li>
        <li><a href="assessment-and-reporting.html">Assessment &amp; reporting</a></li>
      </ul>
    </div>
    <div>
      <h4>For claims professionals</h4>
      <ul>
        <li><a href="for-insurers-adjusters-builders.html">How to engage us</a></li>
        <li><a href="capability-and-capacity.html">Capability &amp; capacity</a></li>
        <li><a href="case-studies.html">Case studies</a></li>
        <li><a href="resources.html">Guides &amp; reference</a></li>
        <li><a href="capability-statement.html">Request capability statement</a></li>
      </ul>
    </div>
    <div>
      <h4>Contact</h4>
      <ul>
        <li>Claims: <a href="tel:TBC"><span class="tbc">03 XXXX XXXX</span></a></li>
        <li>After hours: <a href="tel:TBC"><span class="tbc">04XX XXX XXX</span></a></li>
        <li><a href="mailto:TBC"><span class="tbc">claims@domain.com.au</span></a></li>
        <li><a href="refer-a-claim.html">Refer a claim</a></li>
      </ul>
    </div>
  </div>
  <div class="legal">
    <span><span class="tbc">Registered entity name Pty Ltd</span> &nbsp;ABN <span class="tbc">00 000 000 000</span>, trading as Restoration Direct</span>
    <span><span class="tbc">Street address, Suburb VIC 0000</span></span>
    <span>&copy; {year} Restoration Direct. <a href="privacy.html">Privacy &amp; data handling</a></span>
  </div>
</div></footer>
"""

SCRIPT = """<script>
(function(){
  var n=document.getElementById('nav'),b=n&&n.querySelector('.navtoggle');
  if(b){b.addEventListener('click',function(){var o=n.classList.toggle('is-open');b.setAttribute('aria-expanded',o);});}
  document.addEventListener('click',function(e){
    var a=e.target&&e.target.closest?e.target.closest('a'):null;
    if(!a||typeof window.gtag!=='function')return;
    if(a.href.indexOf('tel:')===0)window.gtag('event','phone_tap');
    if(a.href.indexOf('mailto:')===0)window.gtag('event','email_click');
  });
})();
</script>
"""

FORM_SCRIPT = """<script src="form-handler.js" defer></script>
"""

SHELL = """<!DOCTYPE html>
<html lang="en-AU">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{description}">
<link rel="canonical" href="{domain}/{slug}">
{robots}<meta property="og:type" content="website">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{description}">
<meta property="og:url" content="{domain}/{slug}">
<meta property="og:site_name" content="Restoration Direct">
<meta property="og:locale" content="en_AU">
<link rel="icon" href="images/favicon.png">
<link rel="apple-touch-icon" href="images/apple-touch-icon.png">
<style>
{css}
</style>
{schema}<!-- GA4: paste the measurement ID from David's Google Analytics property below, then delete this comment.
<script async src="https://www.googletagmanager.com/gtag/js?id=G-XXXXXXXXXX"></script>
<script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments);}}gtag('js',new Date());gtag('config','G-XXXXXXXXXX');</script>
-->
</head>
<body>
{header}
<div class="docstrip"><div class="wrap">{doc}</div></div>
<main id="main">
{content}
</main>
{footer}
{script}</body>
</html>
"""


def build():
    OUT.mkdir(exist_ok=True)
    pages, placeholders = [], []
    for frag in sorted((SRC / "pages").glob("*.html")):
        raw = frag.read_text()
        m = re.match(r"<!--META\s*(\{.*?\})\s*META-->\s*", raw, re.S)
        meta = json.loads(m.group(1))
        content = raw[m.end():]
        slug = meta["slug"]

        items = []
        for href, label in NAV:
            cur = ' aria-current="page"' if href == meta.get("nav") else ""
            items.append(f'    <li><a href="{href}"{cur}>{label}</a></li>')
        header = HEADER.format(items="\n".join(items))

        blocks = []
        if meta.get("schema") == "home":
            blocks.append(LOCALBUSINESS)
        elif meta.get("schema") == "service":
            blocks.append(service_schema(meta["service_name"], meta["description"], slug))
        elif meta.get("schema") == "article":
            blocks.append(article_schema(meta["title"], meta["description"], slug))
        schema = "".join(
            '<script type="application/ld+json">\n' + json.dumps(b, indent=2) + "\n</script>\n" for b in blocks
        )

        doc = "".join(f"<span>{d}</span>" for d in meta.get("doc", []))
        script = SCRIPT + (FORM_SCRIPT if meta.get("form") else "")
        robots = '<meta name="robots" content="noindex, nofollow">\n' if meta.get("noindex") else ""

        canonical = "" if slug == "index.html" else slug
        page = SHELL.format(
            title=meta["title"], description=meta["description"], slug=canonical, domain=DOMAIN,
            css=CSS, schema=schema, header=header, doc=doc, content=content,
            footer=FOOTER.format(year=2026), script=script, robots=robots,
        )
        (OUT / slug).write_text(page)

        for _tag, hit in re.findall(r'<(\w+) class="tbc">(.*?)</\1>', raw, re.S):
            placeholders.append((slug, re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", hit))).strip()))
        if not meta.get("noindex"):
            pages.append((slug, meta.get("priority", "0.7")))

    urls = "\n".join(
        f"  <url>\n    <loc>{DOMAIN}/{'' if s == 'index.html' else s}</loc>\n    <priority>{p}</priority>\n  </url>"
        for s, p in pages
    )
    (OUT / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + urls + "\n</urlset>\n"
    )
    (OUT / "robots.txt").write_text(
        f"User-agent: *\nAllow: /\nDisallow: /thank-you-claim.html\nDisallow: /thank-you-capability-statement.html\n\nSitemap: {DOMAIN}/sitemap.xml\n"
    )
    (OUT / ".nojekyll").write_text("")

    lines = ["# Placeholders still on the site", "",
             "Every highlighted item below shows in amber on the page. Nothing goes live until this list is empty.", ""]
    cur = None
    for slug, text in placeholders:
        if slug != cur:
            lines.append(f"\n## {slug}\n")
            cur = slug
        lines.append(f"- {text}")
    lines += ["\n## Also set before launch\n",
              "- Domain in `_src/build.py` (DOMAIN) if it is not restorationdirect.com.au",
              "- NAP, geo coordinates, opening hours and LinkedIn URL in the homepage schema (`_src/build.py`)",
              "- GA4 measurement ID (commented block in the `<head>` of every page)",
              "- Form endpoint in `site/form-handler.js`",
              "- Capability statement PDF at `site/capability-statement.pdf`",
              "- Real photography in `site/images/`"]
    (ROOT / "PLACEHOLDERS.md").write_text("\n".join(lines) + "\n")
    print(f"Built {len(pages)} indexed pages, {len(placeholders)} placeholders flagged.")


if __name__ == "__main__":
    build()
