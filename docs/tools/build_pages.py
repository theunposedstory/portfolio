#!/usr/bin/env python3
"""Build the standalone pages: About Sandip, Packages, Portfolio, Reviews, FAQ, Contact.

Run from the repo root:  python3 docs/tools/build_pages.py
Uses the header/footer/gallery/packages/reviews/enquiry form from index.html (via build_service_pages.py),
so re-run after changing the homepage. Each page gets its own title, description, canonical,
Open Graph + X tags and JSON-LD. Only facts that are on the live site are used here.
Build order: build_service_pages.py -> build_pages.py -> stamp_assets.py -> build_sitemap.py
"""
import json, re, sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import blog_links
import reels
from build_service_pages import (ROOT, BASE, home, cut, up, esc, wa, HEADER, FOOTER, FAB, MBAR, STEPS, FIG_HTML,
                                 PAGES as SERVICES)

FONTS = 'https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,400;0,500;1,400;1,500&family=Manrope:wght@400;500;600;700&display=swap'
PERSON_ID, BIZ_ID = BASE + '#sandip', BASE + '#business'
IG = 'https://www.instagram.com/theunposedstory/'
FB = 'https://www.facebook.com/profile.php?id=61588514683167'
GBP = 'https://share.google/cvQrrWLizStUaVHD7'   # Google Business Profile (share link)
GREVIEW = 'https://g.page/r/CQnMU70DTcOYEBM/review'   # opens the 'write a review' box
WA_MSG = wa("Hello Sandip, I'd like to check availability with The Unposed Story.")


def ld(o): return '<script type="application/ld+json">' + json.dumps(o, ensure_ascii=False).replace('</', '<\\/') + '</script>'
def crumbs_ld(url, name): return {'@type': 'BreadcrumbList', 'itemListElement': [
    {'@type': 'ListItem', 'position': 1, 'name': 'Home', 'item': BASE}, {'@type': 'ListItem', 'position': 2, 'name': name, 'item': url}]}
def faq_ld(qs): return {'@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': re.sub('<[^>]+>', '', a)}} for q, a in qs]}
def faq_html(qs, open_first=True): return ''.join(f'<details{" open" if i == 0 and open_first else ""}><summary>{esc(q)}</summary><p>{a}</p></details>' for i, (q, a) in enumerate(qs))
def hero(eyebrow, display, lead, img, w, h, alt, ctas=''):
    return f'''<section class="hero">
  <div class="wrap hero-grid">
    <div>
      <h1><span class="eyebrow">{esc(eyebrow)}</span><span class="display">{display}</span></h1>
      <p class="lead">{lead}</p>
      <div class="cta-row">{ctas or f'<a class="btn btn-dark" href="{WA_MSG}" target="_blank" rel="noopener">Check your date</a><a class="btn btn-line" href="../wedding-photography-portfolio/">See our work</a>'}</div>
    </div>
    <div class="hero-art"><div class="arch"><img src="../assets/img/{img}.webp" srcset="../assets/img/{img}-sm.webp 426w, ../assets/img/{img}.webp {w}w" sizes="(max-width:720px) 100vw, 520px" width="{w}" height="{h}" alt="{esc(alt)}" fetchpriority="high"></div></div>
  </div>
</section>'''
def glance(answer, items):
    return f'''<section class="glance" aria-label="At a glance">
  <div class="wrap">
    <p>{answer}</p>
    <dl>{''.join(f'<div><dt>{esc(k)}</dt><dd>{esc(v)}</dd></div>' for k, v in items)}</dl>
  </div>
</section>'''
def sec_head(eyebrow, h2, hid, extra=''):
    return f'<div class="sec-head"><div><span class="eyebrow">{esc(eyebrow)}</span><h2 class="h2" id="{hid}">{h2}</h2>{extra}</div></div>'

# shared blocks from the homepage
ENQUIRY = cut('<section class="sec cta" id="enquire"', '</section>')
ENQUIRY = re.sub(r'(src|href)="assets/', r'\1="../assets/', ENQUIRY)
PKG_GRID = re.sub(r'(src|href)="assets/', r'\1="../assets/', cut('<div class="pk-grid">', '<p class="pk-note">') ) + \
    re.search(r'<p class="pk-note">.*?</p>', home, re.S).group(0)
REVIEWS = re.findall(r'<figure class="rv-card">.*?</figure>', home, re.S)
PKG_SCRIPT = "<script>document.querySelectorAll('[data-pkg]').forEach(function(a){a.addEventListener('click',function(){var s=document.getElementById('f-pkg');if(s)s.value=a.dataset.pkg;});});</script>"
CTA_SHORT = f'''<section class="sec cta" id="enquire" aria-labelledby="cta-h">
  <div class="wrap cta-grid">
    <div>
      <span class="eyebrow">Reserve your date</span>
      <h2 class="h2" id="cta-h">Let’s begin <em>your story.</em></h2>
      <p class="lead" style="margin-top:18px">Share your date and city. We’ll confirm availability within 24 hours and send a detailed quotation.</p>
    </div>
    <div class="contact-list">
      <a href="{WA_MSG}" target="_blank" rel="noopener"><span><small>WhatsApp · fastest reply</small><b>+91 70452 78377</b></span></a>
      <a href="tel:+917045278377"><span><small>Call Sandip</small><b>+91 70452 78377</b></span></a>
      <a href="../contact/"><span><small>Prefer a form?</small><b>Send an enquiry →</b></span></a>
    </div>
  </div>
</section>'''


def shell(slug, title, desc, og_title, og_desc, img, img_alt, crumb, main, graph, og_type='website', extra_js=''):
    url = BASE + slug + '/'
    graph = graph + [crumbs_ld(url, crumb)]
    header = HEADER.replace(f'href="../{slug}/"', f'href="../{slug}/" aria-current="page"')
    return f'''<!doctype html>
<html lang="en-IN">
<head>
<meta charset="utf-8">
<script>if(location.hostname==='theunposedstory.github.io'){{location.replace('https://portfolio.theunposedstory.workers.dev'+location.pathname.replace(/^\\/portfolio/,'')+location.search+location.hash)}}</script>
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{url}">
<meta name="robots" content="index, follow, max-image-preview:large, max-snippet:-1">
<meta name="theme-color" content="#3D4724">
<meta name="author" content="Sandip Lade">
<meta property="og:type" content="{og_type}"><meta property="og:site_name" content="The Unposed Story"><meta property="og:locale" content="en_IN">
<meta property="og:title" content="{esc(og_title)}"><meta property="og:description" content="{esc(og_desc)}">
<meta property="og:url" content="{url}"><meta property="og:image" content="{BASE}assets/img/{img}"><meta property="og:image:alt" content="{esc(img_alt)}">
<meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{esc(title)}"><meta name="twitter:description" content="{esc(desc)}"><meta name="twitter:image" content="{BASE}assets/img/{img}">
<link rel="icon" href="/favicon.ico" sizes="any"><link rel="icon" href="../assets/img/favicon-192.png" sizes="192x192" type="image/png"><link rel="icon" href="../assets/img/favicon-48.png" sizes="48x48" type="image/png"><link rel="apple-touch-icon" href="../assets/img/apple-touch-icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="preload" as="style" href="{FONTS}" onload="this.onload=null;this.rel='stylesheet'"><noscript><link rel="stylesheet" href="{FONTS}"></noscript>
<link rel="stylesheet" href="../assets/site.css">
<script>document.documentElement.classList.add('js')</script>
{ld({'@context': 'https://schema.org', '@graph': graph})}
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
{header}

<main id="main">
<nav class="crumbs wrap" aria-label="Breadcrumb"><a href="../">Home</a> <span>/</span> <span aria-current="page">{esc(crumb)}</span></nav>
{main}
</main>

{FOOTER}

{FAB}
{MBAR}
<script>document.getElementById('yr').textContent=new Date().getFullYear();</script>
{extra_js}<script src="../assets/site.js" defer></script>
</body>
</html>
'''

PERSON = {'@type': 'Person', '@id': PERSON_ID, 'name': 'Sandip Lade', 'url': BASE + 'about-sandip-lade/',
          'image': BASE + 'assets/img/sandip.jpg', 'jobTitle': 'Founder & Lead Wedding Photographer',
          'description': 'Sandip Lade is the founder and lead photographer of The Unposed Story, a wedding photography and cinematic films studio based in Mumbai, focused on candid photography, real emotions and natural storytelling.',
          'worksFor': {'@id': BIZ_ID}, 'homeLocation': {'@type': 'Place', 'name': 'Mumbai, Maharashtra, India'},
          'knowsAbout': ['Wedding photography', 'Candid photography', 'Cinematic wedding films', 'Pre-wedding photography', 'Indian wedding traditions'],
          'sameAs': [IG]}
