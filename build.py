#!/usr/bin/env python3
"""Builds the static preview of the new CFS Designs US website (GitHub Pages, preview.cfsdesignsus.com).
Run: python3 build.py  -> writes the HTML pages next to this file. Data: data/projects.json."""
import html, json, os, re, struct

ROOT = os.path.dirname(os.path.abspath(__file__))
# Go-live switch: set PREVIEW = False when the new site replaces www.cfsdesignsus.com (owner, Nov 14 2026: the footer
# then credits the developer). This one flag also drives the search engines: while it is True every page is
# "noindex, nofollow", robots.txt blocks everything and there is no sitemap.xml; when False the noindex tag goes away,
# robots.txt opens and sitemap.xml is written (see seo_files).
PREVIEW = True
SITE_URL = "https://preview.cfsdesignsus.com" if PREVIEW else "https://www.cfsdesignsus.com"
SITE_DESC = ("CFS Designs US fabricates and supplies rainscreen facades: shop drawings, engineering, fabrication, "
             "subframing, flashing and distribution from a 100,000 sq ft facility in Fredericksburg, Virginia.")
PAGES = []  # (path, in sitemap) of every page written, for sitemap.xml
FOOTER_NOTE = "Preview of the new website &middot; not public" if PREVIEW else "Developed by Sergio Bertholdi"
P = json.load(open(os.path.join(ROOT, "data/projects.json")))
E = html.escape
# Texts changed in CFS Core ("Website texts" screen): content/texts.json overrides the defaults in site_texts.py.
import site_texts
TEXT_OVERRIDES, TEXT_SKIPPED = site_texts.load_overrides(os.path.join(ROOT, "content/texts.json"))


def raw_text(key):
    """A website text as plain text: the text saved in CFS Core, or the default. Escape it before use (or use t)."""
    return TEXT_OVERRIDES.get(key, site_texts.DEFAULTS[key])


def t(key):
    """A website text, HTML-escaped: the text saved in CFS Core, or the default."""
    return E(raw_text(key))

SECTOR = {
    "wardman": "Residential", "225": "Residential", "pike": "Mixed use", "cultural": "Mixed use", "gmu": "Education",
    "south": "Public", "pickersgille": "Senior living", "some1515": "Residential", "255": "Mixed use",
    "toledo": "Residential", "subaru": "Commercial", "embrey": "Healthcare", "drc": "Public", "courtyard": "Hospitality",
    "7607": "Residential", "private": "Residential", "wmata": "Public", "choice": "Residential", "jhu": "Education",
    "lbh": "Healthcare", "accolade": "Residential", "tidewater": "Education", "oven": "Industrial", "fh": "Commercial",
    "gensler": "Commercial", "gsa": "Public", "weta": "Commercial", "20mass": "Residential", "dsu": "Education",
    "kisco": "Senior living", "inovawood": "Healthcare", "citi": "Commercial", "deloitte": "Education",
    "tcat": "Education", "abrc": "Commercial", "tldelockcondos": "Residential", "tidelockrental": "Mixed use",
    "edgewood": "Residential", "400-belgrade": "Residential", "7-eleven-pg-plaza": "Commercial",
    "1265-main-street": "Commercial", "1200-bladensburg": "Mixed use",
}
SECTORS = ["Residential", "Mixed use", "Commercial", "Education", "Healthcare", "Senior living", "Public", "Hospitality", "Industrial"]
FEATURED = ["tidelockrental", "7607", "pike", "deloitte", "edgewood", "gmu"]
for p in P:
    # Sector and CFS system come from CFS Core (content/projects.json via tools/import_content.py); SECTOR is the
    # original classification, used only when a project has none.
    p["sector"] = p.get("sector") or SECTOR.get(p["slug"], "")
    p["system"] = p.get("system") or ""
    p["state"] = p["loc"].split(",")[-1].strip()
BY = {p["slug"]: p for p in P}

NAV = [("services.html", "Services"), ("systems.html", "Systems"), ("materials.html", "Materials"), ("portfolio.html", "Portfolio"),
       ("tracking.html", "Tracking"), ("about.html", "About"), ("contact.html", "Contact")]


def full(f):
    """Large version used by the lightbox (falls back to the normal file)."""
    d, n = f.rsplit('/', 1)
    big = f'{d}/full/{n}'
    return big if os.path.exists(os.path.join(ROOT, big)) else f


_SIZES = {}


def img_size(f):
    """(width, height) of a JPEG or PNG in the repository, read from the file header (no extra library)."""
    if f not in _SIZES:
        size = None
        try:
            with open(os.path.join(ROOT, f), "rb") as fh:
                head = fh.read(26)
                if head[:8] == b"\x89PNG\r\n\x1a\n":
                    size = struct.unpack(">II", head[16:24])
                elif head[:2] == b"\xff\xd8":
                    fh.seek(2)
                    while True:
                        b = fh.read(1)
                        while b and b != b"\xff":
                            b = fh.read(1)
                        while b == b"\xff":
                            b = fh.read(1)
                        if not b:
                            break
                        m = b[0]
                        if m in (0xD8, 0x01) or 0xD0 <= m <= 0xD7:
                            continue
                        n = struct.unpack(">H", fh.read(2))[0]
                        if 0xC0 <= m <= 0xCF and m not in (0xC4, 0xC8, 0xCC):
                            h, w = struct.unpack(">HH", fh.read(5)[1:5])
                            size = (w, h)
                            break
                        fh.seek(n - 2, 1)
        except (OSError, struct.error):
            size = None
        _SIZES[f] = size
    return _SIZES[f]


def wh(f):
    """width/height attributes, so the page does not jump while the photo loads."""
    size = img_size(f)
    return f' width="{size[0]}" height="{size[1]}"' if size else ""


def short(text, n=155):
    """A description that fits a search result, cut at a word."""
    text = " ".join(text.split())
    if len(text) <= n:
        return text
    return text[:n].rsplit(" ", 1)[0].rstrip(",;:") + "..."


