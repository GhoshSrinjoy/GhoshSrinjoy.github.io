// Takes the pictures of the playgrounds that the site shows, from the playgrounds themselves: one per color theme,
// without panels. Each playground's page gets a wide one. The cards get their own with larger text and marks, because
// a wide picture shrunk to a card has labels nobody can read. Both come in two sizes.
//
//   node scripts/capture_labs.mjs                      every playground listed in stage.mjs
//   node scripts/capture_labs.mjs k-means              only these
//
// What a playground shows in its picture is set in stage.mjs, which also says what this needs to run.
import path from 'node:path';
import { LABS, openBrowser, ROOT } from './stage.mjs';

const THEMES = ['aurora', 'ember', 'acid'];
// Text size on the card picture in pixels. Everything on the stage scales with it.
const TYPE = { 'decision-tree-builder': 25, 'neural-network-playground': 16, 'attention-visualization': 25 }, USUAL_TYPE = 24;
// Every file is `<slug>-<theme><suffix>.webp` and `width * density * scale` pixels wide.
// The page's photo is so wide because it has to fit on a laptop's first screen, below the heading. A low window still
// crops it, by up to a quarter of its height, so `air` keeps the subject away from the upper and lower edge.
const PICTURES = [
  { width: 1440, height: 626, density: 5 / 3, air: '3.8em 2.4em', files: [{ suffix: '', scale: 1, quality: 80 }, { suffix: '-small', scale: .6, quality: 80 }] },
  { width: 1280, height: 800, density: 5 / 4, files: [{ suffix: '-card', scale: 1, quality: 80 }, { suffix: '-card-small', scale: .5, quality: 80 }], isCard: true },
];

const wanted = process.argv.slice(2), unknown = wanted.filter(slug => !LABS[slug]);
if (unknown.length) console.error(`Not in the LABS list of stage.mjs: ${unknown.join(', ')}`);
const list = wanted.length ? wanted.filter(slug => LABS[slug]) : Object.keys(LABS), notes = [], failed = [];
const browser = await openBrowser({ '/__frame': `<!doctype html><style>html,body{margin:0;background:#07080e}iframe{display:block;width:100vw;height:100vh;border:0}</style><iframe></iframe>` });
try {
  // One tab per theme, side by side.
  await Promise.all(THEMES.map(async theme => {
    const tab = await browser.openTab();
    for (const slug of list) for (const { width, height, density, air, files, isCard } of PICTURES) {
      await tab.open('/__frame', { width, height, density });
      await tab.showLab(slug, { theme, style: isCard ? { fontSize: `${TYPE[slug] || USUAL_TYPE}px` } : { padding: air }, close: isCard });
      for (const { suffix, scale, quality } of files) notes.push(await tab.save(path.join(ROOT, 'assets', 'labs', `${slug}-${theme}${suffix}.webp`), { quality, scale }));
      if (tab.problems.length) failed.push(`${slug} (${theme}): ${tab.problems[0]}`);
    }
  }));
  console.log(notes.sort().join('\n')); if (failed.length) console.error(`Errors in the playgrounds:\n${failed.join('\n')}`);
} finally { await browser.close(); }
process.exit(unknown.length || failed.length ? 1 : 0);