BIZ_REF = {'@type': 'LocalBusiness', '@id': BIZ_ID, 'name': 'The Unposed Story', 'url': BASE, 'telephone': '+91-70452-78377',
           'email': 'weddings.theunposedstory@gmail.com', 'founder': {'@id': PERSON_ID}, 'sameAs': [IG, FB, GBP], 'hasMap': GBP,
           'address': {'@type': 'PostalAddress', 'addressLocality': 'Mumbai', 'addressRegion': 'Maharashtra', 'addressCountry': 'IN'}}

# ---------------------------------------------------------------- About Sandip
ABOUT_FAQ = [
    ('Who is Sandip Lade?', 'Sandip Lade is the founder and lead photographer of The Unposed Story, a candid wedding photography and cinematic films studio based in Mumbai. He photographs weddings across Mumbai, Thane, Navi Mumbai and Pune, and travels for destination weddings.'),
    ('Why did Sandip Lade start wedding photography?', 'It began with his parents’ wedding photographs. Many important moments were missing or blurry, and the emotions of the day had never been captured. That made him want to photograph weddings with the care those memories deserve.'),
    ('What does the name The Unposed Story mean?', 'It reflects what Sandip believes: the most beautiful wedding moments are often the ones nobody plans. A father’s tears, a quiet glance between the couple, friends laughing between ceremonies. These moments need someone who notices them, not someone who directs them.'),
    ('Does Sandip personally photograph every wedding?', 'Yes. Sandip personally shoots every wedding and every pre-wedding shoot, with his team alongside him depending on the collection you choose.'),
    ('Does Sandip shoot candid or traditional photography?', 'Both. The style is candid and emotion-led, and every collection also includes traditional coverage of the rituals, the stage and family group photos, so nothing important is missed.'),
    ('How does Sandip work with camera-shy couples?', 'With gentle direction only when it helps, and never manufactured emotions. He gets to know the couple and their families beforehand so they can enjoy their celebration instead of worrying about the camera.'),
]
about_main = hero('The story of Sandip Lade · Founder',
    'I photograph the moments <em>people never want to forget.</em>',
    'I’m Sandip Lade, founder and lead photographer of The Unposed Story in Mumbai. This is why I do what I do, and how I photograph your wedding.',
    'sandip', 1024, 1536, 'Sandip Lade, founder and lead photographer of The Unposed Story',
    f'<a class="btn btn-dark" href="{WA_MSG}" target="_blank" rel="noopener">Talk to Sandip</a><a class="btn btn-line" href="../wedding-photography-portfolio/">See my work</a>') + '\n' + \
    glance('Sandip Lade is the founder and lead photographer of The Unposed Story, a candid wedding photography and cinematic films studio in Mumbai. His work focuses on real emotions, natural moments and timeless storytelling.',
           [('Based in', 'Mumbai, Maharashtra'), ('Speciality', 'Candid wedding photography & cinematic films'),
            ('Experience', '50+ weddings, each shot personally'), ('Covers', 'Mumbai, Thane, Navi Mumbai, Pune & destination weddings')]) + '''
<section class="sec" aria-labelledby="story-h">
  <div class="post-body" style="padding-top:0">
    <div class="prose">
      <h2 id="story-h">The story behind the lens</h2>
      <p>My journey into wedding photography began with something deeply personal.</p>
      <p>I remember watching my parents look through their wedding photographs. These were meant to be some of the most precious memories of their lives, but many moments were missing. Some photographs were blurry, important emotions had never been captured, and the day had not been treated with the care those memories deserved.</p>
      <p>That stayed with me. I began to understand that wedding photography is not simply about having a camera in the right place at the right time. It is about recognising the importance of a moment before it disappears.</p>
      <blockquote>A wedding happens once. The people, the emotions and the atmosphere can never be recreated in exactly the same way.</blockquote>
      <h2>Why I created The Unposed Story</h2>
      <p>I wanted a name that says what I truly believe: the most beautiful wedding moments are often the ones nobody plans.</p>
      <p>A father’s eyes filling with tears when he sees his daughter as a bride. A groom quietly looking at the person he is about to marry. Friends laughing between ceremonies. A mother holding her daughter’s hand a little longer than usual. These moments don’t need direction. They need someone who notices them.</p>
      <h2>How I work with couples</h2>
      <p>I don’t treat a wedding as another date on a calendar. I take time to understand the couple, their families, their traditions and the moments that matter most to them.</p>
      <p>On the day, I like to understand the surroundings, observe the people and get familiar with the rhythm of the celebration. I want you to enjoy your wedding, not worry about the camera, while I look for the moments that tell your story. I use gentle direction when it helps, but I never manufacture emotions.</p>
      <h2>What I look for behind the camera</h2>
      <p>I look beyond the main ceremony: parents sitting quietly before the rituals begin, the bride adjusting her jewellery, the groom sharing a nervous smile with his friends, and the laughter, chaos and traditions that make every family different.</p>
      <p>Sometimes the most meaningful photograph isn’t the grandest portrait. It’s a small moment that nobody else noticed.</p>
      <h2>My dream</h2>
      <p>I want to build The Unposed Story into a respected wedding storytelling studio, in India and beyond: beautiful destination weddings, a talented team of photographers and filmmakers, and cinematic wedding films that families revisit for generations.</p>
      <p>But growth, for me, is not only about the number of weddings we photograph. It’s about the feeling people have when they open their wedding album years later. If they can look at a photograph and remember exactly how that moment felt, I’ve done something meaningful.</p>
      <h2>A personal promise</h2>
      <p>I want every couple to feel that their wedding mattered to the person behind the camera, because it does. I don’t want to simply give you photographs of how your wedding looked. I want to preserve the way it felt.</p>
      <p class="sign"><b>Sandip Lade</b><br>Founder &amp; Lead Photographer, The Unposed Story<br><em>Real moments. Infinite memories.</em></p>
    </div>
  </div>
</section>

<section class="sec" aria-labelledby="svc-h" style="padding-top:0">
  <div class="wrap">
    ''' + sec_head('What I photograph', 'Ways I can <em>tell your story</em>', 'svc-h') + '''
    <div class="rel">''' + ''.join(f'<a class="rel-card" href="../{p["slug"]}/"><b>{esc(p["nav"])}</b><span>{esc(p["eyebrow"])}</span></a>' for p in SERVICES) + '''</div>
  </div>
</section>

<section class="sec faq" aria-labelledby="faq-h">
  <div class="wrap faq-grid">
    <div><span class="eyebrow">About Sandip</span><h2 class="h2" id="faq-h">Questions <em>about me</em></h2>
      <p class="lead" style="margin-top:18px">Anything else? WhatsApp me directly. I reply within 24 hours.</p></div>
    <div>''' + faq_html(ABOUT_FAQ) + '''</div>
  </div>
</section>
''' + CTA_SHORT
about_graph = [{'@type': 'AboutPage', '@id': BASE + 'about-sandip-lade/#page', 'url': BASE + 'about-sandip-lade/', 'name': 'About Sandip Lade',
                'mainEntity': {'@id': PERSON_ID}, 'about': {'@id': BIZ_ID}, 'inLanguage': 'en-IN'},
               PERSON, BIZ_REF, faq_ld(ABOUT_FAQ)]