def page(path, title, body, desc="", active="", image="img/site/hero.jpg", index=True):
    depth = path.count("/")
    r = "../" * depth
    desc = desc or SITE_DESC
    url = SITE_URL + "/" + ("" if path == "index.html" else path)
    PAGES.append((path, index))
    robots = '<meta name="robots" content="noindex, nofollow">' if PREVIEW or not index else f'<link rel="canonical" href="{url}">'
    logo = f'<img src="{r}img/site/logo-light.png" alt="CFS Designs US"{wh("img/site/logo-light.png")}>'
    nav = "".join(f'<li><a href="{r}{h}"{" class=on" if h == active else ""}>{t}</a></li>' for h, t in NAV)
    return f"""<!doctype html>
<html lang="en"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
{robots}
<title>{E(title)}</title>
<meta name="description" content="{E(desc)}">
<meta property="og:type" content="website"><meta property="og:site_name" content="CFS Designs US">
<meta property="og:title" content="{E(title)}">
<meta property="og:description" content="{E(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE_URL}/{image}">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="{r}img/site/favicon.png">
<script>document.documentElement.className += " js";</script>
<link rel="stylesheet" href="{r}css/site.css">
</head><body>
<a class="skip" href="#main">Skip to content</a>
<nav class="top" aria-label="Main"><div class="wrap">
  <a href="{r}index.html">{logo}</a>
  <ul>{nav}</ul>
  <div class="right"><a class="icn" href="tel:+15404248623" aria-label="Call us: (540) 424-8623" title="Call (540) 424-8623"><svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M6.6 10.8a15.1 15.1 0 0 0 6.6 6.6l2.2-2.2c.3-.3.7-.4 1-.2 1.1.4 2.3.6 3.6.6.6 0 1 .4 1 1V20c0 .6-.4 1-1 1A17 17 0 0 1 3 4c0-.6.4-1 1-1h3.5c.6 0 1 .4 1 1 0 1.3.2 2.5.6 3.6.1.3 0 .7-.2 1z"/></svg></a><a class="icn" href="mailto:info@cfsdesignsus.com" aria-label="Email us: info@cfsdesignsus.com" title="info@cfsdesignsus.com"><svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M4 4h16c1.1 0 2 .9 2 2v12c0 1.1-.9 2-2 2H4a2 2 0 0 1-2-2V6c0-1.1.9-2 2-2zm8 7 8-5H4zm0 2L4 8v10h16V8z"/></svg></a><a class="track" href="{r}tracking.html"><b></b>Track a delivery</a><a class="btn btn-blue" href="{r}contact.html">Request a quote</a>
  <button class="burger" type="button" aria-label="Menu" aria-expanded="false" aria-controls="mnav"><i></i><i></i></button></div>
</div></nav>
<div class="mnav" id="mnav" role="navigation" aria-label="Menu"><ul>{nav}</ul><a class="btn btn-blue" href="{r}contact.html">Request a quote</a></div>
<main id="main">
{body}
</main>
<footer><div class="wrap">
  <div><a href="{r}index.html" aria-label="CFS Designs US home">{logo}</a><p>{t('footer.main.tagline')}<br>5109 Commonwealth Dr<br>Fredericksburg, VA 22407</p><div class="members"><span>Member of</span><a class="mlogo" href="https://rainscreenassociation.org/" target="_blank" rel="noopener"><img src="{r}img/site/raina.png" alt="RAINA, Rainscreen Association in North America"{wh("img/site/raina.png")}></a><a class="mlogo" href="https://www.metalconstruction.org/" target="_blank" rel="noopener"><img src="{r}img/site/mca.png" alt="MCA, Metal Construction Association"{wh("img/site/mca.png")}></a></div><a class="social" href="https://www.linkedin.com/company/33312311/" target="_blank" rel="noopener" aria-label="CFS Designs US on LinkedIn"><svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true"><path fill="currentColor" d="M20.45 20.45h-3.56v-5.57c0-1.33-.02-3.04-1.85-3.04-1.85 0-2.14 1.45-2.14 2.94v5.67H9.35V9h3.41v1.56h.05c.48-.9 1.64-1.85 3.37-1.85 3.6 0 4.27 2.37 4.27 5.46v6.28zM5.34 7.43a2.06 2.06 0 1 1 0-4.13 2.06 2.06 0 0 1 0 4.13zM7.12 20.45H3.56V9h3.56v11.45zM22.22 0H1.77C.79 0 0 .77 0 1.73v20.54C0 23.23.79 24 1.77 24h20.45c.98 0 1.78-.77 1.78-1.73V1.73C24 .77 23.2 0 22.22 0z"/></svg>LinkedIn</a></div>
  <div><h6>Services</h6><ul><li><a href="{r}services.html#drawings">Shop Drawings</a></li><li><a href="{r}services.html#engineering">Engineering &amp; Design</a></li><li><a href="{r}services.html#fabrication">Fabrication</a></li><li><a href="{r}services.html#subconstruction">Subconstruction</a></li><li><a href="{r}services.html#bending">Flashing &amp; Bending</a></li><li><a href="{r}services.html#distribution">Distribution</a></li></ul></div>
  <div><h6>Company</h6><ul><li><a href="{r}about.html">About us</a></li><li><a href="{r}portfolio.html">Portfolio</a></li><li><a href="{r}materials.html">Materials</a></li><li><a href="{r}systems.html">CFS Systems</a></li><li><a href="{r}careers.html">Careers</a></li><li><a href="{r}downloads/CFS-Designs-US-Brochure.pdf" download>Brochure (PDF)</a></li></ul></div>
  <div><h6>Contact</h6><ul><li><a href="tel:+15404248623">(540) 424-8623</a></li><li><a href="mailto:info@cfsdesignsus.com">info@cfsdesignsus.com</a></li><li>Mon&ndash;Fri 7:00 am&ndash;3:30 pm</li><li><a href="{r}tracking.html">Track a delivery</a></li></ul></div>
</div>
<div class="wrap legal"><span>&copy; 2026 CFS Designs US</span><span class="prev">{FOOTER_NOTE}</span></div>
</footer>
<script src="{r}js/site.js"></script>
</body></html>"""


