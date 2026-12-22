import assert from 'node:assert/strict';
import test from 'node:test';

import { captionName, renderCard } from './markdown.js';

const alts = async (md) => {
  const { html } = await renderCard(md, {});
  return [...html.matchAll(/<img [^>]*alt="([^"]*)"/g)].map((m) => m[1]);
};
const caption = (text) => `\n\n:::caption\n${text}\n:::\n`;

test('an image is named by its caption label and first sentence', async () => {
  assert.deepEqual(
    await alts(`![](assets/figures/p106-1.png)${caption('**Figure 3.19:** Results on evals (7 tasks). Hatched bars show more.')}`),
    ['Figure 3.19: Results on evals (7 tasks).']);
  assert.deepEqual(
    await alts(`![](assets/figures/p008-1.png)${caption('**[Figure 2.1.A] Capability index.** Higher is better.')}`),
    ['[Figure 2.1.A] Capability index.']);
});

test('panels sharing a caption are numbered, across a page marker too', async () => {
  assert.deepEqual(
    await alts(`![](assets/figures/p107-1.png)\n\n<!-- p.108 -->\n\n![](assets/figures/p108-1.png)${caption('**[Figure 6.1.A] Scores.** Lower is better.')}`),
    ['[Figure 6.1.A] Scores. (image 1 of 2)', '[Figure 6.1.A] Scores. (image 2 of 2)']);
});

test('an image without a caption is named by its page', async () => {
  assert.deepEqual(await alts('![](assets/figures/p188-1.png)\n\nIn METR’s view.\n'),
    ['Figure on page 188 of the PDF']);
});

test('a decimal does not end the sentence and long names are cut at a word', () => {
  assert.equal(captionName('Figure 1: Opus 5.5 scored 0.7 here. More.'), 'Figure 1: Opus 5.5 scored 0.7 here.');
  const long = captionName(`Figure 2: ${'word '.repeat(80)}`);
  assert.ok(long.length <= 181 && long.endsWith('word…'));
});

test('the note left for a reviewed skipped image does not split its figure', async () => {
  const md = `![](assets/figures/p073-1.png)\n\n<!-- figure p073-2.png skipped: a strip of p073-6 -->\n\n![](assets/figures/p073-4.png)${caption('**[Figure 6.2.7.A] Scores.** Lower is better.')}`;
  assert.deepEqual(await alts(md),
    ['[Figure 6.2.7.A] Scores. (image 1 of 2)', '[Figure 6.2.7.A] Scores. (image 2 of 2)']);
  const { html } = await renderCard(md, {});
  assert.equal(html.match(/<figure>/g).length, 1);
  assert.match(html, /p073-1\.png[\s\S]*data-figure="p073-2\.png"[\s\S]*p073-4\.png/);
});