# ---------------------------------------------------------------- Packages
PKG_FAQ = [
    ('What is the wedding photographer price in Mumbai?', 'With The Unposed Story, wedding photographer prices in Mumbai start at ₹35,000 with the Essential collection: 6 hours of coverage, one candid and one traditional photographer, 150–200 edited photos and an online gallery. Classic starts at ₹90,000 and Signature at ₹1,50,000; Complete Story is priced on request; your final quote depends on your dates, hours and venue.'),
    ('What is the difference between Classic, Signature and Complete Story?', 'Classic (8 hours) adds a videographer and a highlights reel. Signature (10 hours) is our most-loved collection with two cinematographers, a cinematic wedding film, drone coverage and a 30-page premium album. Complete Story (12–14 hours) is the full celebration, with a cinematic film, a pre-wedding shoot and a 40-page luxury album.'),
    ('Can we customise a wedding package?', 'Yes. Every quote is tailored to your functions, dates, hours and venue, and you can add drone coverage, Instagram reels, extra albums, a makeup artist, costume styling or an extra location.'),
    ('Are travel and accommodation included?', 'There is no travel charge for weddings in Mumbai, Thane and Navi Mumbai. For weddings elsewhere, travel and stay are paid by the couple and listed clearly in your quotation.'),
    ('How do we confirm our wedding date?', 'WhatsApp +91 70452 78377 with your date and city. We confirm availability within 24 hours and send a detailed quotation; your date is reserved once the booking advance is received.'),
    ('What are the payment terms?', 'You can pay 30% to book, 50% before the wedding and 20% on delivery, or 50% to book and 50% on the wedding day. Your date is reserved once the booking advance is received.'),
    ('How long does delivery take?', 'Final edited photos, films and albums are delivered within 2 months at the most.'),
]
pkg_main = hero('Wedding Photography Packages in Mumbai', 'Collections designed <em>around your story.</em>',
    'Every wedding is different. Some are intimate, others bring together several days of traditions, family and celebration. Our collections balance candid photography, traditional coverage and cinematic films, and every quote is tailored to your day.',
    'royal-couple-portrait', 733, 1100, 'Bride and groom portrait in a royal palace-style set',
    '<a class="btn btn-dark" href="#collections">Compare collections</a><a class="btn btn-line" href="#enquire">Check your date</a>') + '\n' + \
    glance('Wedding collections by The Unposed Story start at <b>₹35,000</b> (Essential, 6 hours) and include professional editing and an online gallery. Classic, Signature and Complete Story add video, cinematic films, drone coverage and premium albums.',
           [('Starting at', '₹35,000 (Essential, 6 hours)'), ('Coverage', '6 to 14 hours per day'),
            ('Every collection', 'Professional editing + online gallery'), ('Areas', 'Mumbai, Thane, Navi Mumbai, Pune & destination')]) + f'''
<section class="sec" id="collections" aria-labelledby="pk-h">
  <div class="wrap">
    {sec_head('Wedding collections', 'Four collections, <em>one promise</em>', 'pk-h', '<p class="lead">Every collection includes professional editing and online gallery delivery. Your final quote is tailored to your dates, hours and venue.</p>')}
    {PKG_GRID}
  </div>
</section>

<section class="sec" aria-labelledby="int-h" style="padding-top:0">
  <div class="wrap">
    <div class="founder">
      <div>
        <span class="eyebrow">Small celebrations</span>
        <h2 id="int-h">Intimate weddings &amp; small celebrations</h2>
        <p>Planning an intimate wedding, court marriage or small celebration in Mumbai? Our Essential collection from ₹35,000 covers 6 hours of candid photography: real moments, no poses.</p>
        <div class="cta-row"><a class="btn btn-dark" href="{WA_MSG}" target="_blank" rel="noopener">Check your date on WhatsApp</a><a class="link" href="../intimate-wedding-photographer-mumbai/">Intimate wedding photography →</a></div>
      </div>
    </div>
  </div>
</section>

<section class="sec" aria-labelledby="choose-h" style="padding-top:0">
  <div class="wrap">
    {sec_head('Which one is right for you?', 'Choosing your <em>collection</em>', 'choose-h')}
    <div class="incl">
      <div class="incl-card"><h3>Essential</h3><p>An intimate ceremony or a single function, photographed candidly and traditionally in 6 hours.</p></div>
      <div class="incl-card"><h3>Classic</h3><p>You want video too: a videographer and a highlights reel alongside two photographers.</p></div>
      <div class="incl-card"><h3>Signature</h3><p>Our signature experience: a cinematic wedding film, drone coverage and a premium album.</p></div>
      <div class="incl-card"><h3>Complete Story</h3><p>The complete story across a long day, with a pre-wedding shoot and a luxury album.</p></div>
      <div class="incl-card"><h3>Add-ons</h3><p>Drone coverage, Instagram reels, extra albums, makeup artist, costume styling and extra locations.</p></div>
      <div class="incl-card"><h3>Not sure?</h3><p>Tell us your functions and guest count on WhatsApp. Sandip will suggest the right coverage.</p></div>
    </div>
  </div>
</section>

{blog_links.cards('../', blog_links.pick(('choose', 'cost', 'price')), heading='Before you <em>book</em>', hid='read-h')}

<section class="sec process" aria-labelledby="pr-h">
  <div class="wrap">
    {sec_head('How booking works', 'From hello to <em>heirloom</em>', 'pr-h')}
    {STEPS}
  </div>
</section>

<section class="sec faq" aria-labelledby="faq-h">
  <div class="wrap faq-grid">
    <div><span class="eyebrow">Packages &amp; booking</span><h2 class="h2" id="faq-h">Pricing <em>questions</em></h2>
      <p class="lead" style="margin-top:18px">More questions? See all <a class="link" href="../frequently-asked-questions/">FAQs</a>.</p></div>
    <div>{faq_html(PKG_FAQ)}</div>
  </div>
</section>
''' + ENQUIRY
pkg_graph = [{'@type': 'Service', '@id': BASE + 'wedding-photography-packages/#service', 'name': 'Wedding photography and film collections in Mumbai',
              'serviceType': 'Wedding photography', 'provider': {'@id': BIZ_ID}, 'url': BASE + 'wedding-photography-packages/',
              'areaServed': [{'@type': 'City', 'name': n} for n in ['Mumbai', 'Thane', 'Navi Mumbai', 'Pune']],
              'hasOfferCatalog': {'@type': 'OfferCatalog', 'name': 'Wedding collections', 'itemListElement': [
                  {'@type': 'Offer', 'name': 'Essential collection (6 hours)', 'price': '35000', 'priceCurrency': 'INR', 'description': '1 candid + 1 traditional photographer, 150–200 edited photos, online gallery'},
                  {'@type': 'Offer', 'name': 'Classic collection (8 hours)', 'price': '90000', 'priceCurrency': 'INR', 'description': '2 photographers + 1 videographer, 250–300 edited photos, highlights reel'},
                  {'@type': 'Offer', 'name': 'Signature collection (10 hours)', 'price': '150000', 'priceCurrency': 'INR', 'description': '2 photographers + 2 cinematographers, 400–500 edited photos, cinematic film, drone, 30-page album'},
                  {'@type': 'Offer', 'name': 'Complete Story collection (12–14 hours)', 'priceCurrency': 'INR', 'description': '2 photographers + 2 videographers, 600–700 edited photos, cinematic film, pre-wedding shoot, 40-page album'}]}},
             faq_ld(PKG_FAQ)]

# ---------------------------------------------------------------- Portfolio
TABS = cut('<div class="tabs" role="tablist" aria-label="Filter portfolio">', '</div>')
port_imgs = []
for f in FIG_HTML:
    m = re.search(r'data-full="assets/img/([^"]+)"[^>]*alt="([^"]*)"', f) or re.search(r'src="assets/img/([^"]+)"[^>]*alt="([^"]*)"', f)
    if m: port_imgs.append((m.group(1).replace('-sm.webp', '.webp'), m.group(2)))
port_main = f'''<section class="blog-hero">
  <div class="wrap">
    <h1><span class="eyebrow">Wedding Photography Portfolio · Mumbai</span><span class="display">Real weddings, <em>unposed moments.</em></span></h1>
    <p class="lead">Candid weddings, pre-wedding shoots, haldi celebrations and bridal portraits, photographed by Sandip Lade and The Unposed Story across Mumbai, Thane, Navi Mumbai, Pune and beyond.</p>
  </div>
</section>
<section class="sec" id="work" aria-label="Portfolio" style="padding-top:0">
  <div class="wrap">
    <div class="sec-head"><div><span class="eyebrow">Filter by story</span></div>
      {up(TABS)}
    </div>
    <div class="gallery">
{chr(10).join(up(f) for f in FIG_HTML)}
    </div>
  </div>
</section>
<section class="sec" aria-labelledby="inside-h" style="padding-top:0">
  <div class="wrap">
    {sec_head('Inside the portfolio', 'Four kinds of <em>stories</em>', 'inside-h')}
    <div class="incl">
      <div class="incl-card"><h3><a href="../wedding-photography/">Weddings</a></h3><p>Candid moments and complete traditional coverage of every ritual: the varmala, pheras, sindoor and the family around you. Sandip personally photographs every wedding, across Mumbai, Thane, Navi Mumbai, Pune and destination venues.</p></div>
      <div class="incl-card"><h3><a href="../pre-wedding-shoot/">Pre-wedding shoots</a></h3><p>Relaxed sessions at beaches, heritage forts and golden-hour spots around Mumbai, with gentle direction instead of stiff poses. Pre-wedding shoots start from ₹15,000, or are included in Complete Story.</p></div>
      <div class="incl-card"><h3><a href="../haldi-bridal-photography/">Haldi &amp; mehendi</a></h3><p>The colour, the laughter and the teasing: haldi, mehendi and sangeet photographed as they happen, along with the elders, cousins and family groups.</p></div>
      <div class="incl-card"><h3><a href="../haldi-bridal-photography/">Bridal portraits</a></h3><p>Calm, comfortable portraits in soft light that bring out the bride’s jewellery, outfit and personality, with no forced smiles.</p></div>
      <div class="incl-card"><h3><a href="../cinematic-wedding-films/">Wedding films</a></h3><p>Teasers, cinematic highlight films, full event videos and Instagram reels, with drone coverage in the Signature collection.</p></div>
      <div class="incl-card"><h3>Your full gallery</h3><p>Every couple receives edited photos in an online gallery to share with family, delivered within 2 months at the most.</p></div>
    </div>
  </div>
</section>
<section class="sec related" aria-labelledby="rel-h" style="padding-top:0">
  <div class="wrap">
    {sec_head('Explore by service', 'Find the story <em>you’re planning</em>', 'rel-h')}
    <div class="rel">''' + ''.join(f'<a class="rel-card" href="../{p["slug"]}/"><b>{esc(p["nav"])}</b><span>{esc(p["eyebrow"])}</span></a>' for p in SERVICES) + '''</div>
  </div>
</section>
''' + CTA_SHORT
port_graph = [{'@type': 'CollectionPage', '@id': BASE + 'wedding-photography-portfolio/#page', 'url': BASE + 'wedding-photography-portfolio/',
               'name': 'Wedding Photography Portfolio — The Unposed Story', 'about': {'@id': BIZ_ID}, 'author': {'@id': PERSON_ID},
               'mainEntity': {'@type': 'ImageGallery', 'name': 'The Unposed Story wedding photography portfolio', 'image': [
                   {'@type': 'ImageObject', 'contentUrl': BASE + 'assets/img/' + u, 'caption': a, 'creator': {'@id': PERSON_ID},
                    'creditText': 'The Unposed Story', 'copyrightNotice': '© The Unposed Story'} for u, a in port_imgs[:20]]}}]

