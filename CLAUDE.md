# The Unposed Story — website project notes

Read this first before changing the site. It records the decisions behind the
November 2026 redesign so future work keeps them (or changes them on purpose).

## Business facts (source of truth for copy, schema, FAQ)
- Brand: **The Unposed Story** — Wedding Photography & Cinematic Films, Mumbai
- Founder & lead photographer: **Sandip Lade**
- WhatsApp / phone: **+91 70452 78377** (`917045278377` in wa.me links)
- Email: **weddings.theunposedstory@gmail.com**
- Instagram: **@theunposedstory**
- Google Business Profile: https://share.google/cvQrrWLizStUaVHD7 (linked in footer icon row, homepage rating,
  Reviews page buttons, Contact map; in schema sameAs + hasMap). Direct review link ("Leave a review" buttons):
  https://g.page/r/CQnMU70DTcOYEBM/review
- Based in Mumbai (owner changed back from Kharghar, 29 Dec 2026); covers Navi Mumbai (incl. Kharghar), Thane, Pune, pan-India + destination weddings
- Trust numbers used on site: 4.9 Google rating, 50+ weddings. Do NOT re-add
  "100% happy couples", "76 reviews" next to "50+ weddings", or a Clutch badge
  (removed as credibility problems).
- Old brand name "Varmala Frames" must not appear anywhere.
- Logo (Nov 2026 rebrand): olive "US" monogram + "THE UNPOSED STORY" + "Wedding Photography &
  Cinematic Films" (spelling now correct). Source 2000px on cream. Files in assets/img: logo.png
  (olive, full), logo-cream.png (footer/PDF), logo-header(.png|-cream.png) (monogram + name),
  logo-emblem.png, favicons (olive square, cream monogram). The old maroon/gold logo is retired.

