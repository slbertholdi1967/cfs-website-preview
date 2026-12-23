# New CFS website: handoff (Nov 14 2026)

Read this first in a new session. The owner's working style and golden rules are in
`cfs-core-compass/docs/HANDOFF.md` (summary below).

## How to work with the owner (Sergio Bertholdi)

- Chat in **Portuguese**; everything on the site is in **English**.
- **Numbered questions with lettered options** (last number used: **189**; continue from 190). Answers come as "157=a".
- **One step at a time**, preview before building, **never invent facts** (no fake testimonials, cities, materials,
  systems or AI-made photos presented as CFS work). Be economical; warn before running several agents.
- Commit and push after each change; the site redeploys by itself in about 1 minute.

## What it is

A static preview of the new www.cfsdesignsus.com for the board, live at **https://preview.cfsdesignsus.com**
(GitHub Pages from this public repo, branch `main`, CNAME `preview.cfsdesignsus.com`; DNS CNAME `preview` ->
`slbertholdi1967.github.io` in Squarespace Domains; HTTPS works). The live Squarespace site and the CFS apps are untouched.
Every page is `noindex`, `robots.txt` blocks everything, the footer says "Preview of the new website - not public".

- `python3 build.py` builds all 50 pages from `data/projects.json` (42 projects: name, location, description, photos,
  copied from the current site; sectors are classified in `build.py` `SECTOR`, owner may correct them).
- Pages: Home, Services, **CFS Systems** (3000 ACM wet joint, 4000 ACM dry joint, 5000 FC concealed fastener,
  6000 FC face fastener, with original illustrative section drawings; owner approved, decision 150a), Materials,
  Portfolio (filters + search), one page per project (gallery + lightbox using `img/projects/<slug>/full/`),
  Tracking (DEMO-2026 example data only), About, Contact (quote form demo: nothing is sent).
- Photos: originals downloaded at full size and enhanced with `tools/enhance_photos.py` (Real-ESRGAN general x4v3 ONNX
  upscaling for small photos, vertical/keystone correction, white balance, levels, local contrast, vibrance, highlight
  colour protection). Before/after examples: `docs/CFS_Photos_Before_After.jpg`.
- Video: the facility drone film from the old About page (decrypted from Squarespace HLS), `video/drone-loop.mp4`
  (muted background loop on Home "Our facility" and About header) and `video/cfs-facility.mp4` (full film with sound,
  opened by "Watch the aerial film"). The old site's version shows a leftover "Enter your caption or title here" title
  at the start; ours is cut. Music origin unknown: owner to confirm or replace with royalty-free music.
- Proposal PDF shown earlier: `docs/CFS_Website_Proposal.pdf`.

## Decisions and advice already given

- **CFS does not install** (owner, Nov 14): never suggest installation services; installers are customers.
  Home card "For installers: We supply. You install." with the note "CFS does not install".

- Competitors reviewed: ceimaterials.com, amdnj.com, ecmsinc.net (they show named "systems", downloads, news; none has delivery tracking).
- Squarespace cannot do the integrations (tracking, quotes into CFS Jobs) and only ~70% of the look: recommend our own site.
- Official hosting recommendation: **Cloudflare Pages free plan** (commercial use allowed, unmetered static bandwidth,
  DDoS protection). GitHub Pages is fine for the preview but GitHub says it is not for business sites.
  Render Pro (owner asked) adds nothing we need; do not recommend it.
- Integration uses the Supabase we already pay for. Customer tracking only through the private customer link or the
  pallet QR code (never by typing a Job number alone). Branded customers never see CFS.
- Integration ideas offered (owner will choose): live tracking, quote request -> CFS Jobs lead + files, portfolio fed
  from finished Jobs (approval by owner/Mark), live totals on the home page, customer portal, testing reports with
  contact capture, news/careers managed in Core, installer videos.
- The biggest real investment is **professional photos and video** (owner agrees).

## Open items

1. Owner is **reviewing the site**; apply his adjustments.
2. **Email to the board with the link** (decision 153): prepare ONLY when he says so, with migration / cost / security
   summary and the integration ideas he keeps. Question **152** (language of the summary) not answered yet.
3. `docs/CFS_Projects_Systems.xlsx`: owner will fill in the CFS system used in each project; then show the system on
   each project page and the projects on each system page.
4. Question **154** (shot list PDF for the photographer: now / after board approval / no) not answered yet.
5. Competitor review done (Nov 14): CEI and ECMS offer free downloads (CSI specs, details, data sheets, warranties,
   color charts; CEI names its tests: ASTM E283/E330/E331, AAMA 501.1/508, NFPA 285, Florida approval). Owner sent Mark an
   email (157) asking for the CFS documents and test standards, which services CFS offers (3D scanning, BIM, estimating,
   PM, installation) and any factory certifications. **Downloads page (158a): build when Mark's files arrive.**
   Done: LinkedIn link in footer (160a, linkedin.com/company/33312311); Careers page with Sales Representatives and
   link to LinkedIn openings (161b, 166b). No News page, no leadership page (162b). 164 = all, done Nov 14: home
   audience paths, project map on Portfolio (data/us-states-albers.json, CITY coords in build.py), Materials
   sustainability + sample request (demo), Contact FAQ, brochure PDF (`python3 tools/make_brochure.py` ->
   downloads/, rerun when content changes). Testimonials NOT built: need real quotes with permission.
   Owner to confirm: CFS supplies EPD/LEED documents, sends samples, FAQ answers.
