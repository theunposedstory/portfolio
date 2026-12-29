#!/usr/bin/env python3
"""Internal links to blog posts from the homepage and service pages (so Google sees the posts as important).

Reads the published posts straight from blog/*/index.html (written by the dashboard's Blog tab).
- posts():        list of posts, newest first
- cards(R, ...):  HTML for a "From the journal" card row (R = path back to site root, e.g. '' or '../')
- home():         rewrites the block between <!--JOURNAL-START--> and <!--JOURNAL-END--> in index.html
Used by build_service_pages.py (service pages + homepage). Re-run the build after publishing a post.
"""
import html, pathlib, re

ROOT = pathlib.Path(__file__).resolve().parents[2]
BASE = 'https://portfolio.theunposedstory.workers.dev/'
esc = html.escape


def posts():
    out = []
    for f in (ROOT / 'blog').glob('*/index.html'):
        s = f.read_text()
        if 'http-equiv="refresh"' in s:          # redirect stub left by a slug change
            continue
        def meta(p):
            m = re.search(r'<meta property="%s" content="([^"]*)"' % re.escape(p), s)
            return html.unescape(m.group(1)) if m else ''
        h1 = re.search(r'<h1[^>]*>(.*?)</h1>', s, re.S)
        img = meta('og:image').replace(BASE, '')
        sm = re.sub(r'\.(webp|jpg)$', r'-sm.\1', img) if img.startswith('assets/blog/') else img
        if sm != img and not (ROOT / sm).exists():
            sm = img
        out.append(dict(slug=f.parent.name, title=html.unescape(re.sub('<[^>]+>', '', h1.group(1)).strip()) if h1 else meta('og:title'),
                        desc=meta('og:description'), date=meta('article:published_time')[:10], img=sm,
                        cat=meta('article:section'), text=re.sub('<[^>]+>', ' ', s).lower()))
    return sorted(out, key=lambda p: p['date'], reverse=True)


def pick(keywords=(), n=3):
    ps = posts()
    if keywords:
        hit = [p for p in ps if any(k in (p['title'] + ' ' + p['slug']).lower() for k in keywords)]
        ps = hit + [p for p in ps if p not in hit]
    return ps[:n]


def cards(R, ps, eyebrow='From the journal', heading='Guides from <em>Sandip</em>', hid='journal-h'):
    if not ps:
        return ''
    items = ''.join(
        f'<article class="bcard"><a class="bcard-ph" href="{R}blog/{p["slug"]}/" tabindex="-1" aria-hidden="true">'
        f'<img src="{R}{p["img"]}" width="800" height="533" alt="{esc(p["title"])}" loading="lazy" decoding="async"></a>'
        f'<div class="bcard-tx">{"<span class=bcard-cat>" + esc(p["cat"]) + "</span>" if p["cat"] else ""}'
        f'<h3><a href="{R}blog/{p["slug"]}/">{esc(p["title"])}</a></h3><p>{esc(p["desc"])}</p></div></article>'
        for p in ps)
    return (f'<section class="sec journal" aria-labelledby="{hid}" style="padding-top:0">\n  <div class="wrap">\n'
            f'    <div class="sec-head"><div><span class="eyebrow">{esc(eyebrow)}</span><h2 class="h2" id="{hid}">{heading}</h2></div>'
            f'<a class="link" href="{R}blog/">All articles →</a></div>\n'
            f'    <div class="bgrid">{items}</div>\n  </div>\n</section>')


def home():
    f = ROOT / 'index.html'
    s = f.read_text()
    a, b = '<!--JOURNAL-START-->', '<!--JOURNAL-END-->'
    block = a + '\n' + cards('', pick()) + '\n' + b
    if a in s:
        s = s[:s.index(a)] + block + s[s.index(b) + len(b):]
    else:                                         # first run: place it just before the FAQ
        s = s.replace('<!-- FAQ (mirrors FAQPage schema) -->', block + '\n\n<!-- FAQ (mirrors FAQPage schema) -->', 1)
    f.write_text(s)


if __name__ == '__main__':
    home()
    for p in posts():
        print(p['date'], p['slug'], '|', p['title'])