# ---------------------------------------------------------------- Reviews
rev_main = f'''<section class="blog-hero">
  <div class="wrap">
    <h1><span class="eyebrow">Google reviews</span><span class="display">Loved by <em>our couples.</em></span></h1>
    <p class="lead">What couples say about working with Sandip Lade and The Unposed Story, from Google reviews of weddings, pre-wedding shoots and wedding films.</p>
    <p class="rating-line"><span class="g"><svg class="gicon" width="22" height="22" viewBox="0 0 48 48" aria-hidden="true"><path fill="#EA4335" d="M24 9.5c3.54 0 6.71 1.22 9.21 3.6l6.85-6.85C35.9 2.38 30.47 0 24 0 14.62 0 6.51 5.38 2.56 13.22l7.98 6.19C12.43 13.72 17.74 9.5 24 9.5z"/><path fill="#4285F4" d="M46.98 24.55c0-1.57-.15-3.09-.38-4.55H24v9.02h12.94c-.58 2.96-2.26 5.48-4.78 7.18l7.73 6c4.51-4.18 7.09-10.36 7.09-17.65z"/><path fill="#FBBC05" d="M10.53 28.59c-.48-1.45-.76-2.99-.76-4.59s.27-3.14.76-4.59l-7.98-6.19C.92 16.46 0 20.12 0 24c0 3.88.92 7.54 2.56 10.78l7.97-6.19z"/><path fill="#34A853" d="M24 48c6.48 0 11.93-2.13 15.89-5.81l-7.73-6c-2.15 1.45-4.92 2.3-8.16 2.3-6.26 0-11.57-4.22-13.47-9.91l-7.98 6.19C6.51 42.62 14.62 48 24 48z"/></svg></span><b>4.9</b> <span class="stars" aria-hidden="true">★★★★★</span> <span>Rating on Google<span class="rl-count"></span> · 50+ weddings photographed</span></p>
    <div class="cta-row" style="margin-top:22px"><a class="btn btn-dark" href="{GBP}" target="_blank" rel="noopener"><svg class="gicon gbtn" width="18" height="18" viewBox="0 0 48 48" aria-hidden="true"><path fill="#EA4335" d="M24 9.5c3.54 0 6.71 1.22 9.21 3.6l6.85-6.85C35.9 2.38 30.47 0 24 0 14.62 0 6.51 5.38 2.56 13.22l7.98 6.19C12.43 13.72 17.74 9.5 24 9.5z"/><path fill="#4285F4" d="M46.98 24.55c0-1.57-.15-3.09-.38-4.55H24v9.02h12.94c-.58 2.96-2.26 5.48-4.78 7.18l7.73 6c4.51-4.18 7.09-10.36 7.09-17.65z"/><path fill="#FBBC05" d="M10.53 28.59c-.48-1.45-.76-2.99-.76-4.59s.27-3.14.76-4.59l-7.98-6.19C.92 16.46 0 20.12 0 24c0 3.88.92 7.54 2.56 10.78l7.97-6.19z"/><path fill="#34A853" d="M24 48c6.48 0 11.93-2.13 15.89-5.81l-7.73-6c-2.15 1.45-4.92 2.3-8.16 2.3-6.26 0-11.57-4.22-13.47-9.91l-7.98 6.19C6.51 42.62 14.62 48 24 48z"/></svg>Read all reviews on Google</a><a class="btn btn-line" href="{GREVIEW}" target="_blank" rel="noopener">Leave a review</a></div>
  </div>
</section>
<section class="sec" aria-label="Reviews" style="padding-top:0">
  <div class="wrap">
    <div class="rv-grid">{''.join(REVIEWS)}</div>
  </div>
</section>
<section class="sec" aria-labelledby="why-h" style="padding-top:0">
  <div class="wrap">
    {sec_head('Why couples choose us', 'What they <em>mention most</em>', 'why-h')}
    <div class="incl">
      <div class="incl-card"><h3>Comfort</h3><p>Couples say Sandip made them feel at ease throughout the shoot, so the photos look natural.</p></div>
      <div class="incl-card"><h3>Emotion</h3><p>Photos that “feel alive” and a film that “feels like a movie”: real moments, not stiff poses.</p></div>
      <div class="incl-card"><h3>Smooth process</h3><p>From planning to delivery, a professional team that keeps everything simple.</p></div>
    </div>
  </div>
</section>
<section class="sec" aria-labelledby="promise-h" style="padding-top:0">
  <div class="wrap">
    {sec_head('What every couple can expect', 'How we earn <em>these reviews</em>', 'promise-h')}
    <div class="incl">
      <div class="incl-card"><h3>Sandip, in person</h3><p>Sandip Lade personally shoots every wedding and pre-wedding we take on, so the photographer you meet is the one behind the camera.</p></div>
      <div class="incl-card"><h3>A reply within 24 hours</h3><p>Message us on WhatsApp with your date and city and you’ll hear back within a day, with availability and a detailed quotation.</p></div>
      <div class="incl-card"><h3>Delivery within 2 months</h3><p>Edited photos, films and albums are delivered within 2 months at the most, in an online gallery you can share with family.</p></div>
      <div class="incl-card"><h3>Clear payments</h3><p>Pay 30% to book, 50% before the wedding and 20% on delivery, or 50/50. Everything is written in your quotation.</p></div>
      <div class="incl-card"><h3>Candid and complete</h3><p>Natural, emotional moments plus traditional coverage of every ritual and family group, so nothing important is missed.</p></div>
      <div class="incl-card"><h3>Loved your photos?</h3><p>Tell other couples on Google. Every honest review helps another family find a photographer they can trust. <a href="{GREVIEW}" target="_blank" rel="noopener">Leave a review →</a></p></div>
    </div>
  </div>
</section>
''' + CTA_SHORT
rev_graph = [{'@type': 'WebPage', '@id': BASE + 'reviews/#page', 'url': BASE + 'reviews/', 'name': 'The Unposed Story Reviews', 'about': {'@id': BIZ_ID}}]

