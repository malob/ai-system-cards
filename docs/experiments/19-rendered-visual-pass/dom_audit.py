"""DOM layout audit (method step 1), scripted: overlapping gutter page labels,
sidenote collisions (with each other, a label, or body text), horizontal page
scroll, content wider than its column outside a scroll wrapper, broken images.

    uv run --with playwright python docs/experiments/19-rendered-visual-pass/dom_audit.py \
        OUT.json vendor/slug…      (needs `pnpm preview` on :4321)
"""

import json
import sys

from playwright.sync_api import sync_playwright

BASE = "http://localhost:4321/ai-system-cards"
WIDTHS = (1338, 1680, 375)
AUDIT = r"""
() => {
  const shown = (e) => { const r = e.getBoundingClientRect(), c = getComputedStyle(e);
    return r.width > 0 && r.height > 0 && c.display !== 'none' && c.visibility !== 'hidden'; };
  const box = (e) => { const r = e.getBoundingClientRect();
    return {l: r.left, r: r.right, t: r.top + scrollY, b: r.bottom + scrollY,
            s: (e.textContent || '').trim().slice(0, 50)}; };
  const hit = (a, b) => Math.min(a.r, b.r) - Math.max(a.l, b.l) > 1
                     && Math.min(a.b, b.b) - Math.max(a.t, b.t) > 1;
  const pairs = (xs) => { const s = [...xs].sort((a, b) => a.t - b.t), out = [];
    for (let i = 0; i < s.length; i++)
      for (let j = i + 1; j < s.length && s[j].t < s[i].b; j++)
        if (hit(s[i], s[j])) out.push([s[i].s, s[j].s]);
    return out; };
  const cross = (xs, ys) => xs.flatMap((a) => ys.filter((b) => hit(a, b)).map((b) => [a.s, b.s]));
  const q = (s) => [...document.querySelectorAll(s)].filter(shown);
  const labels = q('.article .pagemark').map(box), notes = q('.sidenote').map(box);
  const article = document.querySelector('.article').getBoundingClientRect();
  const body = q('.article p, .article li, .article table, .article pre, .article h2, .article h3')
    .filter((e) => !e.closest('.sidenote')).map(box);
  const scrolls = (e) => { for (let p = e; p && p !== document.body; p = p.parentElement)
    if (/auto|scroll|hidden/.test(getComputedStyle(p).overflowX)) return true; return false; };
  return {
    viewport: innerWidth, docWidth: document.documentElement.scrollWidth,
    hScroll: document.documentElement.scrollWidth > innerWidth,
    labels: labels.length, labelOverlaps: pairs(labels),
    sidenotes: notes.length, snOverlaps: pairs(notes),
    snLabel: cross(notes, labels), snBody: cross(notes, body),
    wide: q('.article *').filter((e) => e.getBoundingClientRect().right > article.right + 2
      && !e.closest('.sidenote') && !e.closest('.pagemark') && !scrolls(e))
      .map((e) => e.tagName + ' ' + (e.textContent || '').trim().slice(0, 40)).slice(0, 10),
    images: document.querySelectorAll('.article img').length,
    broken: [...document.querySelectorAll('.article img')]   // not the empty lightbox
      .filter((i) => i.loading !== 'lazy' && i.complete && !i.naturalWidth).map((i) => i.src),
  };
}
"""


def main():
    out_path, cards = sys.argv[1], sys.argv[2:]
    result, bad = {}, 0
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel="chrome")
        for card in cards:
            slug = card.split("/")[1]
            result[slug] = {}
            for width in WIDTHS:
                page = browser.new_page(viewport={"width": width, "height": 1000})
                page.goto(f"{BASE}/{card}/", wait_until="load")
                page.wait_for_timeout(700)
                r = page.evaluate(AUDIT)
                page.close()
                result[slug][str(width)] = r
                found = {k: r[k] for k in ("labelOverlaps", "snOverlaps", "snLabel", "snBody",
                                           "wide", "broken") if r[k]}
                if r["hScroll"]:
                    found["hScroll"] = r["docWidth"]
                bad += len(found)
                print(slug, width, f"{r['labels']} labels, {r['sidenotes']} sidenotes",
                      json.dumps(found, ensure_ascii=False)[:400] if found else "clean")
        browser.close()
    with open(out_path, "w") as f:
        json.dump(result, f, indent=1, ensure_ascii=False)
    print("findings:", bad)


main()
