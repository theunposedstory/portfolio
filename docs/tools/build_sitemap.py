#!/usr/bin/env python3
"""Rebuild sitemap-pages.xml (pages + their photos for Google Images) and sitemap.xml
(a sitemap index pointing to sitemap-pages.xml and blog/sitemap.xml, which the Blog tab updates).

Run from the repo root:  python3 docs/tools/build_sitemap.py
Re-run after adding pages or changing photos.
"""
import datetime, html, pathlib, re

ROOT = pathlib.Path(__file__).resolve().parents[2]
BASE = 'https://portfolio.theunposedstory.workers.dev/'
PAGES = [('', '1.0'), ('wedding-photography/', '0.8'), ('pre-wedding-shoot/', '0.8'),
         ('cinematic-wedding-films/', '0.8'), ('haldi-bridal-photography/', '0.8'),
         ('about-sandip-lade/', '0.8'), ('wedding-photography-packages/', '0.8'), ('wedding-photography-portfolio/', '0.7'),
         ('reviews/', '0.6'), ('frequently-asked-questions/', '0.6'), ('contact/', '0.6'), ('wedding-photographer-navi-mumbai/', '0.8'), ('intimate-wedding-photographer-mumbai/', '0.8')]
SKIP = re.compile(r'(logo|favicon|icon-|apple-touch)', re.I)
today = datetime.date.today().isoformat()

out = ['<?xml version="1.0" encoding="UTF-8"?>',
       '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"',
       '        xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">']
total = 0
# lastmod moves only when a page's real content changes (ignores ?v= cache stamps and the footer year script)
import hashlib, json
LM_FILE = ROOT / 'docs' / 'tools' / 'lastmod.json'
LM = json.loads(LM_FILE.read_text()) if LM_FILE.exists() else {}
def page_date(path, src):
    body = re.sub(r'\?v=[0-9a-f]+', '', src)
    body = re.sub(r'\s+', ' ', body)
    h = hashlib.sha1(body.encode()).hexdigest()
    old = LM.get(path)
    if not old or old['hash'] != h:
        LM[path] = {'hash': h, 'date': today}
    return LM[path]['date']
for path, prio in PAGES:
    src = (ROOT / path / 'index.html').read_text()
    seen, imgs = set(), []
    for tag in re.findall(r'<img\b[^>]*>', src):
        full = re.search(r'data-full="([^"]+)"', tag) or re.search(r'\ssrc="([^"]+)"', tag)
        if not full: continue
        u = full.group(1).replace('../', '').replace('-sm.webp', '.webp')
        if not u.startswith('assets/img/') or SKIP.search(u) or u in seen: continue
        seen.add(u)
        alt = re.search(r'alt="([^"]*)"', tag)
        imgs.append((BASE + u, html.unescape(alt.group(1)) if alt else ''))
    out.append('  <url>')
    out.append(f'    <loc>{BASE}{path}</loc><lastmod>{page_date(path, src)}</lastmod><priority>{prio}</priority>')
    for u, t in imgs[:30]:
        out.append(f'    <image:image><image:loc>{html.escape(u)}</image:loc></image:image>')
    out.append('  </url>')
    total += len(imgs[:30])
    print(f'{path or "/":28} {len(imgs[:30])} photos')
out.append('</urlset>')
LM_FILE.write_text(json.dumps(LM, indent=1, sort_keys=True) + '\n')
(ROOT / 'sitemap-pages.xml').write_text('\n'.join(out) + '\n')
# sitemap.xml = one plain list of EVERYTHING (pages + current blog posts). Google kept failing to read the
# sitemap-index version, so we don't use an index. blog/sitemap.xml (updated by the Blog tab) stays as well.
blog = (ROOT / 'blog' / 'sitemap.xml').read_text() if (ROOT / 'blog' / 'sitemap.xml').exists() else ''
blog_urls = re.findall(r'<url>.*?</url>', blog, re.S)
(ROOT / 'sitemap.xml').write_text('\n'.join(out[:-1]) + '\n' + ''.join('  ' + u.strip() + '\n' for u in blog_urls) + '</urlset>\n')
print('sitemap.xml written:', len(PAGES) + len(blog_urls), 'URLs (incl.', len(blog_urls), 'from the blog)')
print('sitemap-pages.xml written:', len(PAGES), 'pages,', total, 'photo entries')