## Packages (late Dec 2026, owner switched to these names/prices; all shown publicly)
| Tier | Price | Shown on site as |
|---|---|---|
| Essential (6 h, candid + trad photo) | ₹35,000 | "Starting from ₹35,000" |
| Classic (8 h, + videographer, highlights reel) | ₹90,000 | "Starting from ₹90,000" |
| Signature, Most loved (10 h, 2 cinematographers, film, drone, 30-page album) | ₹1,50,000 | "Starting from ₹1,50,000" |
| Complete Story (12–14 h, pre-wedding shoot, 40-page album) | on request | "Price On request" (no price in schema) |
| Pre-wedding shoot | from ₹15,000 photo / ₹35,000 with film | |
- Priced per function day. No travel charge in Mumbai/Thane/Navi Mumbai; outstation travel + stay paid by the client.
- Old names Silver/Gold/Platinum (₹69k/₹1.39L/₹1.89L) are retired; quote/app.js keeps them only as PRESETS aliases for old quotes.
- **Base: Mumbai** (owner's final choice; do NOT write "based in Kharghar"). Kharghar appears only as a covered area. No street address anywhere. Landing page `/wedding-photographer-navi-mumbai/`
  (built in build_pages.py, NM_FAQ; linked from footer Services). Do not clone it for other suburbs.
- Intimate weddings (Dec 2026): `/intimate-wedding-photographer-mumbai/` (build_pages.py IN_FAQ/in_main), 5th homepage service card
  (`.svc-wide`), Packages section "Intimate weddings & small celebrations", FAQ question. Uses Essential ₹35,000 as the
  starting point: never publish a separate cheaper intimate price.
  ONLY this page has its own editorial layout (owner's choice; `.im-*` classes in site.css: hero with polaroid + badge on
  desktop only, icon strip, approach cards, sand pricing band, FAQ + chat card, review band). All other pages keep the normal design. Photos: Akshata & Chaitanya
  (`assets/img/akshata-chaitanya-*`): hero + gallery on the intimate page, 3 in the homepage gallery, intimate service card.
- **The repo is PUBLIC: never put the owner's internal costs, crew rates or margins in any file here.** Real costs live
  only in the private Google Sheet "Price list" (Code.gs/app.js keep generic sample costs).
- Old prices (₹55k / ₹85k / ₹1.35L, pre-wedding ₹12k) are retired.

## Design decisions
- Direction: **Editorial Luxury** — ivory `#F7F2EA` body, ink `#1E1A17`,
  brass `#A88B4A`, brand olive `#3D4724` (from the Nov 2026 logo) for buttons, footer, CTA band,
  builder top bar and PDF bands. (Was maroon `#8B1230` + gold before the rebrand.)
- Fonts: Cinzel (brand), Cormorant Garamond (headings), Manrope (body).
- Header is ivory with the olive logo exactly as designed.
- Mobile kept deliberately calm: single hero photo (no badge/inset), sticky
  bottom bar Call | WhatsApp | Check date, swipeable packages, 44px+ tap targets.
- Removed from old site: COCO AI widget (asked visitors for API keys),
  admin-panel "Portfolio Updates" gallery, base64-embedded images.

## Files
- `index.html` — homepage (SEO/AEO/GEO: H1 "Candid Wedding Photographer in Mumbai",
  "At a glance" answer block, FAQ mirrored in FAQPage schema, LocalBusiness +
  Person schema, Open Graph tags)
- `assets/site.css`, `assets/site.js` — design system + behaviour (no frameworks)
- `assets/img/*.webp` — portfolio (each has full + `-sm` size); `logo-header.png`,
  `logo.png`, `sandip.jpg`, favicons
- `robots.txt`, `sitemap.xml`, `.nojekyll`
- `docs/google-apps-script/Code.gs` — copy of the Enquiries sheet script

## Enquiry system (working, tested by owner Nov 2026)
1. Form submit opens WhatsApp to +91 70452 78377 with all details pre-typed
   (couple taps Send). Ref ID format `TUS-xxxxxx`.
2. Same data POSTed (no-cors, keepalive) to the Apps Script web app →
   new row in **Enquiries** sheet (Status: New/Contacted/Call booked/Quote sent/
   Booked/Lost) + instant email to weddings.theunposedstory@gmail.com with a
   "Reply on WhatsApp" button.
- Web app URL is `SCRIPT_URL` in `assets/site.js`. Sheet + script are owned by
  weddings.theunposedstory@gmail.com. To change the script: edit in Apps Script,
  then Deploy → Manage deployments → New version (URL stays the same).
- Hidden honeypot field `website` blocks bots (site + script both check it).

## Quotation builder (`/quote/`, added Nov 2026)
- Private PIN page: https://theunposedstory.github.io/portfolio/quote/ (noindex + robots Disallow).
  Try with sample data: `/quote/?demo=1` (nothing saved).
- Files: `quote/index.html`, `quote/app.css`, `quote/app.js`, `quote/vendor/html2pdf.bundle.min.js` (MIT, v0.10.1, self-hosted).
- Every download/share first opens the real PDF in a preview (rendered with `quote/vendor/pdfjs/`, pdf.js 3.11.174 legacy build, Apache-2.0); Download / Share on WhatsApp are tapped from there.
- Backend = same Apps Script (`docs/google-apps-script/Code.gs`): actions login, bootstrap, saveQuote,
  getQuote, setStatus, changePin, addPayment, voidPayment. PIN is hashed in Script Properties
  (first PIN entered becomes the PIN; `resetQuotePin()` in the editor clears it). 6-hour session tokens.
- Sheet tabs: Quotations (Q-YYYY-NNN), Payments (receipts R-YYYY-NNN, cancelled = "Void", never deleted),
  Price list (client price + private internal cost per package/add-on; yellow = sample estimates).
- Quote PDF follows the owner's template (cover band, prepared-for, event schedule, team scope,
  deliverables, itemised investment, payment schedule, T&C, signatures). No GST (owner not registered).
