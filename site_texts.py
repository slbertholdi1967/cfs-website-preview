"""The website texts that can be changed in CFS Core (screen "Website texts", owner decision 191a).

Every text below has a key, a label for the CFS Core screen and the default wording. CFS Core commits the changed
texts to content/texts.json ({"key": "new text"}); build.py uses them instead of the defaults. Texts are plain text:
they are always HTML-escaped, so nobody can put code on the site from CFS Core. build.py also writes data/texts.json,
the catalog CFS Core reads to show the screen (pages, sections, labels, defaults).

To make a new text editable: add it here and use t("key") in build.py. Never rename a key that is in use: a text
already changed in CFS Core would go back to the default (the old key is ignored and reported by the build).
"""
import json, os, re

# Page tabs of the CFS Core screen, in order: key, tab name, page that shows the texts.
PAGES = [
    ("home", "Home", "index.html"),
    ("services", "Services", "services.html"),
    ("systems", "CFS Systems", "systems.html"),
    ("materials", "Materials", "materials.html"),
    ("portfolio", "Portfolio", "portfolio.html"),
    ("tracking", "Tracking", "tracking.html"),
    ("about", "About", "about.html"),
    ("contact", "Contact", "contact.html"),
    ("faq", "FAQ", "contact.html#faq"),
    ("careers", "Careers", "careers.html"),
    ("footer", "Footer", "index.html"),
]

# Sections inside a page: "page.section" -> name shown on the screen.
SECTIONS = {
    "home.hero": "Top of the page",
    "home.paths": "What are you looking for?",
    "home.services": "One-stop shop",
    "home.how": "How we work",
    "home.tracker": "Live tracking (also on the Tracking page)",
    "home.portfolio": "Portfolio",
    "home.factory": "Our facility (also on the About page)",
    "home.cta": "Request a quote box (bottom of most pages)",
    "services.top": "Top of the page",
    "services.list": "The six services (the first sentence also shows on the Home page)",
    "systems.top": "Top of the page",
    "systems.list": "The four CFS systems",
    "materials.top": "Top of the page",
    "materials.cards": "Materials",
    "materials.reports": "Testing reports",
    "materials.sus": "Sustainability",
    "materials.samples": "Samples",
    "portfolio.top": "Top of the page",
    "portfolio.map": "Map",
    "tracking.top": "Top of the page",
    "about.top": "Top of the page",
    "about.story": "Our story",
    "contact.top": "Top of the page",
    "contact.quote": "Request a quote",
    "faq.top": "Questions and answers",
    "careers.top": "Top of the page",
    "careers.job": "Open position",
    "footer.main": "Footer (every page)",
}

L = True  # long text (paragraph): the CFS Core screen shows a bigger box