# ---------------------------------------------------------------- FAQ
FAQ_GROUPS = [
    ('About us', 'about', [
        ('Who is Sandip Lade?', 'Sandip Lade is the founder and lead photographer of The Unposed Story, a wedding photography and cinematic films studio based in Mumbai. <a href="../about-sandip-lade/">Read his story</a>.'),
        ('Where is The Unposed Story based?', 'In Mumbai, Maharashtra. We photograph weddings across Mumbai, Thane, Navi Mumbai and Pune, and travel across India for destination weddings.'),
        ('Does Sandip Lade photograph every wedding himself?', 'Yes. Sandip personally shoots every wedding and pre-wedding shoot, with his team alongside him depending on the collection.'),
        ('What makes The Unposed Story different?', 'We focus on genuine emotions instead of forced poses. The aim is to preserve the moments you will want to relive years later, not just document how the day looked.'),
        ('How do we book The Unposed Story?', 'WhatsApp Sandip on +91 70452 78377 or send the <a href="../contact/">enquiry form</a> with your date, venue and functions. We reply within 24 hours.')]),
    ('Wedding photography', 'wedding', [
        ('What is the difference between candid and traditional wedding photography?', 'Traditional photography covers the rituals, the stage and posed family groups. Candid photography captures natural moments, reactions and emotions as they happen. Every collection includes both.'),
        ('How much does a wedding photographer cost in Mumbai?', 'With The Unposed Story, collections start at ₹35,000 for the Essential collection (6 hours). Classic starts at ₹90,000 and Signature at ₹1,50,000; Complete Story is priced on request. <a href="../wedding-photography-packages/">See all packages</a>.'),
        ('How long does delivery take?', 'Final edited photos, films and albums are delivered within 2 months at the most.'),
        ('Do you photograph intimate weddings?', 'Yes. The Unposed Story is based in Mumbai and photographs <a href="../intimate-wedding-photographer-mumbai/">intimate weddings</a>, court marriages and small celebrations across Mumbai, Navi Mumbai, Thane and Pune, starting at ₹35,000.'),
        ('How many edited photos will we receive?', '150–200 in Essential, 250–300 in Classic, 400–500 in Signature and 600–700 in Complete Story, plus a complete raw image backup.'),
        ('Can you photograph several wedding functions?', 'Yes. Haldi, mehendi, sangeet, the wedding and the reception are each listed in your quotation with their date, venue and timing.'),
        ('Do you provide wedding albums?', 'Signature includes a 30-page premium album and Complete Story a 40-page luxury album. Extra albums can be added to any collection.'),
        ('How early should we book a wedding photographer?', 'For peak-season dates, about 3 months ahead. If your date is sooner, message us and we’ll tell you honestly whether we’re available.')]),
    ('Pre-wedding shoots', 'prewedding', [
        ('What are the best pre-wedding shoot locations in Mumbai?', 'Marine Drive, Bandra Bandstand and Bandra Fort, Worli Sea Face, Juhu Beach and the Fort–Kala Ghoda heritage area, plus day trips to Lonavala, Karnala or Alibaug. <a href="../blog/">Read our location guide</a>.'),
        ('How much does a pre-wedding shoot cost?', 'Pre-wedding shoots start from ₹15,000 for photography or ₹35,000 with a film, and one is included in the Complete Story collection. Share your date and locations on WhatsApp for an exact quote.'),
        ('We are camera-shy. Will the shoot still work?', 'Yes. Our style is candid: simple prompts and real moments, never stiff poses.'),
        ('Can you arrange makeup, styling or a second location?', 'Yes. A makeup artist, costume styling and an extra location are available as add-ons.')]),
    ('Cinematic wedding films', 'films', [
        ('What is included in your wedding films?', 'Depending on the collection: a cinematic teaser, a highlight film, a full traditional event video and Instagram reels. <a href="../cinematic-wedding-films/">See wedding films</a>.'),
        ('Is drone coverage available?', 'Yes. Drone coverage is included in Signature and can be added to other collections.'),
        ('How are the final films delivered?', 'Within 2 months at the most, through a Google Drive link and a USB pen drive.')]),
    ('Haldi, mehendi & bridal', 'haldi', [
        ('Do you photograph haldi and mehendi ceremonies?', 'Yes, candidly, with all the colour and laughter, plus traditional coverage of family and rituals.'),
        ('Do you do bridal portraits?', 'Yes. Relaxed bridal portraits in soft light and meaningful locations, with no forced smiles.')]),
    ('Packages & booking', 'booking', [
        ('Can we customise our package?', 'Yes. Quotes are tailored to your functions, dates, hours and venue, with optional add-ons.'),
        ('Are travel and stay included for weddings outside Mumbai?', 'There is no travel charge within Mumbai, Thane and Navi Mumbai. Outstation travel and stay are paid by the couple and listed in your quotation.'),
        ('What are the payment terms?', 'You can pay 30% to book, 50% before the wedding and 20% on delivery, or 50% to book and 50% on the wedding day. Your date is reserved once the booking advance is received.')]),
]
ALL_FAQ = [qa for _, _, qs in FAQ_GROUPS for qa in qs]
faq_main = '''<section class="blog-hero">
  <div class="wrap">
    <h1><span class="eyebrow">Wedding Photography FAQs</span><span class="display">Questions couples <em>ask us.</em></span></h1>
    <p class="lead">Clear answers about The Unposed Story, our wedding photography and films, pre-wedding shoots, packages and booking. Can’t find yours? WhatsApp Sandip.</p>
    <div class="bchips" role="navigation" aria-label="FAQ topics">''' + ''.join(f'<a class="bchip" href="#{k}">{esc(t)}</a>' for t, k, _ in FAQ_GROUPS) + '''</div>
  </div>
</section>
''' + ''.join(f'''<section class="sec faq faq-group" id="{k}" aria-labelledby="{k}-h" style="padding-top:0">
  <div class="wrap faq-grid">
    <div><h2 class="h2" id="{k}-h">{esc(t)}</h2></div>
    <div>{faq_html(qs, False)}</div>
  </div>
</section>
''' for t, k, qs in FAQ_GROUPS) + CTA_SHORT
faq_graph = [faq_ld(ALL_FAQ)]

# ---------------------------------------------------------------- Contact
contact_main = f'''<section class="blog-hero">
  <div class="wrap">
    <h1><span class="eyebrow">Contact us</span><span class="display">Let’s talk about <em>your wedding.</em></span></h1>
    <p class="lead">Planning your wedding in Mumbai or beyond? Message Sandip Lade with your date and city. We reply within 24 hours with availability and a detailed quotation.</p>
    <div class="contact-cards">
      <a href="{WA_MSG}" target="_blank" rel="noopener"><small>WhatsApp · fastest reply</small><b>+91 70452 78377</b></a>
      <a href="tel:+917045278377"><small>Call Sandip</small><b>+91 70452 78377</b></a>
      <a href="mailto:weddings.theunposedstory@gmail.com"><small>Email</small><b>weddings.theunposedstory@gmail.com</b></a>
      <a href="{IG}" target="_blank" rel="noopener"><small>Instagram</small><b>@theunposedstory</b></a>
      <a href="{FB}" target="_blank" rel="noopener"><small>Facebook</small>The Unposed Story</a>
    </div>
    <p class="contact-area">Based in <b>Mumbai, Maharashtra</b> · Weddings across Mumbai, <a href="../wedding-photographer-navi-mumbai/" style="color:inherit;text-decoration:underline;text-underline-offset:3px">Navi Mumbai</a>, Thane, Pune and destination weddings in India.</p>
  </div>
</section>
<section class="sec map-sec" aria-labelledby="map-h" style="padding-top:0">
  <div class="wrap">
    {sec_head('Where we work', 'Mumbai, Thane &amp; <em>Navi Mumbai</em>', 'map-h', '<p class="lead">We travel to your venue anywhere in Mumbai, Thane and Navi Mumbai at no travel charge, and across India for destination weddings.</p>')}
    <div class="map-box">
      <iframe title="Map of our service area: Mumbai, Thane and Navi Mumbai" src="https://maps.google.com/maps?q=Mumbai%2C%20Maharashtra%2C%20India&amp;z=10&amp;ie=UTF8&amp;output=embed" loading="lazy" referrerpolicy="no-referrer-when-downgrade" allowfullscreen></iframe>
    </div>
    <p class="map-links"><a class="link" href="{GBP}" target="_blank" rel="noopener">The Unposed Story on Google Maps →</a></p>
  </div>
</section>
''' + ENQUIRY
contact_graph = [{'@type': 'ContactPage', '@id': BASE + 'contact/#page', 'url': BASE + 'contact/', 'name': 'Contact The Unposed Story', 'about': {'@id': BIZ_ID}},
                 dict(BIZ_REF, contactPoint={'@type': 'ContactPoint', 'telephone': '+91-70452-78377', 'contactType': 'customer service',
                                             'email': 'weddings.theunposedstory@gmail.com', 'areaServed': 'IN', 'availableLanguage': ['English', 'Hindi', 'Marathi']})]

# ---------------------------------------------------------------- Navi Mumbai & Kharghar landing page
NM_AREAS = ['Kharghar', 'CBD Belapur', 'Nerul', 'Seawoods', 'Vashi', 'Sanpada', 'Kopar Khairane', 'Airoli', 'Ghansoli', 'Panvel', 'Kamothe']
NM_FAQ = [
    ('How much does a candid wedding photographer cost in Navi Mumbai?', 'With The Unposed Story, candid wedding photography in Navi Mumbai starts at ₹35,000 for the Essential collection: 6 hours, one candid and one traditional photographer, 150–200 edited photos and an online gallery. Classic starts at ₹90,000 and Signature at ₹1,50,000; Complete Story is priced on request.'),
    ('Do you cover weddings in Kharghar and across Navi Mumbai?', 'Yes. The Unposed Story is based in Mumbai and photographs weddings across Kharghar, Belapur, Nerul, Vashi, Panvel and the rest of Navi Mumbai, as well as Mumbai, Thane and Pune, and travels across India for destination weddings. There is no travel charge within Navi Mumbai, Mumbai and Thane.'),
    ('Will Sandip photograph our wedding himself?', 'Yes. Sandip Lade personally shoots every wedding and pre-wedding we take on, with his team alongside him depending on your collection. The photographer whose work you booked is the photographer who shows up.'),
    ('Do you shoot Marathi and Maharashtrian weddings?', 'Yes: haldi, mehendi, sangeet, varmala, kanyadaan, mangalsutra, reception and vidaai. We know the rituals and the moments inside them, and we cover candid emotions along with the essential family photographs.'),
    ('How much does a pre-wedding shoot cost in Navi Mumbai and Mumbai?', 'Pre-wedding shoots start from ₹15,000 for photography, or ₹35,000 with a pre-wedding film, depending on hours, locations and outfit changes. A pre-wedding shoot is included in the Complete Story collection.'),
    ('Is drone coverage included?', 'Drone aerial coverage is included in the Signature collection and available as an add-on with other collections, subject to venue and local permissions.'),
    ('How long does delivery take?', 'Final edited photos, films and albums are delivered within 2 months at the most, with an online gallery that is easy to share with family.'),
    ('How do we book The Unposed Story for our Navi Mumbai wedding?', 'Send your wedding date, venue and city on WhatsApp to +91 70452 78377 or through the enquiry form. We reply within 24 hours to confirm availability and set up a consultation call. Peak November to February dates book early, so enquire as soon as your venue is fixed.'),
]
_nm_figs = [re.sub(r'(src|srcset|data-full)="assets/', r'\1="../assets/', fg).replace(', assets/', ', ../assets/')
            for fg in re.findall(r'<figure class="g-item" data-cat="(?:wedding|haldi)">.*?</figure>', home, re.S)][:6]