- Payment plans: 30/50/20 (default) and 50/50. First payment auto-sets quote Accepted + enquiry Booked.
- Private profit view: costs from Price list + extra costs; target margin 35% (TARGET_MARGIN in app.js).
- Service areas (from owner's template): Mumbai, Thane, Navi Mumbai, Pune, pan-India, destination.

## Website gallery uploads (added Nov 2026)
- Private **Gallery** tab in the quote builder (`/quote/#gallery`, same PIN). Choose section
  (wedding / prewedding / haldi / bridal) + description, upload up to 20 photos; resized in the
  browser to max 2000px JPEG before upload.
- Backend (`Code.gs`): actions galleryList, uploadImage, updateImage, deleteImage (PIN token);
  public `GET ?action=gallery` returns visible items. Files saved in the owner's Drive folder
  "The Unposed Story – Website Gallery" (shared "anyone with link → view"); rows in the **Gallery** sheet tab.
  Delete = Drive bin (30 days). Run `setupGallery()` once after deploying (grants Drive scope).
- Website (`assets/site.js`): fetches the gallery list (cached in localStorage `tus_gal`), adds uploads
  first in each tab via `https://lh3.googleusercontent.com/d/<fileId>=w<size>`; filter tabs + lightbox
  work for built-in and uploaded photos. Built-in photos in `index.html` stay as the SEO baseline.

## Service pages (added Nov 2026)
- `/wedding-photography/`, `/pre-wedding-shoot/`, `/cinematic-wedding-films/`, `/haldi-bridal-photography/`.
- Generated by `python3 docs/tools/build_service_pages.py` (copies header/footer/fab/mbar/steps from
  `index.html`, rewrites paths one folder deep). Edit copy/FAQs in that script and re-run; re-run after
  any header/footer change on the homepage. Schema per page: Service + BreadcrumbList + FAQPage.
- Each page's `.gallery[data-only]` shows built-in photos of its section(s) + uploads for those sections.
- Homepage service cards and footer "Services" link to these pages; all are in `sitemap.xml`.

## Standalone pages (added Nov 2026)
- `/about-sandip-lade/` (founder story, Person + AboutPage schema), `/wedding-photography-packages/` (OfferCatalog),
  `/wedding-photography-portfolio/` (CollectionPage + ImageGallery), `/reviews/` (no Review schema: self-reviews are not
  eligible), `/frequently-asked-questions/` (grouped FAQPage), `/contact/` (ContactPage + enquiry form).
- Generated by `python3 docs/tools/build_pages.py` (imports header/footer etc. from build_service_pages.py). Copy and FAQs
  live in that script; only facts already on the site are used. Header nav/drawer/footer now link to these pages.
- Every page: unique title (≤60) + description (≤160), canonical, OG + X tags, JSON-LD. Service pages have a founder box.
- Owner rule: never write "Varmala Frames" (old name) anywhere — not in copy, schema or alternateName. (The word "varmala"
  for the garland ritual in photo names/alt text is fine.) No hidden/invisible keyword text.
- Essential is 6 hours, so never say "₹35,000 per day".
- Owner-confirmed facts (Nov 2026): Sandip personally shoots EVERY wedding and pre-wedding; delivery of photos, films
  and albums within 2 months max; payment 30/50/20 (default) or 50/50; pre-wedding shoots from ₹15,000 / ₹35,000 with film (or included in
  Platinum); Gold team = 2 photographers + 2 cinematographers.
- Build order now: build_service_pages.py → build_pages.py → stamp_assets.py → build_sitemap.py.

## Blog (added Nov 2026)
- Public: `/blog/` (listing), `/blog/<slug>/` (posts), `/blog/sitemap.xml`, `/blog/feed.xml` (RSS). Root `sitemap.xml`
  is a PLAIN list of all pages + blog posts (Google couldn't read the index version), built by build_sitemap.py,
  which also writes `sitemap-pages.xml`. New posts appear in `blog/sitemap.xml` at once and in `sitemap.xml` on the next build.
  All three are listed in robots.txt.
- Written in the private builder: **Blog** tab (`/quote/#blog`, same PIN). Files: `quote/blog.js` (editor, paste
  clean-up, live SEO checklist/score, Google preview, page renderer), `quote/blog-chrome.js` (header/footer with
  `{{R}}` root prefix — GENERATED by build_service_pages.py, stamped by stamp_assets.py).
- Publish flow: builder renders finished static HTML → Apps Script `blogPublish` commits it to GitHub
  (`theunposedstory/portfolio`, main) via the Git Data API using a fine-grained token (Contents R/W, this repo only)
  in Script Property `GITHUB_TOKEN` → Cloudflare redeploys (~1 min) → IndexNow ping (key file
  `9f285e4e9c18895cff6314f099e69e13.txt` at root). Photos: resized in browser (1600 + 800 `-sm`, WebP) and committed
  to `assets/blog/`. Drafts in the **Blog** sheet tab (JSON chunked over Data 1–4). Allowed paths are whitelisted
  in Code.gs (`BLOG_PATH_OK`). Changing a live post's slug leaves a redirect stub at the old address.
- Post <title> always ends "| The Unposed Story" (blog.js seoTitle() adds it to custom SEO titles; keep the custom part ≤41 chars).
  Card images and the author photo carry alt text.
- Post page SEO: title/meta/canonical/OG article tags, BlogPosting + BreadcrumbList (+ FAQPage) JSON-LD, "In short"
  answer box, auto table of contents from H2s, author box (Sandip, `assets/img/sandip-avatar.webp`), related posts, CTA.
- **Because Apps Script commits to `main`, always `git pull` before committing locally.** After a header/footer
  change: build_service_pages.py → stamp_assets.py, push, then Blog tab → "Rebuild all live posts".
- Sitemap lastmod is honest: build_sitemap.py stores a content hash per page in `docs/tools/lastmod.json` and only moves
  a page's date when its content really changes (commit that file). Blog post dates come from the post's modified date.
  Google ignores IndexNow and the Indexing API is only for jobs/livestreams: rely on sitemaps + internal links.
- Auto-rebuild: `.github/workflows/blog-rebuild.yml` runs the full build order whenever blog/** changes on main (dashboard
  publish) and commits the result, so new posts reach sitemap.xml and the journal links within a few minutes.
- Slug moves: `_redirects` (Cloudflare static assets) holds real 301s. The pre-wedding post moved to
  /blog/best-pre-wedding-shoot-locations-in-mumbai/ (old truncated slug 301s; a redirect stub stays at the old path).
- Cost guide /blog/wedding-photography-cost-in-mumbai-and-navi-mumbai/ was published from the repo (rendered with blog.js),
  NOT via the dashboard: the owner must add it to the Blog sheet with the same slug (and change the pre-wedding post's
  slug there) or the next dashboard publish rebuilds blog/index, blog/sitemap and feed without it.
- Maharashtrian wedding guide /blog/maharashtrian-wedding-photography-mumbai/ (Dec 2026) was also published from the repo.
- Also from the repo (29 Dec 2026): /blog/candid-vs-traditional-wedding-photography/ and /blog/intimate-wedding-photography-cost-mumbai/
  (owner must click "Sync posts from website" once). The intimate page has its own journal block (intimate/candid/cost posts).
  `_redirects` also 301s the guessed /blog/maharashtrian-wedding-photography-guide/ to the real post.
- Blog tab has **"Sync posts from website"** (quote/blog.js syncFromSite): imports live posts missing from the Blog sheet
  (reads the rendered page back into a draft, then publishes it from the dashboard) and moves posts whose old address now
  redirects to the new slug. Owner clicks it once after any repo-side post; second run is a no-op.
- Empty blog listing is `noindex` until the first post is published.
- Internal links to posts: `docs/tools/blog_links.py` reads published posts from blog/*/index.html and writes a
  "From the journal" block on the homepage (between <!--JOURNAL-START/END--> markers), on each service page (most
  relevant posts first) and on Packages. It runs inside build_service_pages.py / build_pages.py — so after the owner
  publishes new posts, git pull and re-run the build order to link them (posts otherwise only get links from /blog/).

## Instagram reels (Dec 2026)
- "Watch our reels" section on the homepage (between <!--REELS-START/END-->, after the portfolio) and the intimate page.
  Links live in `docs/tools/reels.py` REELS (newest first, first 3 shown + Follow card); build_service_pages.py / build_pages.py
  write them. Reels play in Instagram's own embed iframe (`/reel/<id>/embed/`, lazy-loaded); CSP frame-src allows
  https://www.instagram.com. Automatic sync would need the Instagram Graph API (Business account + token): not set up.
- Dashboard **Reels** tab (`/quote/#reels`, quote/reels.js): owner pastes reel links, reorders, "Publish to website" commits
  `blog/reels/index.html` (noindex redirect page holding the list as JSON `#reels-data`) via the existing blogCommit action,
  so no Apps Script change was needed. Reels are cropped to the video only (`.reel-frame`: iframe shifted up 55px to hide
  Instagram's profile bar; likes/comments cut off); landscape reels have `wide:true` (dashboard tick-box) and sit 16:9 on a dark card.
- Speed: reel iframes use `data-src` and site.js loads each only when it is ~200px from the screen. site.js also runs the
  gallery/reviews Apps Script fetches after page load when idle, and skips them while the local cache is fresh (20 min / 6 h). That push runs blog-rebuild.yml; reels.py `current()` reads the file (REELS is the fallback).

## Live Google reviews (Dec 2026)
- FREE route (owner's choice): sheet tab "Google Reviews" (Date | Name | Stars | Review | Show Yes/No; H1 rating, H2 count),
  created by `setupReviewsSheet()`. Owner copies each new review in; `publicReviews_()` serves newest 9 (10-min cache),
  merged with the optional paid Places API data below if ever configured.
- Code.gs `refreshReviews()` reads the Business Profile via Places API (New) every 6 h (trigger made by `setupReviews()`),
  stores rating, count and up to 5 reviews in Script Property REVIEWS_JSON; public `GET ?action=reviews` serves it.
  Needs Script Properties PLACES_API_KEY + PLACE_ID (owner adds them; never in the repo).
- site.js renders them into `.rv-track` (homepage) / `.rv-grid` (Reviews page), updates the rating + count, caches in
  localStorage `tus_rv` (6 h) and hides the static review cards only when live ones arrive (static stay as fallback/SEO).
  Review text is escaped. No Review/AggregateRating schema (self-serving reviews aren't eligible).

## Speed, accessibility & AI files (Nov 2026)
- PageSpeed (live): desktop 100/97/100/100, mobile 88 before tuning; local Lighthouse after tuning:
  mobile perf 97–99, accessibility 100, SEO 100. Hero has a 720w variant + preload with imagesrcset.
- Gallery photos open via an injected `<button class="g-open">` (no role=button on <figure>).
- Contrast: --muted #675D53, --gold-d #6B5626 (AA on ivory/sand). Footer headings are h3.ftr-h.
- `llms.txt` at the site root folder: plain-language business summary for AI assistants. Keep facts in
  sync with prices/services. (Now served at the domain root on workers.dev.)

## Security (Dec 2026)
- `_headers` sets a Content-Security-Policy on every page (scripts/data only from self + Google Apps Script +
  lh3 images + Google Fonts), X-Frame-Options DENY / frame-ancestors 'none', HSTS and Permissions-Policy.
  Tested: site pages, enquiry form, quote PDF preview (pdf.js worker) and blog preview all work with 0 violations.
  **If you add any new external script/API/embed (YouTube, analytics…), add its host to the CSP or it will be blocked.**
- Contact page has a Google Maps embed of the service area (Mumbai, query only — never the owner's home address);
  CSP frame-src allows maps.google.com + www.google.com for it. Swap to the Business Profile place link once verified.
- All user-supplied text (enquiries, gallery alt text, blog content) is escaped/sanitised before rendering.
- Secrets live only in Apps Script Script Properties (PIN hash, GITHUB_TOKEN). Never commit secrets; the repo is public.
- robots.txt explicitly allows AI crawlers. When moving to an own domain on Cloudflare, turn OFF "Block AI bots",
  "Managed robots.txt" and Bot Fight Mode (new zones block AI crawlers by default).

## Hosting / deploy
- **Live address (Nov 2026): https://portfolio.theunposedstory.workers.dev/** — Cloudflare Worker
  (static assets) connected to GitHub `theunposedstory/portfolio`, branch `main`; every push redeploys.
- `_headers`: 1-year cache for /assets/* and /quote/vendor/*, noindex for /quote/*. `.assetsignore`
  keeps CLAUDE.md, docs/ and *.py off the website. **When replacing an image, use a new file name.**
- CSS/JS cache-busting: run `python3 docs/tools/stamp_assets.py` after editing site.css/site.js or
  quote app.css/app.js (adds ?v=<hash> in every page).
- Old GitHub Pages address (theunposedstory.github.io/portfolio) still builds from the same repo; every
  page has a tiny script that forwards visitors to the same path on workers.dev, and all canonicals
  point to workers.dev.
- Build order after content changes: build_service_pages.py → build_pages.py → stamp_assets.py → build_sitemap.py (git pull first: the Blog tab commits too).
- Search Console: verification file google2df9b6543f22f71c.html at the root (works for any property
  of the same Google account). Previous (pre-redesign) site: commit `9a93f4f`.
- Moving to an own domain later: replace `https://portfolio.theunposedstory.workers.dev/` everywhere
  (same files as this move: pages, generators, llms.txt, robots.txt, sitemap, quote/app.js BRAND.web)
  and update the forwarding script.

## Not done yet (agreed next steps)
1. Multi-page build: service pages DONE (Nov 2026). Still to do: location pages
   (Thane, Navi Mumbai, Pune), and optionally Packages / About / FAQ pages. Needs from
   owner: service areas, delivery timelines, booking advance %, reviewer names
   + Google Business Profile link.
2. Google Search Console + sitemap submission; add site link to Google Business Profile.
3. Corrected logo ("Films").
4. Optional: fully automatic WhatsApp alerts need WhatsApp Business API
   (AiSensy/WATI/Meta) via server-side script — the `whatsaapp-api` repo is a
   browser-only bulk tool and must not be used from the public site.