def write(path, content):
    full = os.path.join(ROOT, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w", encoding="utf-8") as f:
        f.write(content)


def pcard(p, r="", big=False):
    return (f'<a class="proj{" big" if big else ""}" href="{r}projects/{p["slug"]}.html" data-sector="{E(p["sector"])}" data-state="{E(p["state"])}" data-q="{E((p["name"] + " " + p["loc"] + " " + p["desc"]).lower())}">'
            f'<img class="ph" loading="lazy" decoding="async" src="{r}img/thumbs/{p["slug"]}.jpg" alt=""{wh("img/thumbs/" + p["slug"] + ".jpg")}>'
            + (f'<span class="tag">{E(p["sector"])}</span>' if p["sector"] else '') + f'<div class="cap"><b>{E(p["name"])}</b><span>{E(p["loc"])}</span></div></a>')


SERVICES = [  # key, image (the title and text are in site_texts.py: services.list.<key>_title / <key>_text)
    ("drawings", "img/site/drawings.jpg"),
    ("engineering", "img/projects/7607/00.jpg"),
    ("fabrication", "img/projects/deloitte/00.jpg"),
    ("subconstruction", "img/projects/1265-main-street/00.jpg"),
    ("bending", "img/site/factory.jpg"),
    ("distribution", "img/site/trucks.jpg"),
]
SERVICES = [(k, raw_text(f"services.list.{k}_title"), img, raw_text(f"services.list.{k}_text")) for k, img in SERVICES]
BRANDS = ["Alucobond", "Alpolic", "Reynobond", "Alfrex", "Equitone", "Nichiha", "Fundermax", "Rockany", "ATAS", "Englert", "Imetco", "Majestic Steel", "SAF", "SFS"]


PATHS = [
    (t('home.paths.p1_for'), t('home.paths.p1_title'), [("CFS rainscreen systems", "systems.html"), ("Testing reports", "materials.html#reports"), ("Sustainability", "materials.html#sustainability"), ("Request samples", "materials.html#samples")]),
    (t('home.paths.p2_for'), t('home.paths.p2_title'), [("Request a quote", "contact.html"), ("Projects we have built", "portfolio.html"), ("Live delivery tracking", "tracking.html"), ("Questions and answers", "contact.html#faq")]),
    (t('home.paths.p3_for'), t('home.paths.p3_title'), [("Shop drawings for your crew", "services.html#drawings"), ("Track your pallets", "tracking.html"), ("Flashing &amp; bending", "services.html#bending"), ("Technical support from our team", "contact.html")],
     t('home.paths.p3_note')),
]


def paths_block():
    cols = "".join(f'<div class="path rv"><div class="eyebrow">{a}</div><h3>{b}</h3><ul>' + "".join(f'<li><a href="{h}">{t} <span>&rarr;</span></a></li>' for t, h in links) + '</ul>'
                   + (f'<p class="pnote">{rest[0]}</p>' if rest else '') + '</div>'
                   for a, b, links, *rest in PATHS)
    return f'<section class="paths-s"><div class="wrap"><h2 class="rv" style="font-size:40px">{t("home.paths.heading")}</h2><div class="paths">{cols}</div></div></section>'


def home():
    r = ""
    feat = "".join(pcard(BY[s], r, i == 0) for i, s in enumerate(FEATURED[:5]))
    steps = "\n    ".join(f'<div class="fstep rv"><div class="n">0{i}</div><h4>{t(f"home.how.s{i}_title")}</h4><p>{t(f"home.how.s{i}_text")}</p></div>' for i in range(1, 6))
    cards = "".join(f'<a class="card" href="services.html#{k}"><div class="vis" style="background-image:url({img})"></div><div class="body"><span class="num">0{i+1}</span><h3>{E(t)}</h3><p>{E(d.split(". ")[0].rstrip("."))}.</p></div></a>'
                    for i, (k, t, img, d) in enumerate(SERVICES))
    body = f"""
<header class="hero">
  <div class="heroimg" aria-hidden="true"></div>
  <div class="wrap">
    <span class="dash"><i></i><i></i><i></i></span>
    <h1>{t('home.hero.title')} <em>{t('home.hero.title_blue')}</em></h1>
    <p class="lead">{t('home.hero.lead')}</p>
    <div class="ctas"><a class="btn btn-blue" href="contact.html">Request a quote &rarr;</a><a class="btn btn-ghost" href="portfolio.html">See our projects</a></div>
  </div>
  <a class="live" href="tracking.html">
    <div class="row"><span>Live delivery</span><span class="pill">ON THE WAY</span></div>
    <h4>Pallet #12 &middot; Example project</h4>
    <div class="steps"><span class="on"></span><span class="on"></span><span class="on"></span><span></span></div>
    <div class="lbls"><span>Cut</span><span>Palletized</span><span>Loaded</span><span>Delivered</span></div>
  </a>
</header>
<div class="stats"><div class="wrap">
  <div class="stat"><b data-count="2017">2017</b><span>Building facades since</span></div>
  <div class="stat"><b data-count="100000" data-fmt="1">100,000</b><span>sq ft factory and warehouse</span></div>
  <div class="stat"><b data-count="100" data-suffix="+">100+</b><span>years of combined expertise</span></div>
  <div class="stat"><b data-count="{len(P)}" data-suffix="">{len(P)}</b><span>featured projects, {len(set(p["state"] for p in P))} states</span></div>
</div></div>
{paths_block()}
<section><div class="wrap">
  <div class="eyebrow rv">One-stop shop</div>
  <h2 class="rv">{t('home.services.heading')}</h2>
  <p class="sub rv">{t('home.services.sub')}</p>
  <div class="cards six">{cards}</div>
  <div class="brands"><span class="lbl">Materials from market leaders</span><div class="marquee"><div class="mtrack">{''.join(f'<span>{b}</span>' for b in BRANDS * 2)}</div></div></div>
</div></section>
<section class="process"><div class="wrap">
  <div class="eyebrow rv">How we work</div>
  <h2 class="rv">{t('home.how.heading')}</h2>
  <p class="sub rv">{t('home.how.sub')}</p>
  <div class="flow">
    {steps}
  </div>
</div></section>
{tracker_block(r)}
<section><div class="wrap">
  <div class="eyebrow rv">Portfolio</div>
  <h2 class="rv">{t('home.portfolio.heading')}</h2>
  <div class="pgrid">{feat}</div>
  <div style="margin-top:34px"><a class="btn btn-ghost" href="portfolio.html">See all {len(P)} projects &rarr;</a></div>
</div></section>
{factory_block(r)}
{cta_block(r)}"""
    write("index.html", page("index.html", "CFS Designs US | Rainscreen facades, from drawing to delivery", body, desc=SITE_DESC))


def tracker_block(r):
    return f"""<section class="tracker"><div class="wrap tgrid">
  <div>
    <div class="eyebrow rv">Only at CFS</div>
    <h2 class="rv">{t('home.tracker.heading')}</h2>
    <p class="sub rv">{t('home.tracker.sub')}</p>
    <div class="feat">
      <div><i>1</i>{t('home.tracker.f1')}</div>
      <div><i>2</i>{t('home.tracker.f2')}</div>
      <div><i>3</i>{t('home.tracker.f3')}</div>
      <div><i>4</i>{t('home.tracker.f4')}</div>
    </div>
    <div style="margin-top:34px"><a class="btn btn-blue" href="{r}tracking.html">Try the demo &rarr;</a></div>
  </div>
  {phone_mock(r)}
</div></section>"""


def phone_mock(r):
    return f"""<div class="phone rv">
    <div class="top"><img src="{r}img/site/logo-light.png" alt=""{wh("img/site/logo-light.png")}><span class="pill">LIVE</span></div>
    <h5>Example Project</h5>
    <div class="muted">Job DEMO-2026 &middot; 14 pallets &middot; 9 delivered</div>
    <div class="pal">
      <div class="h"><span>Pallet #12 &middot; East elevation</span><span style="color:var(--blue2)">On the way</span></div>
      <div class="timeline">
        <div class="ok"><b></b>Cut and checked<small>Mon 8:12</small></div>
        <div class="ok"><b></b>Palletized, 38 panels<small>Tue 14:40</small></div>
        <div class="ok"><b></b>Loaded, driver signed<small>Wed 6:55</small></div>
        <div><b></b>Delivered<small>Today, est. 11:00</small></div>
      </div>
      <div class="photos"><span style="background-image:url({r}img/projects/edgewood/02.jpg)"></span><span style="background-image:url({r}img/site/factory.jpg)"></span><span style="background-image:url({r}img/site/trucks.jpg)"></span></div>
    </div>
  </div>"""


def bg_video(r):
    """Muted background loop. Only the poster is in the page: js/site.js loads the film on screens of 700 px or
    wider, unless the visitor asked to save data or to reduce motion (phones keep the photo)."""
    return (f'<video class="bgv" muted loop playsinline preload="none" aria-hidden="true" tabindex="-1" '
            f'poster="{r}video/drone-poster.jpg" data-src="{r}video/drone-loop.mp4"></video>')


def factory_block(r):
    return f"""<section class="factory" style="padding-top:0"><div class="wrap">
  <div class="fbox vid">
    {bg_video(r)}
    <div style="position:relative;z-index:2;max-width:540px">
      <div class="eyebrow">Our facility</div>
      <h2>{t('home.factory.heading')}</h2>
      <p class="sub">{t('home.factory.sub')}</p>
      <div style="margin-top:30px;display:flex;gap:12px;flex-wrap:wrap"><button class="btn btn-blue" type="button" onclick="openFilm()">&#9654;&nbsp; Watch the aerial film</button><a class="btn btn-ghost" href="{r}about.html">Our story</a><a class="btn btn-ghost" href="{r}downloads/CFS-Designs-US-Brochure.pdf" download>Brochure (PDF)</a></div>
    </div>
  </div>
</div></section>
<div class="film" onclick="closeFilm(event)"><button class="lbx" aria-label="Close">&times;</button><video controls playsinline preload="none" poster="{r}video/drone-poster.jpg"><source src="{r}video/cfs-facility.mp4" type="video/mp4"></video></div>"""


def cta_block(r):
    return f"""<section class="cta"><div class="wrap"><div class="ctabox">
  <div>
    <h2>{t('home.cta.heading')}</h2>
    <p>{t('home.cta.text')}</p>
  </div>
  {quote_form()}
</div></div></section>"""


def quote_form():
    return """<form class="form" onsubmit="return demoSubmit(this)">
    <label class="fl"><span>Name and company</span><input class="f" name="name" autocomplete="name" required></label>
    <label class="fl"><span>Email</span><input class="f" type="email" name="email" autocomplete="email" required></label>
    <label class="fl"><span>Phone <small>(optional)</small></span><input class="f" type="tel" name="phone" autocomplete="tel"></label>
    <label class="fl"><span>Project and city <small>(optional)</small></span><input class="f" name="project"></label>
    <label class="drop"><input class="vh" type="file" name="files" multiple accept=".pdf,.dwg,.dxf,.xls,.xlsx,.csv,image/*"><span>Drop drawings here or tap to choose<br>PDF, DWG, Excel</span></label>
    <button class="btn" type="submit">Request a quote &rarr;</button>
    <p class="demo-note" hidden>Preview only: nothing was sent. On the live site this request reaches our team and CFS Jobs.</p>
  </form>"""


CITY = {  # approximate city centres (lat, lon) for the project map
    "Washington, DC": (38.907, -77.037), "Alexandria, VA": (38.805, -77.047), "Arlington, VA": (38.880, -77.107),
    "Hyattsville, MD": (38.956, -76.946), "Bethesda, MD": (38.985, -77.095), "Rockville, MD": (39.084, -77.153),
    "Lorton, VA": (38.704, -77.228), "Towson, MD": (39.402, -76.602), "West Falls Church, VA": (38.890, -77.188),
    "Manassas, VA": (38.751, -77.475), "Stafford, VA": (38.422, -77.408), "Martinsburg, WV": (39.456, -77.964),
    "Chantilly, VA": (38.894, -77.431), "Great Falls, VA": (39.000, -77.288), "Newport News, VA": (37.087, -76.473),
    "Randallstown, MD": (39.367, -76.795), "Virginia Beach, VA": (36.853, -75.978), "Trenton, GA": (34.872, -85.509),
    "Baltimore, MD": (39.290, -76.612), "Dover, DE": (39.158, -75.524), "Gaithersburg, MD": (39.143, -77.202),
    "Woodbridge, VA": (38.658, -77.250), "Westlake, TX": (32.991, -97.195), "Soddy Daisy, TN": (35.236, -85.191),
    "Oklahoma City, OK": (35.468, -97.516), "West Roxbury, MA": (42.279, -71.149), "Waltham, MA": (42.376, -71.236),
}
_HAND_CITIES = set(CITY)
_CITIES_FILE = os.path.join(ROOT, "data/cities.json")  # filled by tools/import_content.py for new cities
if os.path.exists(_CITIES_FILE):
    for _k, _v in json.load(open(_CITIES_FILE)).items():
        if not _k.startswith("zip:"):
            CITY.setdefault(_k, tuple(_v))
HQ = (38.303, -77.461)  # Fredericksburg, VA


def albers(lat, lon):
    """d3.geoAlbersUsa (lower 48), matching us-atlas states-albers-10m.json."""
    import math
    r = math.radians
    p0, p1 = r(29.5), r(45.5)
    n = (math.sin(p0) + math.sin(p1)) / 2
    c = math.cos(p0) ** 2 + 2 * n * math.sin(p0)
    r0 = math.sqrt(c) / n
    def raw(la, ph):
        rr = math.sqrt(c - 2 * n * math.sin(ph)) / n
        return rr * math.sin(la * n), r0 - rr * math.cos(la * n)
    x, y = raw(r(lon + 96), r(lat))
    xc, yc = raw(r(-0.6), r(38.7))
    return 487.5 + 1300 * (x - xc), 305 - 1300 * (y - yc)


def us_paths():
    t = json.load(open(os.path.join(ROOT, "data/us-states-albers.json")))
    (sx, sy), (tx, ty) = t["transform"]["scale"], t["transform"]["translate"]
    arcs = []
    for a in t["arcs"]:
        x = y = 0; pts = []
        for dx, dy in a:
            x += dx; y += dy; pts.append((x * sx + tx, y * sy + ty))
        arcs.append(pts)
    def ring(idx):
        pts = []
        for i in idx:
            seg = arcs[i] if i >= 0 else arcs[~i][::-1]
            pts += seg if not pts else seg[1:]
        return "M" + "L".join(f"{x:.1f},{y:.1f}" for x, y in pts) + "Z"
    states = {p["state"] for p in P} | {j["loc"].split(", ")[-1] for j in JOBS}
    out = []
    for g in t["objects"]["states"]["geometries"]:
        polys = g["arcs"] if g["type"] == "MultiPolygon" else [g["arcs"]]
        d = "".join(ring(rg) for poly in polys for rg in poly)
        ab = STATE_ABBR.get(g["properties"]["name"], "")
        out.append(f'<path d="{d}" class="{"on" if ab in states else ""}"><title>{E(g["properties"]["name"])}</title></path>')
    return "".join(out)


STATE_ABBR = {n: c for c, n in [
    ("AL", "Alabama"), ("AK", "Alaska"), ("AZ", "Arizona"), ("AR", "Arkansas"), ("CA", "California"), ("CO", "Colorado"),
    ("CT", "Connecticut"), ("DE", "Delaware"), ("DC", "District of Columbia"), ("FL", "Florida"), ("GA", "Georgia"),
    ("HI", "Hawaii"), ("ID", "Idaho"), ("IL", "Illinois"), ("IN", "Indiana"), ("IA", "Iowa"), ("KS", "Kansas"),
    ("KY", "Kentucky"), ("LA", "Louisiana"), ("ME", "Maine"), ("MD", "Maryland"), ("MA", "Massachusetts"),
    ("MI", "Michigan"), ("MN", "Minnesota"), ("MS", "Mississippi"), ("MO", "Missouri"), ("MT", "Montana"),
    ("NE", "Nebraska"), ("NV", "Nevada"), ("NH", "New Hampshire"), ("NJ", "New Jersey"), ("NM", "New Mexico"),
    ("NY", "New York"), ("NC", "North Carolina"), ("ND", "North Dakota"), ("OH", "Ohio"), ("OK", "Oklahoma"),
    ("OR", "Oregon"), ("PA", "Pennsylvania"), ("RI", "Rhode Island"), ("SC", "South Carolina"), ("SD", "South Dakota"),
    ("TN", "Tennessee"), ("TX", "Texas"), ("UT", "Utah"), ("VT", "Vermont"), ("VA", "Virginia"), ("WA", "Washington"),
    ("WV", "West Virginia"), ("WI", "Wisconsin"), ("WY", "Wyoming")]}

# Jobs map (owner 174-177): places made by tools/jobs_map.py from what the database sends (city, state, ZIP; the
# name only when the GitHub variable SHOW_JOB_NAMES is true; Mark, Nov 14: no Job names for now).
def jobs_map():
    f = os.path.join(ROOT, "data/jobs-map.json")
    return [{"loc": j["loc"], "zip": j.get("zip"), "name": j.get("name")}
            for j in (json.load(open(f, encoding="utf-8")) if os.path.exists(f) else []) if j.get("loc")]


JOBS = jobs_map()
# Job cities are placed by ZIP code when known (city names repeat across a state); hand-placed cities stay as they are.
_ZIPS = json.load(open(_CITIES_FILE)) if os.path.exists(_CITIES_FILE) else {}
for _j in JOBS:
    if _j["loc"] not in _HAND_CITIES and _j["zip"] and f'zip:{_j["zip"]}' in _ZIPS:
        CITY[_j["loc"]] = tuple(_ZIPS[f'zip:{_j["zip"]}'])



def map_block():
    from collections import defaultdict
    by = defaultdict(lambda: {"jobs": [], "projects": []})
    for p in P:
        by[p["loc"]]["projects"].append({"name": p["name"], "slug": p["slug"]})
    for j in JOBS:  # already grouped and matched with the portfolio by tools/jobs_map.py
        by[j["loc"]]["jobs"].append(j["name"])  # None when names are hidden
    count = lambda v: len(v["jobs"]) + len(v["projects"])
    total = sum(count(v) for v in by.values())
    states = {loc.split(", ")[-1] for loc in by}
    paths = us_paths()
    def dots(scale, labels, fs=1):
        out = []
        for loc, v in sorted(by.items(), key=lambda kv: -count(kv[1])):
            if loc not in CITY:
                continue  # no coordinates yet: listed in the data, just not on the map
            n = count(v)
            x, y = albers(*CITY[loc])
            rad = (1.6 + 0.85 * n ** .5) * scale
            cls = "dot ph" if v["projects"] else "dot"
            out.append(f'<g class="{cls}" data-loc="{E(loc)}" tabindex="0" role="button" aria-label="{E(loc)}: {n} project(s)"><circle cx="{x:.1f}" cy="{y:.1f}" r="{rad:.2f}"/><title>{E(loc)}: {n} project{"s" if n > 1 else ""}</title></g>')
            if labels and n >= 4:
                out.append(f'<text x="{x + rad + 1.2 * scale:.1f}" y="{y + 1.2 * scale:.1f}" style="font-size:{fs:.2f}px">{E(loc.split(",")[0])} &middot; {n}</text>')
        hx, hy = albers(*HQ)
        out.append(f'<g class="hq"><rect x="{hx - 2.2 * scale:.1f}" y="{hy - 2.2 * scale:.1f}" width="{4.4 * scale:.1f}" height="{4.4 * scale:.1f}" transform="rotate(45 {hx:.1f} {hy:.1f})"/><title>CFS Designs US factory, Fredericksburg, VA</title></g>')
        if labels:
            out.append(f'<text class="hqt" x="{hx + 4 * scale:.1f}" y="{hy + 1.3 * scale:.1f}" style="font-size:{fs:.2f}px">CFS factory, Fredericksburg</text>')
        return "".join(out)
    # zoom window on the Washington, DC region
    x0, y0 = albers(39.62, -77.85); x1, y1 = albers(38.0, -76.35)
    zx, zy, zw, zh = x0, y0, x1 - x0, y1 - y0
    k = zw / 975
    data = json.dumps({loc: v for loc, v in by.items()}, ensure_ascii=False).replace("</", "<\\/")
    return f"""<section class="mapsec"><div class="wrap">
  <div class="eyebrow">Where we have built</div>
  <h2 style="font-size:40px">{total} projects in {len(states)} states.</h2>
  <p class="sub">{t('portfolio.map.sub')}</p>
  <div class="maps">
    <figure class="map"><svg viewBox="0 0 975 610" role="img" aria-label="Map of CFS projects in the United States"><g class="st">{paths}</g><rect class="zoombox" x="{zx:.1f}" y="{zy:.1f}" width="{zw:.1f}" height="{zh:.1f}"/>{dots(1, False)}</svg><figcaption>United States</figcaption></figure>
    <figure class="map"><svg viewBox="{zx:.1f} {zy:.1f} {zw:.1f} {zh:.1f}" role="img" aria-label="Map of CFS projects around Washington, DC"><g class="st" style="stroke-width:{.5 * k * 4:.2f}">{paths}</g>{dots(k * 2.6, True, k * 15)}</svg><figcaption>Washington, DC region</figcaption></figure>
  </div>
  <div class="mapinfo" id="mapinfo" hidden aria-live="polite"></div>
  <script type="application/json" id="mapdata">{data}</script>
</div></section>"""


def portfolio():
    r = ""
    chips = '<button type="button" class="chip on" data-f="" aria-pressed="true">All</button>' + "".join(
        f'<button type="button" class="chip" data-f="{s}" aria-pressed="false">{s} <small>{sum(1 for p in P if p["sector"] == s)}</small></button>' for s in SECTORS)
    grid = "".join(pcard(p, r) for p in P)
    body = f"""
<header class="phead" style="background-image:url(img/projects/edgewood/00.jpg)"><div class="wrap">
  <div class="eyebrow">Portfolio</div>
  <h1>{len(P)} buildings. One standard.</h1>
  <p class="lead">{t('portfolio.top.lead')}</p>
</div></header>
{map_block()}
<section style="padding-top:60px" id="all"><div class="wrap">
  <div class="ptools"><div class="filters" role="group" aria-label="Filter projects by sector">{chips}</div><input class="search" type="search" aria-label="Search projects by name or city" placeholder="Search a project or city" autocomplete="off"></div>
  <p class="count" aria-live="polite"><b id="cnt">{len(P)}</b> projects</p>
  <p class="noresult" id="none" hidden>No project matches this search. <button type="button" class="linkbtn" id="showall">Show all</button></p>
  <div class="pall">{grid}</div>
</div></section>
{cta_block(r)}"""
    write("portfolio.html", page("portfolio.html", "Portfolio | CFS Designs US", body, active="portfolio.html", image="img/projects/edgewood/00.jpg",
                                 desc=f"{len(P)} rainscreen facade projects by CFS Designs US, with photos and a project map: residential, commercial, education, healthcare and public buildings."))


def project(i, p):
    r = "../"
    prev, nxt = P[i - 1], P[(i + 1) % len(P)]
    gallery = "".join(f'<a class="g" href="{r}{full(f)}" data-i="{k}"><img loading="lazy" decoding="async" src="{r}{f}" alt="{E(p["name"])}, photo {k+1}"{wh(f)}></a>' for k, f in enumerate(p["files"]))
    more = [q for q in P if p["sector"] and q["sector"] == p["sector"] and q["slug"] != p["slug"]][:3]
    body = f"""
<header class="phead tall" style="background-image:url({r}{p['files'][0]})"><div class="wrap">
  <a class="back" href="{r}portfolio.html">&larr; All projects</a>
  <div class="eyebrow">{E(p['sector'] or 'Project')}</div>
  <h1>{E(p['name'])}</h1>
  <p class="lead">{E(p['loc'])}</p>
</div></header>
<section style="padding-top:70px"><div class="wrap pdetail">
  <div><p class="story">{E(p['desc'])}</p>
    <div class="facts"><div><small>Location</small><b>{E(p['loc'])}</b></div>{f"<div><small>Sector</small><b>{E(p['sector'])}</b></div>" if p['sector'] else ''}{f"<div><small>System</small><b>{E(p['system'])}</b></div>" if p['system'] else ''}<div><small>Photos</small><b>{len(p['files'])}</b></div></div>
    <a class="btn btn-blue" href="{r}contact.html" style="margin-top:30px">Start a project like this &rarr;</a>
  </div>
  <div class="gallery">{gallery}</div>
</div></section>
<section style="padding-top:0"><div class="wrap">
  <div class="pn"><a href="{r}projects/{prev['slug']}.html"><small>&larr; Previous</small><b>{E(prev['name'])}</b></a><a href="{r}projects/{nxt['slug']}.html" style="text-align:right"><small>Next &rarr;</small><b>{E(nxt['name'])}</b></a></div>
  {'<h3 class="more">More ' + E(p['sector'].lower()) + ' projects</h3><div class="pall three">' + ''.join(pcard(q, r) for q in more) + '</div>' if more else ''}
</div></section>
<div class="lb" onclick="lbClose(event)"><button class="lbx" aria-label="Close">&times;</button><button class="lbp" aria-label="Previous">&lsaquo;</button><img alt=""><button class="lbn" aria-label="Next">&rsaquo;</button><span class="lbc"></span></div>"""
    write(f"projects/{p['slug']}.html", page(f"projects/{p['slug']}.html", f"{p['name']} | CFS Designs US", body, active="portfolio.html", image=p["files"][0],
                                               desc=short(p["desc"]) or f"{p['name']}, {p['loc']}: a facade project by CFS Designs US."))


def services():
    r = ""
    blocks = "".join(f"""<div class="svc" id="{k}"><div class="svcimg" style="background-image:url({img})"></div><div class="svctxt"><span class="num">0{i+1}</span><h2>{E(t)}</h2><p class="sub">{E(d)}</p></div></div>"""
                     for i, (k, t, img, d) in enumerate(SERVICES))
    body = f"""
<header class="phead" style="background-image:url(img/site/factory.jpg)"><div class="wrap">
  <div class="eyebrow">Services</div><h1>{t('services.top.title')}</h1>
  <p class="lead">{t('services.top.lead')}</p>
</div></header>
<section><div class="wrap svcs">{blocks}</div></section>
{cta_block(r)}"""
    write("services.html", page("services.html", "Services | CFS Designs US", body, active="services.html", image="img/site/factory.jpg",
                                desc="Shop drawings, engineering and design assistance, fabrication, rainscreen subconstruction, flashing and bending, and distribution: one partner for the whole rainscreen."))


def materials():
    r = ""
    cats = [(t("materials.cards.acm_title"), t("materials.cards.acm_text"), "img/projects/wardman/00.jpg"),
            (t("materials.cards.fc_title"), t("materials.cards.fc_text"), "img/projects/225/00.jpg"),
            (t("materials.cards.hpl_title"), t("materials.cards.hpl_text"), "img/projects/gensler/00.jpg"),
            (t("materials.cards.metal_title"), t("materials.cards.metal_text"), "img/site/factory.jpg")]
    c = "".join(f'<div class="card"><div class="vis" style="background-image:url({img})"></div><div class="body"><h3>{a}</h3><p>{b}</p></div></div>' for a, b, img in cats)
    reports = [("CFS 3000", "ACM Wet Joint"), ("CFS 4000", "ACM Dry Joint"), ("CFS 5000", "Fiber Cement Concealed Fastener"), ("CFS 6000", "Fiber Cement Face Fastener")]
    rp = "".join(f'<div class="rep"><b>{a}</b><span>{b} Testing Report</span><a class="btn btn-ghost" href="contact.html">Request PDF</a></div>' for a, b in reports)
    body = f"""
<header class="phead" style="background-image:url(img/projects/wmata/00.jpg)"><div class="wrap">
  <div class="eyebrow">Materials</div><h1>{t('materials.top.title')}</h1>
  <p class="lead">{t('materials.top.lead')}</p>
</div></header>
<section><div class="wrap">
  <div class="cards four">{c}</div>
  <div class="brands" style="margin-top:80px"><span class="lbl">Brands we carry</span><div class="marquee"><div class="mtrack">{''.join(f'<span>{b}</span>' for b in BRANDS * 2)}</div></div></div>
</div></section>
<section class="process" id="reports"><div class="wrap">
  <div class="eyebrow">Tested systems</div><h2>{t('materials.reports.heading')}</h2>
  <p class="sub">{t('materials.reports.sub')}</p>
  <div class="reps">{rp}</div>
</div></section>
<section id="sustainability"><div class="wrap">
  <div class="eyebrow">Sustainability</div><h2>{t('materials.sus.heading')}</h2>
  <p class="sub">{t('materials.sus.sub')}</p>
  <div class="sus">
    <div class="path"><h3>{t('materials.sus.c1_title')}</h3><p>{t('materials.sus.c1_text')}</p></div>
    <div class="path"><h3>{t('materials.sus.c2_title')}</h3><p>{t('materials.sus.c2_text')}</p></div>
    <div class="path"><h3>{t('materials.sus.c3_title')}</h3><p>{t('materials.sus.c3_text')}</p></div>
    <div class="path"><h3>{t('materials.sus.c4_title')}</h3><p>{t('materials.sus.c4_text')}</p></div>
  </div>
</div></section>
<section class="process" id="samples"><div class="wrap contact">
  <div>
    <div class="eyebrow">Samples</div><h2 style="font-size:40px">{t('materials.samples.heading')}</h2>
    <p class="sub">{t('materials.samples.sub')}</p>
  </div>
  <form class="form" onsubmit="return demoSubmit(this)">
    <label class="fl"><span>Name and company</span><input class="f" name="name" autocomplete="name" required></label>
    <label class="fl"><span>Email</span><input class="f" type="email" name="email" autocomplete="email" required></label>
    <label class="fl"><span>Phone <small>(optional)</small></span><input class="f" type="tel" name="phone" autocomplete="tel"></label>
    <label class="fl"><span>Material</span><select class="f" name="material" required><option value="">Choose a material</option><option>ACM</option><option>Fiber cement</option><option>HPL</option><option>Flashing / metal</option></select></label>
    <label class="fl"><span>Manufacturer and color <small>(optional)</small></span><input class="f" name="color" placeholder="e.g. Alucobond Classic Bronze"></label>
    <label class="fl"><span>Project name and city <small>(optional)</small></span><input class="f" name="project"></label>
    <label class="fl"><span>Shipping address</span><input class="f" name="address" autocomplete="street-address" required></label>
    <button class="btn" type="submit">Request samples &rarr;</button>
    <p class="demo-note" hidden>Preview only: nothing was sent. On the live site this request reaches our team.</p>
  </form>
</div></section>
{cta_block(r)}"""
    write("materials.html", page("materials.html", "Materials | CFS Designs US", body, active="materials.html", image="img/projects/wmata/00.jpg",
                                 desc="ACM, fiber cement, high pressure laminate (HPL) and break metal flashings from market leaders, with testing reports and samples on request."))


def tracking():
    r = ""
    body = f"""
<header class="phead" style="background-image:url(img/site/trucks.jpg)"><div class="wrap">
  <div class="eyebrow">Tracking</div><h1>{t('tracking.top.title')}</h1>
  <p class="lead">{t('tracking.top.lead')}</p>
  <div class="tways">
    <div class="tway"><b>1</b><div><h4>{t('tracking.top.w1_title')}</h4><p>{t('tracking.top.w1_text')}</p></div></div>
    <div class="tway"><b>2</b><div><h4>{t('tracking.top.w2_title')}</h4><p>{t('tracking.top.w2_text')}</p></div></div>
  </div>
  <div class="ctas" style="margin-top:26px"><a class="btn btn-blue" href="contact.html">Ask for your link &rarr;</a><button class="btn btn-ghost" type="button" onclick="return demoTrack()">See an example</button></div>
  <p class="demo-hint">{t('tracking.top.hint')}</p>
</div></header>
<section class="tracker" id="result" hidden><div class="wrap">
  <div class="tres">
    <div class="trh"><div><div class="eyebrow">Job DEMO-2026</div><h2 style="margin:8px 0 4px">Example Project</h2><p class="sub">14 pallets &middot; 9 delivered &middot; 1 on the way &middot; 4 in production</p></div><span class="pill big">EXAMPLE DATA</span></div>
    <div class="tlist" id="tlist"></div>
  </div>
</div></section>
{tracker_block(r).replace('Try the demo &rarr;', 'How it works').replace('href="tracking.html"', 'href="#top"')}
"""
    write("tracking.html", page("tracking.html", "Track a delivery | CFS Designs US", body, active="tracking.html", image="img/site/trucks.jpg",
                                desc="Follow your CFS delivery live: scan the QR code on your pallets or packing list, or ask your CFS project manager for the private link of your Job."))


def about():
    r = ""
    body = f"""
<header class="phead tall" style="background-image:url(video/drone-poster.jpg)">{bg_video(r)}<div class="wrap">
  <div class="eyebrow">About us</div><h1>{t('about.top.title')}</h1>
</div></header>
<section><div class="wrap about">
  <div>
    <p class="story">{t('about.story.p1')}</p>
    <p class="sub" style="margin-top:22px">{t('about.story.p2')}</p>
    <p class="sub" style="margin-top:22px">{t('about.story.p3')}</p>
  </div>
  <div class="aimg" style="background-image:url(img/site/factory.jpg)"></div>
</div></section>
<div class="stats"><div class="wrap">
  <div class="stat"><b>2017</b><span>Founded</span></div><div class="stat"><b>100,000</b><span>sq ft facility</span></div>
  <div class="stat"><b>100+</b><span>years of combined expertise</span></div><div class="stat"><div class="members big"><a class="mlogo" href="https://rainscreenassociation.org/" target="_blank" rel="noopener"><img src="img/site/raina.png" alt="RAINA, Rainscreen Association in North America"{wh("img/site/raina.png")}></a><a class="mlogo" href="https://www.metalconstruction.org/" target="_blank" rel="noopener"><img src="img/site/mca.png" alt="MCA, Metal Construction Association"{wh("img/site/mca.png")}></a></div><span>Industry memberships</span></div>
</div></div>
{factory_block(r)}
{cta_block(r)}"""
    write("about.html", page("about.html", "About | CFS Designs US", body, active="about.html", image="video/drone-poster.jpg",
                             desc="Since 2017, CFS Designs US has fabricated ACM, fiber cement and miscellaneous metal facades for the East Coast from a 100,000 square foot facility in Fredericksburg, Virginia."))


FAQ = [(t(f"faq.top.q{i}"), t(f"faq.top.a{i}")) for i in range(1, 9)]  # texts in site_texts.py


def faq_block():
    items = "".join(f'<details class="faq"><summary>{q}</summary><p>{a}</p></details>' for q, a in FAQ)
    return f'<section class="process" id="faq"><div class="wrap faqw"><div><div class="eyebrow">FAQ</div><h2 style="font-size:40px">{t("faq.top.heading")}</h2></div><div>{items}</div></div></section>'


def contact():
    r = ""
    body = f"""
<header class="phead short" style="background-image:url(img/projects/gmu/00.jpg)"><div class="wrap">
  <div class="eyebrow">Contact</div><h1>{t('contact.top.title')}</h1>
</div></header>
<section><div class="wrap contact">
  <div>
    <h2 style="font-size:40px">{t('contact.quote.heading')}</h2>
    <p class="sub">{t('contact.quote.sub')}</p>
    <div class="cinfo">
      <div><small>Visit</small><b>5109 Commonwealth Dr<br>Fredericksburg, VA 22407</b></div>
      <div><small>Call</small><b><a href="tel:+15404248623">(540) 424-8623</a></b></div>
      <div><small>Email</small><b><a href="mailto:info@cfsdesignsus.com">info@cfsdesignsus.com</a></b></div>
      <div><small>Hours</small><b>Monday to Friday<br>7:00 am to 3:30 pm</b></div>
    </div>
  </div>
  <div class="ctabox solo">{quote_form()}</div>
</div></section>
{faq_block()}"""
    write("contact.html", page("contact.html", "Contact | CFS Designs US", body, active="contact.html", image="img/projects/gmu/00.jpg",
                               desc="Request a quote from CFS Designs US: send drawings or a panel list. Fredericksburg, Virginia, (540) 424-8623, Monday to Friday, 7:00 am to 3:30 pm."))


def section_svg(kind):
    """Original illustrative horizontal section of a CFS system (not to scale)."""
    blue, steel, dark, line = "#0290fa", "#9aa4b2", "#2a313b", "#5c6773"
    parts = [f'<rect x="0" y="0" width="560" height="300" rx="18" fill="#0d1117"/>',
             # substrate + sheathing + WRB
             f'<rect x="40" y="40" width="34" height="220" fill="{dark}"/><text x="57" y="282" fill="{steel}" font-size="11" text-anchor="middle">Wall</text>',
             f'<rect x="74" y="40" width="6" height="220" fill="{blue}" opacity=".7"/>',
             f'<text x="77" y="30" fill="{steel}" font-size="11" text-anchor="middle">WRB</text>']
    # subframe (girts / rails)
    for y in (70, 160):
        parts.append(f'<path d="M80 {y} h60 v40 h-60" fill="none" stroke="{steel}" stroke-width="5"/>')
    parts.append(f'<text x="112" y="282" fill="{steel}" font-size="11" text-anchor="middle">CFS subframe</text>')
    if kind in ("acm_wet", "acm_dry"):
        gap = 14 if kind == "acm_dry" else 10
        for y0, y1 in ((40, 145 - gap / 2), (145 + gap / 2, 260)):
            # tray: face outside (right), returns folded back toward the wall
            parts.append(f'<path d="M150 {y0 + 3} h40 v{y1 - y0 - 6} h-40" fill="none" stroke="{blue}" stroke-width="5" stroke-linejoin="round"/>')
            parts.append(f'<rect x="186" y="{y0}" width="8" height="{y1 - y0}" fill="{blue}"/>')
        if kind == "acm_wet":
            parts.append(f'<rect x="186" y="140" width="8" height="10" fill="#e8edf2"/><circle cx="182" cy="145" r="4" fill="{steel}"/>')
            parts.append(f'<text x="330" y="150" fill="#fff" font-size="15">Sealed joint (wet seal)</text>')
        else:
            parts.append(f'<rect x="150" y="138" width="44" height="14" fill="#0d1117"/><rect x="150" y="141" width="6" height="8" fill="{steel}"/>')
            parts.append(f'<text x="330" y="150" fill="#fff" font-size="15">Open reveal (dry joint)</text>')
        parts.append(f'<path d="M200 145 L320 145" stroke="{line}" stroke-dasharray="4 4"/>')
        for y in (95, 205):
            parts.append(f'<path d="M140 {y} h12" stroke="{steel}" stroke-width="4"/>')
        parts.append(f'<text x="330" y="80" fill="#fff" font-size="15">ACM tray, routed and returned</text><path d="M198 75 L320 75" stroke="{line}" stroke-dasharray="4 4"/>')
        parts.append(f'<text x="330" y="215" fill="#fff" font-size="15">Clip and extrusion on subframe</text><path d="M140 205 L320 210" stroke="{line}" stroke-dasharray="4 4"/>')
    else:
        for y0, y1 in ((40, 140), (150, 260)):
            parts.append(f'<rect x="146" y="{y0}" width="16" height="{y1 - y0}" fill="#8f8a82"/>')
        parts.append(f'<rect x="146" y="140" width="16" height="10" fill="{dark}"/>')
        if kind == "fc_hidden":
            for y in (90, 205):
                parts.append(f'<path d="M140 {y} h14" stroke="{blue}" stroke-width="5"/>')
            parts.append(f'<text x="330" y="100" fill="#fff" font-size="15">Concealed anchors, no visible screws</text><path d="M160 95 L320 95" stroke="{line}" stroke-dasharray="4 4"/>')
        else:
            for y in (90, 205):
                parts.append(f'<circle cx="168" cy="{y}" r="5" fill="{blue}"/><path d="M140 {y} h28" stroke="{blue}" stroke-width="3"/>')
            parts.append(f'<text x="330" y="100" fill="#fff" font-size="15">Colour-matched face fasteners</text><path d="M175 95 L320 95" stroke="{line}" stroke-dasharray="4 4"/>')
        parts.append(f'<text x="330" y="150" fill="#fff" font-size="15">Fiber cement panel</text><path d="M165 150 L320 150" stroke="{line}" stroke-dasharray="4 4"/>')
        parts.append(f'<text x="330" y="215" fill="#fff" font-size="15">Ventilated cavity behind</text><path d="M120 215 L320 215" stroke="{line}" stroke-dasharray="4 4"/>')
    parts.append(f'<text x="530" y="285" fill="#5c6773" font-size="10" text-anchor="end">Illustrative section, not to scale</text>')
    return '<svg viewBox="0 0 560 300" role="img" aria-label="Illustrative section of the system" font-family="system-ui,sans-serif">' + "".join(parts) + "</svg>"


SYSTEMS = [
    ("cfs-3000", "CFS 3000", "ACM Wet Joint System", "acm_wet", ("img/projects/wardman/00.jpg", "ACM facade by CFS: Wardman Park, Washington, DC"),
     "systems.list.cfs3000"),
    ("cfs-4000", "CFS 4000", "ACM Dry Joint System", "acm_dry", ("img/projects/edgewood/00.jpg", "ACM facade by CFS: Edgewood, Washington, DC"),
     "systems.list.cfs4000"),
    ("cfs-5000", "CFS 5000", "Fiber Cement Concealed Fastener System", "fc_hidden", ("img/projects/225/00.jpg", "Fiber cement facade by CFS: 225 Vine Street, Washington, DC"),
     "systems.list.cfs5000"),
    ("cfs-6000", "CFS 6000", "Fiber Cement Face Fastener System", "fc_face", ("img/projects/pickersgille/00.jpg", "Fiber cement facade by CFS: Pickersgill, Towson, MD"),
     "systems.list.cfs6000"),
]


def systems():
    r = ""
    cards = "".join(f'<a class="syscard" href="#{k}"><b>{code}</b><span>{E(name)}</span></a>' for k, code, name, *_ in SYSTEMS)
    blocks = "".join(f"""<div class="sys" id="{k}">
      <div class="systxt"><div class="eyebrow">{code}</div><h2>{E(name)}</h2><p class="sub">{t(desc)}</p>
        <ul class="syslist"><li>Shop drawings and engineering support</li><li>Fabricated in our Fredericksburg factory</li><li>Subframe, panels and flashing from one partner</li><li>Testing report available</li></ul>
        <a class="btn btn-ghost" href="contact.html">Request the {code} report</a></div>
      <div class="sysvis"><figure class="sysphoto" style="background-image:url({img[0]})"><figcaption>{E(img[1])}</figcaption></figure><div class="sysdraw">{section_svg(kind)}</div></div>
    </div>""" for k, code, name, kind, img, desc in SYSTEMS)
    body = f"""
<header class="phead" style="background-image:url(img/projects/gmu/00.jpg)"><div class="wrap">
  <div class="eyebrow">CFS Systems</div><h1>{t('systems.top.title')}</h1>
  <p class="lead">{t('systems.top.lead')}</p>
</div></header>
<section style="padding-top:60px"><div class="wrap">
  <div class="syscards">{cards}</div>
  <div class="syss">{blocks}</div>
</div></section>
{cta_block(r)}"""
    write("systems.html", page("systems.html", "CFS Systems | CFS Designs US", body, active="systems.html", image="img/projects/gmu/00.jpg",
                               desc="Four CFS rainscreen systems for ACM and fiber cement: CFS 3000, 4000, 5000 and 6000, engineered, tested and fabricated by CFS Designs US."))


def careers():
    r = ""
    jobs = "https://www.linkedin.com/company/33312311/jobs/"
    body = f"""
<header class="phead" style="background-image:url(img/site/factory.jpg)"><div class="wrap">
  <div class="eyebrow">Careers</div><h1>{t('careers.top.title')}</h1>
  <p class="lead">{t('careers.top.lead')}</p>
</div></header>
<section><div class="wrap about">
  <div>
    <div class="eyebrow">Now hiring</div>
    <h2 style="margin:10px 0 18px">{t('careers.job.title')}</h2>
    <p class="story">{t('careers.job.p1')}</p>
    <p class="sub" style="margin-top:22px">{t('careers.job.p2')}</p>
    <p style="margin-top:30px"><a class="btn btn-blue" href="{jobs}" target="_blank" rel="noopener">See our openings on LinkedIn &rarr;</a></p>
  </div>
  <div class="aimg" style="background-image:url(img/site/drawings.jpg)"></div>
</div></section>
"""
    write("careers.html", page("careers.html", "Careers | CFS Designs US", body, active="careers.html", image="img/site/drawings.jpg",
                               desc="Careers at CFS Designs US in Fredericksburg, Virginia: we are hiring Sales Representatives. See our openings on LinkedIn."))


def seo_files():
    """robots.txt and sitemap.xml, both from the PREVIEW flag: closed while it is a preview, open at go-live."""
    sitemap = os.path.join(ROOT, "sitemap.xml")
    if PREVIEW:
        write("robots.txt", "User-agent: *\nDisallow: /\n")
        if os.path.exists(sitemap):
            os.remove(sitemap)
        return
    write("robots.txt", f"User-agent: *\nAllow: /\n\nSitemap: {SITE_URL}/sitemap.xml\n")
    urls = "".join(f"<url><loc>{SITE_URL}/{'' if path == 'index.html' else path}</loc></url>\n" for path, index in PAGES if index)
    write("sitemap.xml", f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls}</urlset>\n')


def build_all():
    del PAGES[:]
    home(); portfolio(); services(); systems(); materials(); tracking(); about(); contact(); careers()
    for i, p in enumerate(P):
        project(i, p)
    seo_files()
    # The catalog of editable texts, read by CFS Core (Website texts). Not served by the website (_config.yml).
    write("data/texts.json", json.dumps(site_texts.catalog(), ensure_ascii=False, indent=1) + "\n")
    return len(PAGES)


if __name__ == "__main__":
    print("built", build_all(), "pages")
    if TEXT_OVERRIDES or TEXT_SKIPPED:
        print("texts from CFS Core:", len(TEXT_OVERRIDES), "used", (", ignored: " + ", ".join(TEXT_SKIPPED)) if TEXT_SKIPPED else "")