nm_main = hero('The Unposed Story · Navi Mumbai weddings & films', 'Candid wedding photographer <em>in Navi Mumbai</em>',
    'We don’t direct your day, we notice it. The nervous smile before the varmala, your mother’s hands fixing your saree, the laugh nobody planned. Photographed and filmed across Kharghar and Navi Mumbai the way it really felt.',
    'wedding-couple-varmala', 1100, 733, 'Bride and groom smiling after the varmala, candid wedding photography by The Unposed Story',
    f'<a class="btn btn-dark" href="{WA_MSG}" target="_blank" rel="noopener">Check your date on WhatsApp</a><a class="btn btn-line" href="#collections">See collections</a>') + '\n' + \
    glance('<span class="tn">The Unposed Story</span> is a candid wedding photography and cinematic films studio based in Mumbai, founded by lead photographer Sandip Lade. We also provide our wedding photography and film services across Navi Mumbai, including Kharghar, Belapur, Nerul, Vashi and Panvel, with no travel charge, as well as Thane and Pune. Collections start at <b>₹35,000</b>, Sandip personally shoots every wedding, and the studio is rated 4.9 on Google with 50+ weddings captured.',
           [('Based in', 'Mumbai'), ('Also serving', 'All of Navi Mumbai, incl. Kharghar'), ('Starting at', '₹35,000 (Essential, 6 hours)'),
            ('Travel', 'No charge in Navi Mumbai, Mumbai & Thane')]) + f'''
<section class="sec" aria-labelledby="why-h">
  <div class="wrap">
    {sec_head('Why candid, why us', 'Real moments. <em>Never posed.</em>', 'why-h', '<p class="lead">If you are searching for a wedding photographer in Kharghar or anywhere in Navi Mumbai, you are probably comparing portfolios, prices and reviews. This page gives you all three honestly.</p>')}
    <div class="incl">
      <div class="incl-card"><h3>Sandip shoots your wedding himself</h3><p>Not a random team member. The photographer whose work you saw is the photographer who shows up, with his team alongside him depending on your collection.</p></div>
      <div class="incl-card"><h3>Candid + traditional, together</h3><p>Real emotions and the family and ritual photographs your parents will frame. You never have to choose.</p></div>
      <div class="incl-card"><h3>Photo + film, one team</h3><p>Cinematic wedding films, highlights reels and drone coverage without coordinating three different vendors.</p></div>
      <div class="incl-card"><h3>Clear starting prices</h3><p>No “DM for price”. Collections from ₹35,000 are listed below; your final quote depends only on dates, hours and venue.</p></div>
      <div class="incl-card"><h3>Fast, honest replies</h3><p>Send your date and city on WhatsApp and we reply within 24 hours.</p></div>
      <div class="incl-card"><h3>Delivered within 2 months</h3><p>Hand-edited photos in an online gallery, plus your film and album as per your collection.</p></div>
    </div>
  </div>
</section>

<section class="sec" aria-labelledby="area-h" style="padding-top:0">
  <div class="wrap">
    {sec_head('Areas we cover', 'Across <em>Navi Mumbai</em> and beyond', 'area-h', '<p class="lead">We photograph weddings, engagements, haldi, mehendi, sangeet and receptions across Navi Mumbai, including ' + ', '.join(NM_AREAS[:-1]) + ' and ' + NM_AREAS[-1] + ', as well as Mumbai, Thane and Pune, and destination weddings across India. Banquet hall, lawn, hotel, society hall or your family home: the venue changes, the moments don’t.</p>')}
    <ul class="area-chips" aria-label="Navi Mumbai areas we cover">{''.join(f'<li>{a}</li>' for a in NM_AREAS)}</ul>
  </div>
</section>

<section class="sec" id="work" aria-labelledby="work-h" style="padding-top:0">
  <div class="wrap">
    <div class="sec-head"><div><span class="eyebrow">Recent work</span><h2 class="h2" id="work-h">Weddings, <em>unposed</em></h2></div>
      <a class="link" href="../wedding-photography-portfolio/">See the full portfolio →</a></div>
    <div class="gallery" data-only="wedding haldi">
{chr(10).join(_nm_figs)}
    </div>
  </div>
</section>

<section class="sec" id="collections" aria-labelledby="pk-h">
  <div class="wrap">
    {sec_head('Collections & prices', 'Wedding collections <em>from ₹35,000</em>', 'pk-h', '<p class="lead">Every collection includes professional editing and online gallery delivery. Send your dates, hours and venue on WhatsApp for an exact quote within 24 hours. <a class="link" href="../wedding-photography-packages/">Compare collections in detail →</a></p>')}
    {PKG_GRID}
  </div>
</section>

{blog_links.cards('../', blog_links.pick(('cost', 'price', 'choose', 'navi')), heading='Planning your <em>wedding</em>', hid='read-h')}

<section class="sec process" aria-labelledby="pr-h">
  <div class="wrap">
    {sec_head('How it works', 'From hello to <em>heirloom</em>', 'pr-h', '<p class="lead">Peak wedding dates from November to February book early in Navi Mumbai. If your venue is fixed, check your date now.</p>')}
    {STEPS}
  </div>
</section>

<section class="sec reviews" aria-labelledby="rv-h">
  <div class="wrap">
    {sec_head('Loved by our couples', 'What couples <em>say</em>', 'rv-h')}
    <div class="rv-grid">{''.join(REVIEWS[:3])}</div>
    <div class="cta-row rv-cta"><a class="btn btn-dark" href="{GBP}" target="_blank" rel="noopener">Read all reviews on Google</a><a class="btn btn-line" href="../reviews/">See more reviews</a></div>
  </div>
</section>

<section class="sec" aria-labelledby="fd-h" style="padding-top:0">
  <div class="wrap">
    <div class="founder">
      <img src="../assets/img/sandip-avatar.webp" width="96" height="96" alt="Sandip Lade, founder and lead wedding photographer of The Unposed Story, Mumbai" loading="lazy">
      <div>
        <span class="eyebrow">Meet your photographer</span>
        <h2 id="fd-h">Sandip Lade <small>Founder &amp; Lead Photographer · <span class="tn">The Unposed Story</span>, Mumbai</small></h2>
        <p>I believe every wedding holds a universe of emotion: the nervous excitement before the mandap, the tearful embrace with parents, the stolen glances between two people beginning their forever. After six years behind the camera and more than 50 weddings, I still shoot every wedding myself.</p>
        <a class="link" href="../about-sandip-lade/">Read Sandip’s story →</a>
      </div>
    </div>
  </div>
</section>

<section class="sec faq" aria-labelledby="faq-h">
  <div class="wrap faq-grid">
    <div><span class="eyebrow">Navi Mumbai weddings</span><h2 class="h2" id="faq-h">Questions <em>couples ask</em></h2>
      <p class="lead" style="margin-top:18px">More questions? See all <a class="link" href="../frequently-asked-questions/">FAQs</a> or WhatsApp Sandip.</p></div>
    <div>{faq_html(NM_FAQ)}</div>
  </div>
</section>
''' + ENQUIRY
nm_graph = [{'@type': 'Service', '@id': BASE + 'wedding-photographer-navi-mumbai/#service', 'name': 'Candid wedding photography in Navi Mumbai & Kharghar',
             'serviceType': 'Wedding photography', 'provider': BIZ_REF, 'url': BASE + 'wedding-photographer-navi-mumbai/',
             'areaServed': [{'@type': 'City', 'name': n} for n in ['Navi Mumbai', 'Kharghar', 'Mumbai', 'Thane', 'Pune']],
             'offers': {'@type': 'Offer', 'price': '35000', 'priceCurrency': 'INR', 'description': 'Wedding collections from ₹35,000 (Essential, 6 hours)'}},
            faq_ld(NM_FAQ)]

