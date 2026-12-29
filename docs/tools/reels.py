"""Instagram reels section ("Watch our reels").

Owner adds reels in the dashboard Reels tab (/quote/#reels), which commits blog/reels/index.html;
the blog-rebuild workflow then re-runs the build. Fallback/manual: paste a link at the TOP of REELS (newest first), then run the build order
(build_service_pages.py writes the homepage block; build_pages.py the intimate-weddings page).
Reels play inside Instagram's own embed player; _headers allows frames from www.instagram.com only.
"""
import re

REELS = [  # newest first; any instagram.com/reel/<id>/ link works (tracking parameters are ignored)
    'https://www.instagram.com/reel/DVkps0OATz6/',
    'https://www.instagram.com/reel/DhX2rHrOkAu/',
    'https://www.instagram.com/reel/DcVdEARtWl2/',
]
PROFILE = 'https://www.instagram.com/theunposedstory/'
IG_ICON = ('<svg viewBox="0 0 24 24" width="28" height="28" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true">'
           '<rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4.2"/><circle cx="17.3" cy="6.7" r="1" fill="currentColor" stroke="none"/></svg>')


def _id(url):
    m = re.search(r'instagram\.com/(?:reel|reels|p)/([A-Za-z0-9_-]+)', url)
    if not m:
        raise ValueError('Not an Instagram reel link: ' + url)
    return m.group(1)


DATA = 'blog/reels/index.html'   # written by the dashboard Reels tab (quote/reels.js); wins over REELS when present


def current():
    import json, pathlib
    p = pathlib.Path(__file__).resolve().parents[2] / DATA
    if p.exists():
        m = re.search(r'<script type="application/json" id="reels-data">(.*?)</script>', p.read_text(), re.S)
        if m:
            ids = [(x['id'], bool(x.get('wide'))) for x in json.loads(m.group(1)).get('reels', []) if re.fullmatch(r'[A-Za-z0-9_-]{5,40}', str(x.get('id', '')))]
            if ids:
                return ids
    return [(_id(u), False) for u in REELS]


def html(limit=3, eyebrow='On Instagram', title='Watch our <em>reels</em>'):
    ids = current()[:limit]
    # The iframe is cropped to the video only (Instagram's profile bar, likes and comment box are hidden):
    # .reel-frame is 4:5 like Instagram's player; landscape reels ("wide") sit centred at 16:9 on a dark card.
    cards = ''.join(
        f'<div class="reel"><div class="reel-frame{" wide" if wide else ""}"><div class="reel-crop">'
        f'<iframe src="https://www.instagram.com/reel/{i}/embed/" title="Wedding reel by The Unposed Story on Instagram" '
        f'loading="lazy" scrolling="no" allow="autoplay; encrypted-media; picture-in-picture; clipboard-write" referrerpolicy="strict-origin-when-cross-origin"></iframe>'
        f'</div></div><a class="link" href="https://www.instagram.com/reel/{i}/" target="_blank" rel="noopener">Watch on Instagram →</a></div>'
        for i, wide in ids)
    follow = (f'<div class="reel-follow-row"><a class="btn btn-dark" href="{PROFILE}" target="_blank" rel="noopener">{IG_ICON} Follow @theunposedstory</a></div>')
    return f'''<section class="sec reels" id="reels" aria-labelledby="reels-h">
  <div class="wrap">
    <div class="sec-head"><div><span class="eyebrow">{eyebrow}</span><h2 class="h2" id="reels-h">{title}</h2>
      <p class="lead">Short films from real weddings, straight from our Instagram. Tap play to watch here.</p></div></div>
    <div class="reel-row">{cards}</div>
    {follow}
  </div>
</section>'''


def home(path='index.html'):
    s = open(path).read()
    block = '<!--REELS-START-->\n' + html() + '\n<!--REELS-END-->'
    if '<!--REELS-START-->' in s:
        s = re.sub(r'<!--REELS-START-->.*?<!--REELS-END-->', lambda m: block, s, flags=re.S)
    else:
        s = s.replace('\n<!-- QUOTE -->', '\n' + block + '\n\n<!-- QUOTE -->', 1)
    open(path, 'w').write(s)