TEXTS = [
    # key, label, default, [long]
    ("home.hero.title", "Title", "Rainscreen facades,"),
    ("home.hero.title_blue", "Title, blue part", "from drawing to delivery."),
    ("home.hero.lead", "Text under the title", "Shop drawings, engineering, fabrication, subframing, flashing and distribution. One partner, one 100,000 sq ft facility in Fredericksburg, Virginia, and every pallet tracked to your jobsite.", L),

    ("home.paths.heading", "Heading", "What are you looking for?"),
    ("home.paths.p1_for", "Column 1, for whom", "For architects & engineers"),
    ("home.paths.p1_title", "Column 1, title", "Specify with confidence."),
    ("home.paths.p2_for", "Column 2, for whom", "For general contractors"),
    ("home.paths.p2_title", "Column 2, title", "Clear quotes, on schedule."),
    ("home.paths.p3_for", "Column 3, for whom", "For installers"),
    ("home.paths.p3_title", "Column 3, title", "We supply. You install."),
    ("home.paths.p3_note", "Column 3, note", "CFS does not install. We work for installers, never against them."),

    ("home.services.heading", "Heading", "Everything your facade needs, under one roof."),
    ("home.services.sub", "Text under the heading", "From the first sketch to the last pallet on site, one team owns the details, so your crew installs instead of chasing parts.", L),

    ("home.how.heading", "Heading", "From shop drawing to signed delivery."),
    ("home.how.sub", "Text under the heading", "Every panel has an ID. Every step is recorded. Nothing is guessed."),
    ("home.how.s1_title", "Step 1, title", "Plan"),
    ("home.how.s1_text", "Step 1, text", "Your drawings become a panel list, checked line by line before anything is cut.", L),
    ("home.how.s2_title", "Step 2, title", "Fabricate"),
    ("home.how.s2_text", "Step 2, text", "Routing and bending in our own factory, each piece scanned as it is finished.", L),
    ("home.how.s3_title", "Step 3, title", "Pack"),
    ("home.how.s3_text", "Step 3, text", "Pallets built by area and elevation, with a QR code and a packing list.", L),
    ("home.how.s4_title", "Step 4, title", "Load"),
    ("home.how.s4_text", "Step 4, text", "Photos and the driver's signature at loading, sent to you automatically.", L),
    ("home.how.s5_title", "Step 5, title", "Deliver"),
    ("home.how.s5_text", "Step 5, text", "Proof of Delivery with photos, signature and time, the moment it arrives.", L),

    ("home.tracker.heading", "Heading", "Know where your facade is. Always."),
    ("home.tracker.sub", "Text under the heading", "Every Job gets its own live page. Your project manager sees what is cut, what is packed, what is on the truck and what was delivered, with photos and signatures.", L),
    ("home.tracker.f1", "Point 1", "Live status of every pallet, from the factory floor to your site."),
    ("home.tracker.f2", "Point 2", "Proof of Loading and Proof of Delivery by email, with photos."),
    ("home.tracker.f3", "Point 3", "Delivery date confirmations before the truck leaves."),
    ("home.tracker.f4", "Point 4", "One link for the whole Job. No account, no app to install."),

    ("home.portfolio.heading", "Heading", "Buildings we are proud of."),

    ("home.factory.heading", "Heading", "100,000 square feet in Fredericksburg, Virginia."),
    ("home.factory.sub", "Text under the heading", "Fabrication, bending, warehouse and loading docks on one campus, so every facade leaves complete and on time.", L),

    ("home.cta.heading", "Heading", "Send us your drawings. Get a clear quote."),
    ("home.cta.text", "Text", "Upload plans or a panel list and tell us your schedule. A real person from our team answers you, Monday to Friday, 7:00 am to 3:30 pm.", L),

    ("services.top.title", "Title", "One partner for the whole rainscreen."),
    ("services.top.lead", "Text under the title", "Our one-stop shop model supports your team from the first drawing to the last pallet on site.", L),
    ("services.list.drawings_title", "Shop Drawings, title", "Shop Drawings"),
    ("services.list.drawings_text", "Shop Drawings, text", "We do not just build beautiful facades, we build success from the start. Our in-house team creates meticulous shop drawings, so every detail of your metal panel or fiber cement project is clear, precise and efficient. That means fewer errors, smoother construction, and a project that stays on schedule and on budget.", L),
    ("services.list.engineering_title", "Engineering, title", "Engineering & Design Assistance"),
    ("services.list.engineering_text", "Engineering, text", "Engineers, architects and draftsmen with over 100 years of combined construction expertise help you shape the design and make it buildable, from the first concept to the final detail.", L),
    ("services.list.fabrication_title", "Fabrication, title", "Fabrication"),
    ("services.list.fabrication_text", "Fabrication, text", "We combine technology with craftsmanship to deliver stunning, durable metal panel and fiber cement facades. Our in-house fabrication ensures the highest quality and unmatched lead times, while our team works with you to achieve your design vision.", L),
    ("services.list.subconstruction_title", "Subconstruction, title", "Rainscreen Subconstruction"),
    ("services.list.subconstruction_text", "Subconstruction, text", "The tested subframe systems behind the facade: fabricated and supplied with the panels, so the whole rainscreen comes from one partner.", L),
    ("services.list.bending_title", "Flashing & Bending, title", "Flashing & Bending"),
    ("services.list.bending_text", "Flashing & Bending, text", "Copings, flashings and trims bent to profile on our own brakes, labeled by Job and packed with the panels they belong to.", L),
    ("services.list.distribution_title", "Distribution, title", "Distribution"),
    ("services.list.distribution_text", "Distribution, text", "High quality interior and exterior products from market leaders around the world, packed by area and delivered on schedule, every pallet tracked.", L),

    ("systems.top.title", "Title", "Tested systems. Built by us."),
    ("systems.top.lead", "Text under the title", "Four rainscreen systems for ACM and fiber cement, engineered, tested and fabricated by CFS Designs US.", L),
    ("systems.list.cfs3000", "CFS 3000, text", "Aluminum composite panels routed and returned into trays, with sealed joints for a crisp, continuous facade line.", L),
    ("systems.list.cfs4000", "CFS 4000, text", "Aluminum composite panels with open reveals: a rainscreen that drains and ventilates, with clean shadow lines.", L),
    ("systems.list.cfs5000", "CFS 5000, text", "Fiber cement panels held by concealed anchors on the CFS subframe, for a smooth face with no visible screws.", L),
    ("systems.list.cfs6000", "CFS 6000, text", "Fiber cement panels fixed with colour-matched face fasteners on the CFS subframe: fast, economical and proven.", L),

    ("materials.top.title", "Title", "Top quality products from market leaders."),
    ("materials.top.lead", "Text under the title", "From break metal trims to complete facade systems, our suppliers give you the best materials for every rainscreen.", L),
    ("materials.cards.acm_title", "Card 1, title", "ACM"),
    ("materials.cards.acm_text", "Card 1, text", "Aluminum composite material panels in custom finishes and colors, routed and folded in-house.", L),
    ("materials.cards.fc_title", "Card 2, title", "Fiber Cement"),
    ("materials.cards.fc_text", "Card 2, text", "Fiber cement panels and planks, cut to size and supplied with the right fastening system.", L),
    ("materials.cards.hpl_title", "Card 3, title", "High Pressure Laminate (HPL)"),
    ("materials.cards.hpl_text", "Card 3, text", "Durable, color-stable HPL facade panels for exterior and interior work.", L),
    ("materials.cards.metal_title", "Card 4, title", "Flashing & Miscellaneous Metals"),
    ("materials.cards.metal_text", "Card 4, text", "Break metal trims, copings and flashings that finish every facade.", L),
    ("materials.reports.heading", "Heading", "Our testing reports."),
    ("materials.reports.sub", "Text under the heading", "CFS systems are tested. Architects and engineers can request each report.", L),
    ("materials.sus.heading", "Heading", "Better walls, less waste."),
    ("materials.sus.sub", "Text under the heading", "A rainscreen is one of the most durable ways to clad a building. Here is how we help your project meet its goals.", L),
    ("materials.sus.c1_title", "Card 1, title", "Ventilated, insulated walls"),
    ("materials.sus.c1_text", "Card 1, text", "A rainscreen keeps the insulation outside the structure and lets the cavity behind the panels drain and dry, which helps the wall manage moisture and energy.", L),
    ("materials.sus.c2_title", "Card 2, title", "Recyclable materials"),
    ("materials.sus.c2_text", "Card 2, text", "Aluminum can be recycled again and again without losing its properties, and the metal in our panels, trims and subframes can be recovered at the end of the building's life.", L),
    ("materials.sus.c3_title", "Card 3, title", "Documents for your submittals"),
    ("materials.sus.c3_text", "Card 3, text", "Ask us for the manufacturer documentation your project needs: Environmental Product Declarations (EPDs), LEED data sheets and recycled content letters.", L),
    ("materials.sus.c4_title", "Card 4, title", "Close to your jobsite"),
    ("materials.sus.c4_text", "Card 4, text", "Fabricated in Fredericksburg, Virginia, a short drive from Washington, DC, Maryland and Northern Virginia, with full pallets packed by area.", L),
    ("materials.samples.heading", "Heading", "See the real finish."),
    ("materials.samples.sub", "Text under the heading", "Colors look different on screen. Tell us the material and the color you are considering, and we will send you a sample.", L),

    ("portfolio.top.lead", "Text under the title", "Residential towers, hospitals, universities, stores and public buildings across the East Coast and beyond.", L),
    ("portfolio.map.sub", "Text under the map heading", "Tap a city to see what we built there. Blue cities have projects with photos."),

    ("tracking.top.title", "Title", "Follow your delivery, live."),
    ("tracking.top.lead", "Text under the title", "Everything about your Job is in the QR code on your pallets and packing lists. Scan it with your phone camera and your Job's live page opens. No account, no password.", L),
    ("tracking.top.w1_title", "Way 1, title", "Scan the QR code"),
    ("tracking.top.w1_text", "Way 1, text", "Every CFS pallet and packing list carries the QR code of its Job.", L),
    ("tracking.top.w2_title", "Way 2, title", "Or ask your project manager"),
    ("tracking.top.w2_text", "Way 2, text", "No QR code at hand? Ask your CFS project manager and we send you the private link of your Job by email or text message.", L),
    ("tracking.top.hint", "Security note", "For your security, a Job can only be opened from its QR code or its private link, never by typing a Job number.", L),

    ("about.top.title", "Title", "Since 2017, building the East Coast's facades."),
    ("about.story.p1", "Paragraph 1 (large)", "Since 2017, CFS Designs US has been the premier fabricator of ACM, Fiber Cement, and miscellaneous metal facades for the East Coast. Our 100,000 square foot facility allows us to handle all aspects of fabrication and distribution, ensuring a smooth and efficient experience for our clients.", L),
    ("about.story.p2", "Paragraph 2", "With a team of engineers, builders, architects, and draftsmen boasting over 100 years of combined construction expertise, we can tackle any project, from assisting with the design phase to flawless execution.", L),
    ("about.story.p3", "Paragraph 3", "Our vision is to provide design solutions to our clients: high quality interior and exterior products from market leaders around the world, plus shop drawing, engineering and design assistance services. This full spectrum approach brings value that results in lasting relationships.", L),

    ("contact.top.title", "Title", "Let's build your facade."),
    ("contact.quote.heading", "Heading", "Request a quote"),
    ("contact.quote.sub", "Text under the heading", "Send drawings, a panel list or just an idea. We answer Monday to Friday, 7:00 am to 3:30 pm.", L),

    ("faq.top.heading", "Heading", "Questions we hear often."),
    ("faq.top.q1", "Question 1", "What do you need to prepare a quote?"),
    ("faq.top.a1", "Answer 1", "Architectural drawings, elevations or a panel list, in PDF, DWG or Excel, plus your schedule. If you only have an idea, send it anyway: our team will tell you what is missing.", L),
    ("faq.top.q2", "Question 2", "Which materials do you work with?"),
    ("faq.top.a2", "Answer 2", "Aluminum composite (ACM), fiber cement, high pressure laminate (HPL) and break metal flashings, from manufacturers such as Alucobond, Alpolic, Reynobond, Equitone, Nichiha and Fundermax.", L),
    ("faq.top.q3", "Question 3", "Do you provide shop drawings and engineering?"),
    ("faq.top.a3", "Answer 3", "Yes. Our in-house team prepares the shop drawings and supports the design and engineering, from the first concept to the final detail.", L),
    ("faq.top.q4", "Question 4", "Are CFS systems tested?"),
    ("faq.top.a4", "Answer 4", "Yes. Each CFS system (3000, 4000, 5000 and 6000) has a testing report. Architects and engineers can request it from our team.", L),
    ("faq.top.q5", "Question 5", "Do you supply the subframe and the flashing too?"),
    ("faq.top.a5", "Answer 5", "Yes. Panels, rainscreen subframe and flashings can all come from CFS, packed together by area so your crew has everything it needs.", L),
    ("faq.top.q6", "Question 6", "Where do you work?"),
    ("faq.top.a6", "Answer 6", "We are based in Fredericksburg, Virginia. Our featured projects are in 10 states, from Massachusetts to Texas, with most of them in Washington, DC, Maryland and Virginia.", L),
    ("faq.top.q7", "Question 7", "How do I follow my delivery?"),
    ("faq.top.a7", "Answer 7", "Every Job has its own tracking page. Use the private link we send you or scan the QR code on any CFS pallet to see what is in production, on the truck or delivered.", L),
    ("faq.top.q8", "Question 8", "When can I reach you?"),
    ("faq.top.a8", "Answer 8", "Monday to Friday, 7:00 am to 3:30 pm, at (540) 424-8623 or info@cfsdesignsus.com.", L),

    ("careers.top.title", "Title", "Join the team."),
    ("careers.top.lead", "Text under the title", "We are growing. Help us build the East Coast's facades, from drawing to delivery.", L),
    ("careers.job.title", "Position", "Sales Representatives"),
    ("careers.job.p1", "Paragraph 1 (large)", "We are looking for new sales professionals to bring CFS rainscreen facades to architects, general contractors and installers.", L),
    ("careers.job.p2", "Paragraph 2", "You will work with a team of engineers, architects and draftsmen with over 100 years of combined construction expertise, backed by our 100,000 square foot facility in Fredericksburg, Virginia.", L),

    ("footer.main.tagline", "Line under the logo", "Your one-stop shop for rainscreen facades."),
]

