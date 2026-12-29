// Takes the pictures on the project cards (960 x 600): a close-up of the app itself, or one step from the project's page.
//
//   node scripts/capture_cards.mjs                all of them
//   node scripts/capture_cards.mjs kala vegg      only these
//
// Steps come from the built pages, so run scripts/build.py first, and once more if a project gets its first picture.
// stage.mjs says what this needs to run.
import { readFileSync } from 'node:fs';
import path from 'node:path';
import { openBrowser, ROOT, walkStep } from './stage.mjs';

const SIZE = { width: 480, height: 300, density: 2 }, THEMES = ['aurora', 'ember', 'acid'];
// from: left edge, top edge, and width of the part of a picture in assets/projects/ that fills the card, in its pixels.
// step: a step of the walkthrough, in the colors of every theme. lines keeps a part of a terminal or file, type is its
// text size in pixels and line the height of a line. credit: whose picture it is, if that has to be said.
const CARDS = {
  'pdf-chat': { file: 'pdf-chat.webp', from: [640, 52, 976] },
  'kala': { file: 'kala-week.webp', from: [420, 84, 1080] },
  'overleaf-mcp': { file: 'overleaf-mcp.webp', from: [350, 0, 1310] },
  'ghost-job-radar': { file: 'ghost-job-radar.webp', from: [52, 318, 860] },
  'tadpole': { step: 3 },
  'imgedit': { html: '<img style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover" src="/assets/projects/imgedit-photo.webp"><div style="position:absolute;inset:0;clip-path:inset(0 0 0 50%);background:repeating-conic-gradient(#1b1d27 0 25%,#12141c 0 50%) 0 0/22px 22px"><img style="width:100%;height:100%;object-fit:cover" src="/assets/projects/imgedit-cutout.webp"></div><i style="position:absolute;inset:0 auto 0 calc(50% - 1px);width:2px;background:#fff"></i>' },
  'chatroom': { file: 'chatroom-plan.webp', from: [120, 180, 1250] },
  'youtube-downloader': { file: 'ytdl-queue.webp', from: [0, 0, 1061] },
  'vegg': { step: 6 },
  'structlens': { file: 'structlens-graph.webp', from: [60, 64, 1130] },
  'hushed': { step: 3, lines: [5, 14] },
  'universal-report-generator': { html: '<iframe style="width:960px;height:600px;border:0;transform:scale(.5);transform-origin:0 0" src="/assets/projects/report-training.html"></iframe>' },
  'sat-seg': { file: 'sat-seg-found.webp', from: [0, 200, 956], credit: 'Photo: Geoportal Berlin' },
  'dev-on-demand': { step: 1 },
  'deepseek-ocr-docker': { step: 3, line: 2.2 },
  'web-search-mcp': { step: 3 },
  'summarizeflow': { html: '<div style="position:absolute;inset:0;background:radial-gradient(70% 90% at 100% 0,#2a2259,transparent 70%),radial-gradient(70% 90% at 0 100%,#0d3a52,transparent 70%),#07080e"></div><i style="position:absolute;left:96px;top:6px;width:380px;height:577px;background:url(/assets/projects/summarizeflow.webp) right top/auto 100% no-repeat"></i><i style="position:absolute;left:2px;top:164px;width:114px;height:114px;background:url(/assets/projects/summarizeflow-folder.webp) -276px -445px/1005px auto no-repeat"></i>' },
  'news-bot': { file: 'news-bot.webp', from: [0, 0, 1200] },
  'sensation': { html: '<style>.credit{top:8px;bottom:auto}</style><img style="position:absolute;left:-72px;bottom:0;width:624px;max-width:none" src="/assets/projects/sensation-warning.webp">', credit: 'Video: James East, CC BY 3.0' },
};

function cardPage(slug, theme, { file, from, html, step, lines, type = 13.5, line = 1.62, credit }) {
  if (step) html = walkStep(readFileSync(path.join(ROOT, 'projects', slug, 'index.html'), 'utf-8'), step, lines);
  if (file) html = `<img style="position:absolute;max-width:none;width:calc(100% * var(--full) / ${from[2]});left:calc(-100% * ${from[0]} / ${from[2]});top:calc(-1px * ${from[1] * SIZE.width / from[2]})" src="/assets/projects/${file}" onload="this.style.setProperty('--full', this.naturalWidth)">`;
  return `<!doctype html><html lang="en" class="js" data-motion="off" data-theme="${theme}"><head><meta charset="utf-8"><link rel="stylesheet" href="/assets/styles.css"><style>
html,body{margin:0;width:${SIZE.width}px;height:${SIZE.height}px;overflow:hidden;background:#07080e}
.one-step section.walk{width:auto;max-width:none;margin:0;padding:0}
.one-step .walk .walk-box{display:block;height:${SIZE.height}px;--sh:${SIZE.height}px;--pad:0px;padding:0;border:0;border-radius:0;background:none;box-shadow:none;backdrop-filter:none}
.one-step .walk .walk-screen{position:absolute;inset:0;height:auto;border-radius:0;box-shadow:none}
.one-step :is(.walk-head,.walk-name,.walk-text,.walk-note,.walk-tips,.walk-options,.walk-spot:not(.is-box)){display:none!important}
.one-step .walk :is(.walk-window,.walk-chart,.walk-table){width:100%;height:100%;max-height:none;border-radius:0;box-shadow:none}
.one-step .walk .walk-window pre{flex:1;padding:18px 20px;overflow:hidden;font-size:${type}px;line-height:${line}}
.one-step .walk .walk-window .ln{padding:0;text-indent:0;white-space:pre}
.one-step .walk .walk-shot{--z:1!important;--fx:56!important;--fy:50!important;width:100%;height:100%;border-radius:0;box-shadow:none}
.one-step .walk .walk-flow{padding:22px 24px;box-sizing:border-box}
.one-step .walk .walk-node b{font-size:14.5px}
.one-step .walk .walk-icon{width:42px}
.credit{position:absolute;right:8px;bottom:8px;padding:4px 7px;border-radius:5px;background:rgba(6,7,13,.8);font:400 9.5px/1 var(--sans);color:#e8e6ee}
</style></head><body>${html}${credit ? `<small class="credit">${credit}</small>` : ''}</body></html>`;
}

const wanted = process.argv.slice(2), unknown = wanted.filter(slug => !CARDS[slug]);
if (unknown.length) console.error(`Not in the CARDS list of this script: ${unknown.join(', ')}`);
const list = Object.entries(CARDS).filter(([slug]) => !wanted.length || wanted.includes(slug))
  .flatMap(([slug, card]) => (card.step ? THEMES : ['']).map(theme => ({ name: `${slug}-card${theme && `-${theme}`}`, html: cardPage(slug, theme || THEMES[0], card) })));
const notes = [], failed = [], browser = await openBrowser(Object.fromEntries(list.map(card => [`/__card/${card.name}`, card.html])));
try {
  await Promise.all([1, 2, 3].map(async () => {
    const tab = await browser.openTab();
    for (let card; (card = list.shift());) {
      await tab.open(`/__card/${card.name}`, SIZE);
      notes.push(await tab.save(path.join(ROOT, 'assets', 'projects', `${card.name}.webp`), { quality: 86 }));
      if (tab.problems.length) failed.push(`${card.name}: ${tab.problems[0]}`);
    }
  }));
  console.log(notes.sort().join('\n')); if (failed.length) console.error(`Script errors:\n${failed.join('\n')}`);
} finally { await browser.close(); }
process.exit(unknown.length || failed.length ? 1 : 0);