7. **167a: Mark publishes new portfolio projects from a screen in CFS Core** ("as if everything already worked").
   Proposed: Core page Website > Projects (draft/publish), table + private storage bucket (SQL approved/applied by
   owner), Core server function with a GitHub token (Lovable secret) commits the project to this repo, a GitHub Action
   enhances photos, builds and deploys. 168a (admins only: Sergio + Mark), 169a (Mark publishes directly), 170a (42
   projects imported), 171b (sector/system optional), 172a (screen approved). Built Nov 14: SQL applied by owner
   (`website_projects` + bucket `website-photos` + permission `website.publish`); Core `/website` screens and
   `websitePublish` server function (cfs-core-compass); here `tools/import_content.py` + workflow
   `publish-content.yml`. Pending: owner applies 1-line SQL (admin gets website.publish), creates the GitHub token
   (fine-grained, this repo, Contents read/write) and saves it in Lovable as secret WEBSITE_GITHUB_TOKEN, publishes
   Core in Lovable, then we test one publish together. Brochure PDF is not rebuilt by the workflow (run by hand).
9. **Jobs map** (174b, 175a, 176, 177, 178a): Portfolio map shows every CFS Job by city with its name only (no
   customer/address); own-branding customers (STO Corp) and Jobs with pt_job_logos are excluded. Jobs at the same
   address are one place (address code "site"), scope words removed ("Wardman Park ACM"+"Bending" = "Wardman Park"),
   and a Job matching a portfolio project in the same city is shown as that project. The database sends the list
   (repository_dispatch "jobs-map", key in Supabase Vault "website_github_token") when Jobs change, nightly too;
   workflow runs tools/jobs_map.py (grouping, typo fixes CITY_ALIAS) and writes data/jobs-map.json; dots placed by
   ZIP (data/cities.json). Nov 30: Vault key fixed, automatic sends work (HTTP 204, workflow OK); the 12 city typos
   were corrected in CFS Jobs by owner-approved SQL (CITY_ALIAS kept as a safety net). **Mark (Nov 14): no Job names for now**: only city/state/ZIP are saved and the panel says
   "N more projects". To show names later: GitHub > Settings > Secrets and variables > Actions > Variables >
   SHOW_JOB_NAMES = true (next send from the database brings them). Names of an earlier version remain in git history.
10. **Tracking page (179):** no Job number field; a Job opens only from its QR code or a private link the PM sends.
11. **LinkedIn (180a, 181a):** Core "LinkedIn post" button on published projects: ready text (project fields only,
   hashtags), Copy text, photo downloads, Open LinkedIn. Nothing posts automatically. At go-live set
   WEBSITE_IS_PUBLIC = true in cfs-core-compass src/lib/website-projects-rules.ts so posts link to the project page.
12. **Second competitor review (Nov 14):** asked Mark (owner's email) for testimonials (183), a case-study project
   (184), whether CFS offers FR core / single panel replacement / rush fabrication / AIA course (185), MCA MCM
   Certified Fabricator and ARCAT/SpecLink listing (186). Update the site when he answers. 182=b: 4 photo downloads.
13. **Header contact (187a):** phone and email as two round icons in the menu on every page (tel: / mailto:).
14. **Membership logos (189a, Nov 30):** RAINA and MCA association logos (img/site/raina.png, mca.png) in white cards
   in the footer and About. Swap MCA for its "MEMBER" logo when Mark sends it. Earlier note: MCA member logo PNG (owner downloads from the MCA member portal; also a white version if any) for
   footer + About; 188 (RAINA logo?) not answered. LinkedIn video boost (Panel Tracker video): owner waits for the
   site approval; check the video shows no customer names, Job numbers or addresses before boosting.
8. **At go-live, only after board approval** (owner, Nov 14): host on Cloudflare Pages (free) connected to this repo,
   point www.cfsdesignsus.com to it (Squarespace Domains), set `PREVIEW = False` in build.py, so the footer reads "Developed by Sergio
   Bertholdi" instead of "Preview of the new website - not public"; also remove noindex and open robots.txt.
6. Enforce HTTPS is on (owner, Nov 30): http:// redirects to https://.
15. **Dec 9 audit fixes:** internal files are no longer served on the website address (`_config.yml`, see README;
   the repository is still public on github.com); test Jobs/cities dropped from the map; `PREVIEW` in build.py now
   also drives noindex, robots.txt and sitemap.xml (item 8: only the flag changes at go-live); contact and sample
   forms have labels, Email and Phone apart, and a working drop area (still demos); the background film loads only
   on screens of 700 px or wider without Save-Data; system font (no Inter file in the repo). Left: photos to WebP.

- Dec 18 2026: LBJ Hospital Expansion (Job 2025-13, Houston, TX) added straight to data/projects.json with 11 enhanced
  photos (materials from CFS Inventory: ALUCOBOND 4 mm Salmon Terra Cotta x3 shades + McNair Charcoal). The first 23
  WhatsApp photos (pavilion with teal canopy, "Skyline Cafe") looked like another job and were not used. Pending: owner
  runs LBJ_Website_Project_SQL_for_approval.sql so CFS Core keeps the project on its next publish.

## Website texts from CFS Core (Dec 21-23 2026, owner 191a / 192)

Live: CFS Core /website/texts (owner confirmed the list loads, Dec 23). Table website_texts applied Dec 21. Texts come
from site_texts.py; publishing commits content/texts.json and the workflow rebuilds. NOT yet seen: the first real
publish of a text going through to the site (check the workflow run and the page when it happens).
Owner 194: Mark stays Viewer in Lovable; nothing more to do on his request to prompt Lovable himself.