# ---------------------------------------------------------------- Intimate weddings landing page
IN_FAQ = [
    ('Do you photograph intimate weddings?', 'Yes. The Unposed Story is based in Mumbai and photographs intimate weddings and small celebrations across Mumbai, Navi Mumbai, Thane and Pune, starting at ₹35,000 with the Essential collection.'),
    ('What counts as an intimate wedding?', 'Typically 20 to 100 guests, at home, a villa, a small hall or a boutique venue. If the focus is family and feeling present with each other, it is intimate to us.'),
    ('Do you photograph court marriages?', 'Yes. We cover court marriage ceremonies and the small celebrations around them in Mumbai, Navi Mumbai, Thane and Pune.'),
    ('What does intimate wedding photography cost in Mumbai?', 'Our Essential collection starts at ₹35,000 for 6 hours with one candid and one traditional photographer, 150–200 edited photos and an online gallery. Your final quote depends on hours, venue and whether you want film coverage.'),
    ('Will Sandip photograph our intimate wedding himself?', 'Yes. Sandip Lade personally shoots every wedding we take on, whatever its size.'),
    ('Do you travel outside Mumbai?', 'Yes. We are based in Mumbai, with no travel charge in Mumbai, Thane and Navi Mumbai, and we travel across India for destination weddings (travel and stay paid by the couple).'),
    ('How early should we book?', 'Popular dates for 2026–27 book early, especially November to February. Message us on WhatsApp with your date and venue to check availability.'),
]
AK_PHOTOS = [('akshata-chaitanya-laughing', 880, 1100, 512, 360, 'Akshata and Chaitanya laughing together, candid moment at their intimate celebration in Mumbai'), ('akshata-chaitanya-rings-kiss', 880, 1100, 512, 360, 'Akshata and Chaitanya share a kiss while showing their rings and mehendi'), ('akshata-chaitanya-mehendi-touch', 880, 1100, 512, 360, 'Akshata gently touches Chaitanya’s face with her mehendi hands'), ('akshata-chaitanya-rings-closeup', 880, 1100, 512, 360, 'Close-up of Akshata and Chaitanya’s rings, green bangles and mehendi'), ('akshata-chaitanya-embrace', 1080, 760, 640, 450, 'Chaitanya kisses Akshata’s forehead in a warm embrace on stage')]
def _ak_fig(n, w, h, sw, xw, alt):
    return (f'<figure class="g-item" data-cat="wedding"><img src="../assets/img/{n}-sm.webp" srcset="../assets/img/{n}-xs.webp {xw}w, ../assets/img/{n}-sm.webp {sw}w, ../assets/img/{n}.webp {w}w" '
            f'sizes="(max-width:720px) 50vw, 33vw" data-full="../assets/img/{n}.webp" width="{w}" height="{h}" alt="{alt}" loading="lazy" decoding="async">'
            f'<figcaption><small>Akshata &amp; Chaitanya</small>{alt}</figcaption></figure>')
_in_figs = [_ak_fig(*p) for p in AK_PHOTOS] + [re.sub(r'(src|srcset|data-full)="assets/', r'\1="../assets/', fg).replace(', assets/', ', ../assets/')
            for fg in re.findall(r'<figure class="g-item" data-cat="wedding">.*?</figure>', home, re.S) if 'akshata-' not in fg][:1]
def _im(n, sz='sm'):
    return f'../assets/img/{n}-{sz}.webp' if sz else f'../assets/img/{n}.webp'
_IC = {  # simple line icons (stroke uses currentColor)
    'heart': '<path d="M12 20s-7-4.4-7-10a4 4 0 0 1 7-2.6A4 4 0 0 1 19 10c0 5.6-7 10-7 10z"/>',
    'camera': '<path d="M4 8h3l2-2.5h6L17 8h3v11H4z"/><circle cx="12" cy="13.5" r="3.5"/>',
    'user': '<circle cx="12" cy="8" r="3.5"/><path d="M5 20c.8-3.6 3.6-5.5 7-5.5s6.2 1.9 7 5.5"/>',
    'pin': '<path d="M12 21s-6-6.2-6-11a6 6 0 0 1 12 0c0 4.8-6 11-6 11z"/><circle cx="12" cy="10" r="2.2"/>'}
def _icon(k): return f'<svg viewBox="0 0 24 24" width="30" height="30" fill="none" stroke="currentColor" stroke-width="1.3" aria-hidden="true">{_IC[k]}</svg>'
in_main = f"""<section class="im-hero">
  <div class="wrap im-hero-grid">
    <div class="im-copy">
      <h1><span class="eyebrow">Intimate Wedding Photographer in Mumbai</span><span class="display">Intimate weddings, <br>real <em>moments</em></span></h1>
      <p class="lead">Small guest list. Big feelings. We photograph your wedding exactly as it feels: close, unposed and beautifully yours, with the people who matter most.</p>
      <div class="im-ctas"><a class="btn btn-dark" href="{WA_MSG}" target="_blank" rel="noopener">Check your date <span aria-hidden="true">→</span></a><a class="link" href="#collections">See collections <span aria-hidden="true">↓</span></a></div>
      <div class="im-proof">
        <span class="im-faces" aria-hidden="true"><img src="{_im('akshata-chaitanya-mehendi-touch', 'xs')}" width="44" height="44" alt=""><img src="{_im('akshata-chaitanya-rings-kiss', 'xs')}" width="44" height="44" alt=""><img src="{_im('akshata-chaitanya-embrace', 'xs')}" width="44" height="44" alt=""></span>
        <span><span class="im-stars" aria-hidden="true">★★★★★</span> <b>4.9</b><small>Rated by our couples on Google</small></span>
      </div>
      <dl class="im-stats"><div><dt>50+</dt><dd>Weddings captured</dd></div><div><dt>Sandip</dt><dd>Shoots every wedding</dd></div><div><dt>Mumbai</dt><dd>Based · travel anywhere</dd></div></dl>
    </div>
    <div class="im-art">
      <img class="im-main" src="{_im('akshata-chaitanya-laughing', '')}" srcset="{_im('akshata-chaitanya-laughing')} 512w, {_im('akshata-chaitanya-laughing', '')} 880w" sizes="(max-width:720px) 100vw, 560px" width="880" height="1100" alt="Intimate wedding photographer in Mumbai: Akshata and Chaitanya laughing together" fetchpriority="high">
      <figure class="im-pola"><img src="{_im('akshata-chaitanya-rings-closeup')}" width="512" height="640" alt="Akshata and Chaitanya’s rings, green bangles and mehendi" loading="lazy"><figcaption>Akshata &amp; Chaitanya</figcaption></figure>
      <span class="im-badge" aria-hidden="true"><span>Small guests</span><i>✦</i><span>Big emotions</span></span>
    </div>
  </div>
</section>

<section class="im-strip" aria-label="Why couples choose us">
  <div class="wrap im-strip-grid">
    <div>{_icon('heart')}<b>Unobtrusive &amp; natural</b><span>No stiff posing, just real joy</span></div>
    <div>{_icon('camera')}<b>Photos &amp; cinematic films</b><span>One team for your whole day</span></div>
    <div>{_icon('user')}<b>Sandip shoots every wedding</b><span>The photographer you meet</span></div>
    <div>{_icon('pin')}<b>Based in Mumbai</b><span>Navi Mumbai, Thane, Pune &amp; beyond</span></div>
  </div>
</section>

<section class="sec im-approach" aria-labelledby="ap-h">
  <div class="wrap">
    <div class="im-center">
      <span class="eyebrow">Our approach</span>
      <h2 class="h2" id="ap-h">For weddings that feel like <em>family at home</em></h2>
      <p class="lead">Intimate does not mean small in emotion. It means fewer guests, more presence, and a day that unfolds at your pace. With no stage queue and no crowd, we have time for the moments that matter.</p>
      <span class="im-note" aria-hidden="true">every glance matters</span>
    </div>
    <div class="im-cards">
      <figure><img src="{_im('bride-celebration-portrait')}" width="360" height="640" alt="Candid portrait of a smiling bride at her wedding celebration" loading="lazy"><figcaption><b>Candid portraits</b>Soft, honest and unhurried</figcaption></figure>
      <figure><img src="{_im('wedding-ceremony-laughter')}" width="640" height="465" alt="Bride and groom laughing with family during the wedding ceremony" loading="lazy"><figcaption><b>Warmth, up close</b>The hugs, the laughter and the little rituals</figcaption></figure>
      <figure><img src="{_im('bridal-jewellery-portrait')}" width="426" height="640" alt="Bride wearing traditional Maharashtrian jewellery" loading="lazy"><figcaption><b>Details &amp; heirlooms</b>Rings, mehendi, bangles: everything that makes your day yours</figcaption></figure>
    </div>
  </div>
</section>

<section class="sec im-price" id="collections" aria-labelledby="pk-h">
  <div class="wrap">
    <div class="im-center">
      <span class="eyebrow">Investment</span>
      <h2 class="h2" id="pk-h">Simple, honest <em>pricing</em></h2>
      <p class="lead">For most intimate weddings and court marriages, the <b>Essential</b> collection is all you need: 6 hours, a candid and a traditional photographer, 150–200 edited photos. Want a film too? Classic and Signature add video. Read the <a class="link" href="../blog/wedding-photography-cost-in-mumbai-and-navi-mumbai/">wedding photography cost guide</a> or <a class="link" href="../wedding-photography-packages/">compare collections</a>.</p>
    </div>
    {PKG_GRID}
  </div>
</section>

<section class="sec" id="work" aria-labelledby="work-h">
  <div class="wrap">
    <div class="sec-head"><div><span class="eyebrow">Akshata &amp; Chaitanya</span><h2 class="h2" id="work-h">Small guest list, <em>big emotions</em></h2>
      <p class="lead">Real smiles, real moments: Akshata and Chaitanya’s celebration, just as it felt.</p></div>
      <a class="link" href="../wedding-photography-portfolio/">See the full portfolio →</a></div>
    <div class="gallery" data-only="wedding bridal">
{chr(10).join(_in_figs)}
    </div>
  </div>
</section>

{reels.html(eyebrow="Reels", title="Small weddings, <em>big emotions</em>")}

<section class="sec faq im-faq" aria-labelledby="faq-h">
  <div class="wrap faq-grid">
    <div>
      <span class="eyebrow">Good to know</span><h2 class="h2" id="faq-h">Your questions, <em>answered</em></h2>
      <p class="lead" style="margin-top:18px">Planning something small and personal? We love it. Here is what couples usually ask before booking. More in our <a class="link" href="../frequently-asked-questions/">FAQs</a>.</p>
      <a class="im-chat" href="{WA_MSG}" target="_blank" rel="noopener"><img src="{_im('akshata-chaitanya-rings-kiss', 'xs')}" width="360" height="450" alt="" loading="lazy"><span><b>Still unsure?</b>Let’s chat over chai.<u>Message Sandip →</u></span></a>
    </div>
    <div>{faq_html(IN_FAQ)}</div>
  </div>
</section>

{blog_links.cards('../', blog_links.pick(('intimate', 'candid', 'cost')), heading='Planning a <em>small wedding</em>', hid='read-h')}
<section class="im-quote" aria-label="What couples say">
  <img src="{_im('akshata-chaitanya-embrace', '')}" width="1080" height="760" alt="" loading="lazy">
  <div class="wrap">
    <span class="im-stars" aria-hidden="true">★★★★★</span>
    <blockquote>“Sandip and his team did an amazing job capturing our wedding. Every photo feels alive. Truly grateful for such beautiful memories.”</blockquote>
    <p>Google review · <a href="../reviews/">Read more reviews</a></p>
  </div>
</section>
""" + ENQUIRY
in_graph = [{'@type': 'Service', '@id': BASE + 'intimate-wedding-photographer-mumbai/#service', 'name': 'Intimate wedding photography in Mumbai',
             'serviceType': 'Wedding photography', 'provider': BIZ_REF, 'url': BASE + 'intimate-wedding-photographer-mumbai/',
             'description': 'Candid photography for intimate weddings, court marriages and small celebrations.',
             'areaServed': [{'@type': 'City', 'name': n} for n in ['Mumbai', 'Navi Mumbai', 'Thane', 'Pune']],
             'offers': {'@type': 'Offer', 'price': '35000', 'priceCurrency': 'INR', 'description': 'Essential collection from ₹35,000 (6 hours)'}},
            faq_ld(IN_FAQ)]

