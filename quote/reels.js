/* Reels tab: the owner pastes Instagram reel links; "Publish" commits blog/reels/index.html (a small noindex data page)
 * through the Blog tab's existing GitHub connection (Apps Script blogCommit). That push triggers
 * .github/workflows/blog-rebuild.yml, and docs/tools/reels.py rebuilds the "Watch our reels" sections from it. */
(function () {
'use strict';
var A = window.TUSApp; if (!A) return;
var $ = A.$, esc = A.esc, toast = A.toast, busy = A.busy;
var R = { list: null, wide: {}, dirty: false };
var DEFAULT = ['DVkps0OATz6', 'DhX2rHrOkAu', 'DcVdEARtWl2'];

function idOf(url) {
  var m = String(url || '').match(/instagram\.com\/(?:[A-Za-z0-9_.]+\/)?(?:reel|reels|p)\/([A-Za-z0-9_-]{5,40})/);
  return m ? m[1] : '';
}
function load() {
  return fetch('../blog/reels/index.html', { cache: 'no-store' }).then(function (r) { if (!r.ok) throw 0; return r.text(); }).then(function (t) {
    var m = t.match(/<script type="application\/json" id="reels-data">([\s\S]*?)<\/script>/);
    var d = m ? JSON.parse(m[1]) : null;
    if (d && d.reels) { d.reels.forEach(function (x) { if (x.wide) R.wide[x.id] = true; }); return d.reels.map(function (x) { return x.id; }); }
    return DEFAULT.slice();
  }).catch(function () { return DEFAULT.slice(); });
}
function page(ids) {
  var data = JSON.stringify({ updated: new Date().toISOString(), reels: ids.map(function (i) { var o = { id: i, url: 'https://www.instagram.com/reel/' + i + '/' }; if (R.wide[i]) o.wide = true; return o; }) });
  return '<!doctype html>\n<html lang="en-IN"><head><meta charset="utf-8"><meta name="robots" content="noindex,follow">' +
    '<title>Reels | The Unposed Story</title><meta http-equiv="refresh" content="0; url=../../#reels">' +
    '<link rel="canonical" href="https://portfolio.theunposedstory.workers.dev/#reels">' +
    '<script type="application/json" id="reels-data">' + data.replace(/</g, '\\u003c') + '</script></head>' +
    '<body><p><a href="../../#reels">Watch our reels</a></p></body></html>\n';
}
function render() {
  var ids = R.list || [];
  $('#reelList').innerHTML = ids.length ? ids.map(function (id, i) {
    return '<li class="reel-item"><iframe src="https://www.instagram.com/reel/' + esc(id) + '/embed/" loading="lazy" scrolling="no" title="Reel ' + (i + 1) + '"></iframe>' +
      '<div><b>' + (i === 0 ? 'Newest · ' : '') + 'Reel ' + (i + 1) + (i < 3 ? ' <span class="pill">shown on website</span>' : ' <span class="muted small">(kept, not shown: only the first 3 appear)</span>') + '</b>' +
      '<a class="small" href="https://www.instagram.com/reel/' + esc(id) + '/" target="_blank" rel="noopener">instagram.com/reel/' + esc(id) + '/</a>' +
      '<div class="reel-act"><button class="btn btn-line btn-sm" data-mv="-1" data-i="' + i + '"' + (i ? '' : ' disabled') + '>↑ Up</button>' +
      '<button class="btn btn-line btn-sm" data-mv="1" data-i="' + i + '"' + (i < ids.length - 1 ? '' : ' disabled') + '>↓ Down</button>' +
      '<button class="btn btn-line btn-sm" data-rm="' + i + '">Remove</button></div>' +
      '<label class="small reel-wide"><input type="checkbox" data-wide="' + esc(id) + '"' + (R.wide[id] ? ' checked' : '') + '> Landscape video (wider than tall)</label></div></li>';
  }).join('') : '<li class="muted">No reels yet. Paste a link above.</li>';
  $('#reelPublish').disabled = !R.dirty;
  $('#reelState').textContent = R.dirty ? 'Changes not published yet' : 'Website is up to date';
}
function add() {
  var v = $('#reelUrl').value.trim(), id = idOf(v);
  if (!id) { toast('Paste a reel link like https://www.instagram.com/reel/ABC123/', 4000); return; }
  if (R.list.indexOf(id) >= 0) { toast('That reel is already in the list'); return; }
  R.list.unshift(id); R.dirty = true; $('#reelUrl').value = ''; render(); toast('Added at the top. Tap “Publish to website” when ready.');
}
function publish() {
  if (!R.list.length) { toast('Add at least one reel'); return; }
  if (A.DEMO) { R.dirty = false; render(); toast('Demo mode: nothing was published.'); return; }
  busy(true, 'Publishing reels…');
  A.api('blogCommit', { files: [{ path: 'blog/reels/index.html', content: page(R.list) }], message: 'Reels: update list (' + R.list.length + ')' }).then(function (r) {
    busy(false);
    if (!r.ok) { toast(r.error || 'Could not publish. Check the website connection in the Blog tab.', 6000); return; }
    R.dirty = false; render(); toast('Published. Reels update on the website in about 3 minutes.', 6000);
  }).catch(function (e) { busy(false); if (e.message !== 'expired') toast('Could not reach Google. Try again.', 4000); });
}
function open() {
  if (R.list) { render(); return; }
  $('#reelList').innerHTML = '<li class="muted">Loading…</li>';
  load().then(function (ids) { R.list = ids; render(); });
}
document.addEventListener('change', function (e) {
  var c = e.target.closest('#reels [data-wide]'); if (!c) return;
  if (c.checked) R.wide[c.dataset.wide] = true; else delete R.wide[c.dataset.wide];
  R.dirty = true; render();
});
document.addEventListener('click', function (e) {
  var b = e.target.closest('#reels [data-mv], #reels [data-rm]'); if (!b) return;
  if (b.dataset.rm != null) { if (!confirm('Remove this reel from the website?')) return; R.list.splice(+b.dataset.rm, 1); }
  else { var i = +b.dataset.i, j = i + +b.dataset.mv, t = R.list[i]; R.list[i] = R.list[j]; R.list[j] = t; }
  R.dirty = true; render();
});
$('#reelAdd').onclick = add;
$('#reelUrl').addEventListener('keydown', function (e) { if (e.key === 'Enter') { e.preventDefault(); add(); } });
$('#reelPublish').onclick = publish;
window.addEventListener('beforeunload', function (e) { if (R.dirty) { e.preventDefault(); e.returnValue = ''; } });
window.TUSReels = { open: open, idOf: idOf, page: page };
if (window.__reelsPending) open();
})();
