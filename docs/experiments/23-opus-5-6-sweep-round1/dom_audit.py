"""Experiment 19's DOM layout audit as a re-runnable script (it previously
lived only as browser-pane JavaScript). Serve the production build
(`pnpm --dir site preview --port 4321`), then:

    uv run --with playwright python docs/experiments/23-opus-5-6-sweep-round1/dom_audit.py \
        http://localhost:4321/ai-system-cards/anthropic/claude-opus-5-6/ [OUT.json]

At 1338px (page labels on, sidenotes off), 1680px (sidenotes on) and 375px
(narrow tier) it reports: overlapping gutter page labels; sidenote/sidenote,
sidenote/page-label and sidenote/body overlaps; horizontal page scroll;
elements wider than the text column outside a scroll wrapper; broken images.
Links to other archived documents (D80): every visible original-link companion
(sidenote clones included) must draw its CSS icon, have a box and take
keyboard focus; and following the page's first page-anchored citation must
land with the target page marker below the sticky masthead, in the upper half
of the viewport — at every width, including the narrow tier where the marker
labels are hidden. Playwright drives the installed Chrome (`channel="chrome"`)."""
import json
import os
import sys

from playwright.sync_api import sync_playwright

# the installed Chrome, or the Chromium a Claude Code cloud container ships
CLOUD = "/opt/pw-browsers/chromium"
BROWSER = {"executable_path": CLOUD} if os.path.exists(CLOUD) else {"channel": "chrome"}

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
  // an original-link companion's right padding is an invisible tap area that
  // may reach a few px into the page margin at a line end: measure its glyph
  const right = e => R(e).right - (e.matches('a.xdoc-src') ? parseFloat(getComputedStyle(e).paddingRight) : 0);
  const wide = [...article.querySelectorAll('*')]
    .filter(e => vis(e) && !e.closest('.table-wrap, pre, .sidenote, .pagemark, .katex')
                 && !e.matches('.sidenote, .pagemark') && right(e) > col.right + 2)
    .map(e => e.tagName + '.' + (e.className || '') + ': ' + (e.textContent || '').trim().slice(0, 50))
    .slice(0, 20);
  // original-link companions whose container is shown (sidenote clones exist
  // only while sidenotes are on)
  // (the footnote list a wide screen replaces with sidenotes hides its own
  // copies: a companion counts only where its citation is rendered)
  const comps = [...document.querySelectorAll('a.xdoc-src')]
    .filter(c => c.parentElement && c.parentElement.getClientRects().length > 0);
  const compProblems = comps.filter(c => {
    const s = getComputedStyle(c), r = R(c);
    const icon = getComputedStyle(c, '::after');
    return s.display === 'none' || s.visibility === 'hidden' || r.width === 0 || r.height === 0
      || !/svg/.test(icon.maskImage || icon.webkitMaskImage || '') || parseFloat(icon.width) < 8;
  }).map(c => (c.closest('.sidenote') ? 'sidenote ' : '') + c.getAttribute('href'));
  const y = window.scrollY;
  const unfocusable = comps.filter(c => { c.focus({preventScroll: true}); return document.activeElement !== c; })
    .map(c => c.getAttribute('href')).slice(0, 10);
  document.activeElement?.blur?.(); window.scrollTo(0, y);
  const imgs = [...article.querySelectorAll('img')];
  const broken = imgs.filter(i => !(i.complete && i.naturalWidth > 0)).map(i => i.getAttribute('src'));
  return {labels: labels.length, labelOverlaps, sidenotes: sns.length, snOverlaps, snLabel,
          snBody, hScroll: document.documentElement.scrollWidth > window.innerWidth,
          docWidth: document.documentElement.scrollWidth, viewport: window.innerWidth,
          wide, images: imgs.length, broken,
          companions: comps.length, compProblems, unfocusable,
          citation: document.querySelector('.article a.xdoc[href*="#p-"]')?.href ?? null};
}"""

LANDING = r"""(id) => {
  const m = document.getElementById(id);
  const head = document.querySelector('.masthead').getBoundingClientRect().bottom;
  if (!m) return {ok: false, reason: 'missing target'};
  const top = m.getBoundingClientRect().top;
  return {top: Math.round(top), mastheadBottom: Math.round(head), viewport: innerHeight,
          ok: top >= head - 1 && top < innerHeight / 2};
}"""


def audit(url: str) -> dict:
    out = {}
    with sync_playwright() as p:
        b = p.chromium.launch(**BROWSER)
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
            # follow a page-anchored citation as a reader would arrive
            target = out[str(w)]["citation"]
            if target:
                pg = b.new_page(viewport={"width": w, "height": 1000})
                pg.goto(target, wait_until="load")
                pg.evaluate("() => document.fonts.ready")
                # the site scrolls smoothly to a fragment: wait until it settles
                pg.evaluate("""async () => {
                  let last = null, still = 0;
                  for (let i = 0; i < 80 && still < 4; i++) {
                    await new Promise(r => setTimeout(r, 125));
                    still = scrollY === last ? still + 1 : 0; last = scrollY;
                  }
                }""")
                out[str(w)]["landing"] = {"href": target, **pg.evaluate(LANDING, target.split("#", 1)[1])}
                pg.close()
        b.close()
    return out


if __name__ == "__main__":
    res = audit(sys.argv[1])
    text = json.dumps(res, indent=1)
    if len(sys.argv) > 2:
        open(sys.argv[2], "w").write(text + "\n")
    problems = []
    for w, r in res.items():
        print(w, {k: (len(v) if isinstance(v, list) else v) for k, v in r.items() if k != "citation"})
        for k in ("labelOverlaps", "snOverlaps", "snLabel", "snBody", "wide", "broken", "compProblems", "unfocusable"):
            if r.get(k):
                problems.append(f"{w}px {k}: {len(r[k])}")
        if r.get("hScroll"):
            problems.append(f"{w}px horizontal scroll")
        if r.get("landing") and not r["landing"].get("ok"):
            problems.append(f"{w}px citation landing: {r['landing']}")
    if problems:
        print("PROBLEMS:", *problems, sep="\n  ")
        sys.exit(1)