MAX_LEN = 2000  # same limit as CFS Core

DEFAULTS = {row[0]: row[2] for row in TEXTS}


def load_overrides(path):
    """content/texts.json -> {key: text}. Unknown keys and empty or too long texts are ignored (and reported)."""
    if not os.path.exists(path):
        return {}, []
    raw = json.load(open(path, encoding="utf-8"))
    out, skipped = {}, []
    for k, v in (raw.items() if isinstance(raw, dict) else []):
        # Same as CFS Core (normalizeText): invisible characters go, runs of spaces and line breaks become one space.
        v = " ".join(re.sub("[\u200b-\u200d\u2060\ufeff]", "", v).split()) if isinstance(v, str) else ""
        if k in DEFAULTS and v and len(v) <= MAX_LEN:
            out[k] = v
        else:
            skipped.append(k)
    return out, skipped


def catalog():
    """data/texts.json, read by CFS Core: pages in order, each with its sections and texts."""
    pages = []
    for pk, name, url in PAGES:
        secs = []
        for sk, sname in SECTIONS.items():
            if sk.split(".")[0] != pk:
                continue
            items = [{"key": k, "label": lbl, "default": d, "long": bool(rest and rest[0])}
                     for k, lbl, d, *rest in TEXTS if k.rsplit(".", 1)[0] == sk]
            if items:
                secs.append({"key": sk, "name": sname, "texts": items})
        pages.append({"key": pk, "name": name, "url": url, "sections": secs})
    return {"version": 1, "max_length": MAX_LEN, "pages": pages}


def check():
    keys = [row[0] for row in TEXTS]
    assert len(keys) == len(set(keys)), "duplicate text key"
    for k in keys:
        assert k.rsplit(".", 1)[0] in SECTIONS, f"text {k} has no section"
    for row in TEXTS:
        assert row[2] == " ".join(row[2].split()) and row[2], f"text {row[0]} has extra spaces"


check()
