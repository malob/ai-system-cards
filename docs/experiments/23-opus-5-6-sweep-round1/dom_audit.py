"""Experiment 19's DOM layout audit as a re-runnable script (it previously
lived only as browser-pane JavaScript). Serve the production build
(`pnpm --dir site preview --port 4321`), then:

    uv run --with playwright python docs/experiments/23-opus-5-6-sweep-round1/dom_audit.py \
        http://localhost:4321/ai-system-cards/anthropic/claude-opus-5-6/ [OUT.json]

At 1338px (page labels on, sidenotes off), 1680px (sidenotes on) and 375px
(narrow tier) it reports: overlapping gutter page labels; sidenote/sidenote,
sidenote/page-label and sidenote/body overlaps; horizontal page scroll;
elements wider than the text column outside a scroll wrapper; broken images.
Playwright drives the installed Chrome (`channel="chrome"`)."""
import json
import sys

from playwright.sync_api import sync_playwright

AUDIT = r"""() => {
  const R = e => e.getBoundingClientRect();
  const vis = e => { const s = getComputedStyle(e), r = R(e);
    return s.display !== 'none' && s.visibility !== 'hidden' && r.width > 0 && r.height > 0; };
  const ov = (a, b) => !(a.right <= b.left + 0.5 || b.right <= a.left + 0.5
                         || a.bottom <= b.top + 0.5 || b.bottom <= a.top + 0.5);
  const article = document.querySelector('.article');
  const col = R(article);
  // page labels are CSS-generated (::before) on zero-size anchors: measure the label box
  const labels = [...document.querySelectorAll('.pagemark')]
    .filter(e => getComputedStyle(e).display !== 'none' && getComputedStyle(e).visibility !== 'hidden')
    .map(e => ({id: e.id, r: R(e)}))
    .sort((a, b) => a.r.top - b.r.top);
  const labelOverlaps = [];
  for (let i = 1; i < labels.length; i++) {
    const a = labels[i - 1].r, b = labels[i].r;
    if (b.top < a.bottom - 1 && Math.abs(a.left - b.left) < 30) labelOverlaps.push([labels[i - 1].id, labels[i].id]);
  }
  const sns = [...document.querySelectorAll('.sidenote')].filter(vis)
    .map((e, i) => ({id: e.id || ('sn' + i), r: R(e)}));
  const snOverlaps = [], snLabel = [], snBody = [];
  for (let i = 0; i < sns.length; i++)
    for (let j = i + 1; j < sns.length; j++)
      if (ov(sns[i].r, sns[j].r)) snOverlaps.push([sns[i].id, sns[j].id]);
  for (const s of sns) for (const l of labels) if (ov(s.r, l.r)) snLabel.push([s.id, l.id]);
  const blocks = [...article.querySelectorAll('p, li, .table-wrap, pre, figure, aside, blockquote, h2, h3, h4, h5, h6')]
    .filter(e => vis(e) && !e.closest('.sidenote')).map(R);
  for (const s of sns) if (blocks.some(b => ov(s.r, b))) snBody.push(s.id);
  const wide = [...article.querySelectorAll('*')]
    .filter(e => vis(e) && !e.closest('.table-wrap, pre, .sidenote, .pagemark, .katex')
                 && !e.matches('.sidenote, .pagemark') && R(e).right > col.right + 2)
    .map(e => e.tagName + '.' + (e.className || '') + ': ' + (e.textContent || '').trim().slice(0, 50))
    .slice(0, 20);
  const imgs = [...article.querySelectorAll('img')];
  const broken = imgs.filter(i => !(i.complete && i.naturalWidth > 0)).map(i => i.getAttribute('src'));
  return {labels: labels.length, labelOverlaps, sidenotes: sns.length, snOverlaps, snLabel,
          snBody, hScroll: document.documentElement.scrollWidth > window.innerWidth,
          docWidth: document.documentElement.scrollWidth, viewport: window.innerWidth,
          wide, images: imgs.length, broken};
}"""


def audit(url: str) -> dict:
    out = {}
    with sync_playwright() as p:
        b = p.chromium.launch(channel="chrome")
        for w in (1338, 1680, 375):
            pg = b.new_page(viewport={"width": w, "height": 1000})
            pg.goto(url, wait_until="networkidle")
            pg.evaluate("() => document.fonts.ready")
            # lazy images: load them all before judging
            pg.evaluate("""async () => {
              const imgs = [...document.querySelectorAll('img')];
              imgs.forEach(i => { i.loading = 'eager'; });
              await Promise.all(imgs.map(i => i.decode().catch(() => null)));
            }""")
            pg.wait_for_timeout(500)
            out[str(w)] = pg.evaluate(AUDIT)
            pg.close()
        b.close()
    return out


if __name__ == "__main__":
    res = audit(sys.argv[1])
    text = json.dumps(res, indent=1)
    if len(sys.argv) > 2:
        open(sys.argv[2], "w").write(text + "\n")
    for w, r in res.items():
        print(w, {k: (len(v) if isinstance(v, list) else v) for k, v in r.items()})