NEW_PAGES = [
    ('about-sandip-lade', 'Sandip Lade, Wedding Photographer Mumbai | The Unposed Story',
     'Meet Sandip Lade, founder of The Unposed Story, Mumbai: his personal journey, his candid wedding photography style and his promise to keep how your day felt.',
     'The Story Behind the Lens – Sandip Lade', 'A journey that began with missing wedding memories and became a passion for preserving the emotions that matter most.',
     'sandip.jpg', 'Sandip Lade, founder of The Unposed Story', 'About Sandip', about_main, about_graph, 'profile', ''),
    ('wedding-photography-packages', 'Wedding Photography Packages in Mumbai | The Unposed Story',
     'Wedding photography packages in Mumbai from ₹35,000. Compare Essential, Classic, Signature and Complete Story: candid photos, films, drone and albums.',
     'Find the Wedding Collection That Tells Your Story', 'Photography and cinematic film collections for celebrations of every size, from ₹35,000.',
     'royal-couple-portrait.webp', 'Bride and groom portrait by The Unposed Story', 'Packages', pkg_main, pkg_graph, 'website', PKG_SCRIPT),
    ('wedding-photography-portfolio', 'Wedding Photography Portfolio Mumbai | The Unposed Story',
     'Real wedding photographs by Sandip Lade: candid weddings, pre-wedding shoots, haldi celebrations and bridal portraits from Mumbai, Thane, Navi Mumbai and Pune.',
     'Real Weddings, Unposed Moments | The Unposed Story', 'Candid wedding photography, pre-wedding shoots, haldi and bridal portraits by Sandip Lade, Mumbai.',
     'hero-couple-sunset.webp', 'Couple at sunset, The Unposed Story portfolio', 'Portfolio', port_main, port_graph, 'website', ''),
    ('reviews', 'The Unposed Story Reviews | Wedding Photographer Mumbai',
     'What couples say about The Unposed Story and Sandip Lade: a 4.9-star Google rating for candid wedding photography, pre-wedding shoots and films in Mumbai.',
     'Loved by Our Couples | The Unposed Story Reviews', 'Real reviews of weddings, pre-wedding shoots and wedding films by Sandip Lade, Mumbai.',
     'hero-couple-sunset.webp', 'Couple at sunset photographed by The Unposed Story', 'Reviews', rev_main, rev_graph, 'website', ''),
    ('frequently-asked-questions', 'Wedding Photography FAQs | The Unposed Story, Mumbai',
     'Answers about The Unposed Story and Sandip Lade: wedding photography prices in Mumbai, candid vs traditional, pre-wedding shoots, films and booking.',
     'Wedding Photography Questions, Answered | The Unposed Story', 'Prices, packages, pre-wedding shoots, films and booking: everything couples ask Sandip Lade.',
     'hero-couple-sunset.webp', 'The Unposed Story wedding photography', 'FAQ', faq_main, faq_graph, 'website', ''),
    ('wedding-photographer-navi-mumbai', 'Wedding Photographer in Navi Mumbai | The Unposed Story',
     'Candid wedding photography and films in Navi Mumbai & Kharghar by Sandip Lade, The Unposed Story. From ₹35,000, 50+ weddings, 4.9 on Google.',
     'Candid Wedding Photographer in Navi Mumbai | The Unposed Story', 'Real moments, never posed. Wedding photography and cinematic films across Kharghar, Navi Mumbai, Mumbai, Thane and Pune. Collections from ₹35,000.',
     'wedding-couple-varmala.webp', 'Bride and groom smiling after the varmala, The Unposed Story', 'Navi Mumbai', nm_main, nm_graph, 'website', PKG_SCRIPT),
    ('intimate-wedding-photographer-mumbai', 'Intimate Wedding Photographer in Mumbai | The Unposed Story',
     'Intimate weddings, court marriages and small celebrations in Mumbai, Navi Mumbai, Thane & Pune. Candid photography by Sandip Lade from ₹35,000.',
     'Intimate Wedding Photographer in Mumbai | The Unposed Story', 'Small guest list, big feelings. Candid photography for intimate weddings and court marriages, from ₹35,000.',
     'akshata-chaitanya-laughing.webp', 'Akshata and Chaitanya laughing together, photographed by The Unposed Story', 'Intimate weddings', in_main, in_graph, 'website', PKG_SCRIPT),
    ('contact', 'Contact The Unposed Story | Wedding Photographer Mumbai',
     'Contact Sandip Lade at The Unposed Story: WhatsApp or call +91 70452 78377. Candid wedding photography and films in Mumbai, Thane, Navi Mumbai and Pune.',
     'Let’s Talk About Your Wedding | The Unposed Story', 'WhatsApp, call or email Sandip Lade for wedding photography and films in Mumbai and beyond.',
     'hero-couple-sunset.webp', 'The Unposed Story wedding photography', 'Contact', contact_main, contact_graph, 'website', PKG_SCRIPT),
]

if __name__ == '__main__':
    for slug, title, desc, ogt, ogd, img, alt, crumb, main, graph, ogtype, js in NEW_PAGES:
        assert len(title) <= 60 and len(desc) <= 160, (slug, len(title), len(desc))
        assert 'varmala frames' not in (main + title + desc).lower()
        d = ROOT / slug; d.mkdir(exist_ok=True)
        (d / 'index.html').write_text(shell(slug, title, desc, ogt, ogd, img, alt, crumb, main, graph, ogtype, js))
        print(f'wrote {slug}/index.html  title {len(title)}  desc {len(desc)}')
