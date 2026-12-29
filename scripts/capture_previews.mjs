// Takes the pictures that appear when someone shares a link to the site (1200 x 630): the playground or project itself,
// the heading of its page, and the site's address. scripts/build.py names them in the pages.
//
//   node scripts/capture_previews.mjs                       all of them
//   node scripts/capture_previews.mjs k-means spaces        only these
//
// Headings come from the built pages, and the picture of spaces/ shows the card photos. So run scripts/build.py and, if
// a playground looks different, scripts/capture_labs.mjs first. stage.mjs says what this needs to run.
import { readFileSync } from 'node:fs';
import path from 'node:path';
import { LABS, openBrowser, ROOT, walkStep } from './stage.mjs';

// What a visitor sees first after following the link.
const THEME = 'aurora', SIZE = { width: 1200, height: 630 };
// One entry per page, by its address. title: 'left' of the subject, or on 'top' of a wide one.
// For a playground, room is what the title leaves it (as padding) and type its text size in pixels. hide and more are
// a selector and a script for the playground. Other pages bring their own html.
const PREVIEWS = {
  'spaces/gradient-descent-visualizer': { title: 'left', room: '26px 30px 26px 390px', type: 19, hide: '#height' },
  'spaces/neural-network-playground': { title: 'top', room: '142px 56px 100px', type: 14 },
  'spaces/k-means': { title: 'left', room: '10px 10px 10px 440px', type: 22 },
  'spaces/pca-dimensionality-reduction': { title: 'left', room: '20px 0 20px 480px', type: 20, more: 'lab.zoom = 1.24' },
  'spaces/decision-tree-builder': { title: 'top', room: '134px 30px 88px', type: 22 },
  'spaces/manifold-learning-visualizer': { title: 'left', room: '30px 20px 30px 460px', type: 20 },
  'spaces/attention-visualization': { title: 'top', room: '130px 30px 110px', type: 24 },
  'spaces': { title: 'left', html: `<div class="wall">${['gradient-descent-visualizer', 'k-means', 'neural-network-playground', 'manifold-learning-visualizer', 'decision-tree-builder', 'pca-dimensionality-reduction'].map(slug => `<img src="/assets/labs/${slug}-${THEME}-card.webp">`).join('')}</div>` },
  'projects/pdf-chat': { title: 'left', html: '<img class="window" style="width:730px" src="/assets/projects/pdf-chat-card.webp">' },
  'projects/overleaf-mcp': { title: 'left', html: '<img class="window" src="/assets/projects/overleaf-mcp.webp">' },
  'projects/ghost-job-radar': { title: 'left', html: '<div class="radar"><img src="/assets/projects/ghost-job-radar.webp"></div>' },
  // heading: a smaller size in pixels for a long name. step: a step of the page's walkthrough, without its explanations. lines keeps a part of a terminal or file.
  'projects/kala': { title: 'left', html: '<img class="window" src="/assets/projects/kala-week.webp">' },
  'projects/hushed': { title: 'left', step: 3, lines: [5, 14] },
  'projects/news-bot': { title: 'left', html: '<img class="window" style="width:730px" src="/assets/projects/news-bot.webp">' },
  'projects/structlens': { title: 'left', html: '<img class="window" src="/assets/projects/structlens-graph.webp">' },
  'projects/chatroom': { title: 'left', html: '<img class="window" src="/assets/projects/chatroom-plan.webp">' },
  'projects/youtube-downloader': { title: 'left', heading: 76, html: '<img class="window" style="width:730px" src="/assets/projects/ytdl-queue.webp">' },
  'projects/tadpole': { title: 'left', step: 3 },
  'projects/imgedit': { title: 'left', html: '<img class="window" src="/assets/projects/imgedit-color.webp">' },
  'projects/universal-report-generator': { title: 'left', html: '<iframe class="window" style="inset:96px auto auto 438px;width:980px;height:700px" src="/assets/projects/report-training.html"></iframe>' },
  'projects/vegg': { title: 'left', step: 1 },
  'projects/web-search-mcp': { title: 'left', heading: 76, step: 3 },
  'projects/dev-on-demand': { title: 'left', heading: 76, step: 4 },
  'projects/summarizeflow': { title: 'left', heading: 66, html: '<div class="bubble"><i></i><i></i></div>' },
  'projects/sensation': { title: 'left', heading: 76, html: '<style>.credit{top:16px;bottom:auto}</style><img style="position:absolute;top:0;left:224px;width:1202px;max-width:none;height:auto" src="/assets/projects/sensation-warning.webp"><i style="position:absolute;inset:0 auto 0 0;width:490px;background:linear-gradient(90deg,#07080e 72%,transparent)"></i>', credit: 'Video: James East, CC BY 3.0' },
  'projects/deepseek-ocr-docker': { title: 'left', heading: 76, step: 1 },
  // credit: whose map or picture it is, if that has to be said.
  'projects/sat-seg': { title: 'left', html: '<img class="window" style="top:0;left:420px;width:780px;border:0;border-radius:0;margin-top:-120px" src="/assets/projects/sat-seg-found.webp">', credit: 'Photo: Geoportal Berlin' },
  // An article shows its first chart. rows is how many bars of a long one there is room for.
  'articles/gguf-quantization-levels': { title: 'left', chart: true },
  'articles/why-llms-always-pick-7': { title: 'left', chart: true },
  'articles/how-to-spot-a-ghost-job': { title: 'left', chart: true, rows: 9 },
};

function previewPage(address, { title, heading: size, chart, step, lines, credit, rows = 99, html = '<iframe></iframe>' }) {
  const page = readFileSync(path.join(ROOT, address, 'index.html'), 'utf-8');
  if (step) html = walkStep(page, step, lines);
  if (chart) html = `<div class="first-chart"><style>.bars li:nth-child(n+${rows + 1}){display:none}</style>${page.match(/<div class="chart-frame surface">.*?<\/div>(?=<figcaption>)/s)[0]}</div>`;
  const heading = page.match(/<h1[^>]*>(.*?)<\/h1>/s)[1].replace(/<(?!\/?em\b)[^>]+>/g, '');
  // "Overleaf MCP: Connect AI Assistants to Overleaf | Srinjoy Ghosh": a project's name needs the part in the middle.
  const about = address.startsWith('projects/') ? `<p>${page.match(/<title>[^:<]+: ([^|<]+) \|/)[1]}</p>` : '';
  const invitation = about || chart ? '' : `<span class="pill">Try ${address === 'spaces' ? 'them' : 'it'} in your browser</span>`;
  return `<!doctype html><html lang="en" class="js" data-motion="off" data-theme="${THEME}"><head><meta charset="utf-8"><link rel="stylesheet" href="/assets/styles.css"><style>
html,body{margin:0;width:1200px;height:630px;overflow:hidden;background:#07080e}
iframe{position:absolute;inset:0;width:100%;height:100%;border:0}
.over{position:absolute;inset:0;display:flex;flex-direction:column;padding:50px 56px}
.over.left{background:linear-gradient(90deg,rgba(6,7,13,.94),rgba(6,7,13,.82) 26%,rgba(6,7,13,.36) 44%,transparent 58%)}
.over.top{background:linear-gradient(rgba(6,7,13,.9),rgba(6,7,13,.7) 20%,transparent 36%)}
h1{margin:0;font:600 86px/.96 var(--sans);letter-spacing:-.055em;color:#f4f3ef;text-wrap:balance}
h1 em{white-space:nowrap;padding:.08em .14em .28em .04em;margin:-.08em -.14em -.28em -.04em;background:var(--grad);-webkit-background-clip:text;background-clip:text;color:transparent}
.left h1{max-width:520px}
.top h1{font-size:61px;white-space:nowrap}
.over p{max-width:330px;margin:30px 0 0;font:400 32px/1.25 var(--sans);letter-spacing:-.02em;color:#c9c8d2}
footer{display:flex;align-items:center;justify-content:space-between;margin-top:auto;font:500 23px/1 var(--mono);letter-spacing:-.02em;color:#c9c8d2}
.left footer{flex-direction:column;align-items:flex-start;gap:20px}
.top .pill{order:1}
.pill{display:flex;align-items:center;gap:12px;padding:13px 22px;border:1px solid rgba(255,255,255,.2);border-radius:99px;background:rgba(6,7,13,.6);font-size:21px}
.pill::before{content:'';width:9px;height:9px;border-radius:50%;background:var(--a3)}
.site{display:flex;align-items:center;gap:14px}
.wall{position:absolute;top:-80px;left:520px;width:900px;display:grid;grid-template-columns:1fr 1fr;gap:18px;rotate:-7deg}
.wall img{width:100%;height:auto;box-sizing:border-box;border:1px solid rgba(255,255,255,.14);border-radius:18px}
.wall + .left{background:linear-gradient(90deg,rgba(6,7,13,.96) 34%,rgba(6,7,13,.5) 48%,transparent 60%)}
.wall + .left h1{font-size:72px}
.window{position:absolute;top:96px;left:438px;width:860px;height:auto;border:1px solid rgba(255,255,255,.2);border-radius:14px;box-shadow:0 0 120px rgba(74,179,255,.22)}
.window + .left{background:none}
.window + .left h1{max-width:400px}
.first-chart{position:absolute;top:0;right:0;bottom:0;width:690px;display:grid;align-items:center;padding-right:44px;box-sizing:border-box}
.first-chart .chart-frame{padding:26px 28px;background:#0d0e16}
.first-chart h3{margin-bottom:18px;font-size:22px}
.first-chart .heat th:first-child{width:130px}
.first-chart .heat td{height:52px;font-size:17px}
.first-chart .heat tbody th{font-size:17px}
.first-chart .bars{gap:15px}
.first-chart .bars li{grid-template-columns:200px 1fr 5.4em;font-size:19px}
.first-chart .bars b{font-size:18px}
.first-chart + .left{background:none}
.first-chart + .left h1{max-width:410px;font-size:70px;line-height:1}
.one-step{position:absolute;inset:0 0 0 420px}
.one-step section.walk{width:auto;max-width:none;margin:0;padding:0}
.one-step .walk .walk-box{display:block;height:630px;--sh:630px;--pad:34px;padding:0;border:0;border-radius:0;background:none;box-shadow:none;backdrop-filter:none}
.one-step .walk .walk-screen{position:absolute;inset:0;border-radius:0;box-shadow:none;background:none}
.one-step :is(.walk-head,.walk-name,.walk-text,.walk-note,.walk-tips,.walk-spot:not(.is-box)){display:none!important}
.one-step + .left{background:none}
.one-step + .left h1{max-width:380px}
.credit{position:absolute;right:16px;bottom:16px;padding:7px 12px;border-radius:8px;background:rgba(6,7,13,.8);font:400 17px/1 var(--sans);color:#e8e6ee}
.bubble{position:absolute;inset:0;background:radial-gradient(70% 90% at 100% 0,#231c4d,transparent 70%),radial-gradient(60% 80% at 40% 110%,#0b3145,transparent 70%),#07080e}
.bubble i{position:absolute;background:url(/assets/projects/summarizeflow.webp) right top/auto 100% no-repeat}
.bubble i:first-child{left:566px;top:26px;width:620px;height:942px}
.bubble i + i{left:396px;top:372px;width:200px;height:200px;background:url(/assets/projects/summarizeflow-folder.webp) -484px -780px/1760px auto no-repeat}
.bubble + .left{background:none}
.bubble + .left h1{max-width:440px}
.bubble + .left p{max-width:400px}
.radar{position:absolute;inset:0;background:#0b1a2b}
.radar img{position:absolute;top:-189px;left:446px;width:830px;height:auto}
</style></head><body>${html}<div class="over ${title}"><h1${size ? ` style="font-size:${size}px"` : ''}>${heading}</h1>${about}<footer>${invitation}<span class="site"><span class="brand-mark">SG</span>ghoshsrinjoy.github.io</span></footer></div>${credit ? `<small class="credit">${credit}</small>` : ''}</body></html>`;
}

const name = address => path.posix.basename(address), wanted = process.argv.slice(2), all = Object.keys(PREVIEWS);
const unknown = wanted.filter(w => !all.some(address => name(address) === w));
if (unknown.length) console.error(`Not in the PREVIEWS list of this script: ${unknown.join(', ')}`);
const list = all.filter(address => !wanted.length || wanted.includes(name(address))), notes = [], failed = [];
const browser = await openBrowser(Object.fromEntries(list.map(address => [`/__preview/${name(address)}`, previewPage(address, PREVIEWS[address])])));
try {
  await Promise.all([1, 2, 3].map(async () => {
    const tab = await browser.openTab();
    for (let address; (address = list.shift());) {
      const { room, type, hide, more } = PREVIEWS[address], slug = name(address);
      await tab.open(`/__preview/${slug}`, SIZE);
      if (LABS[slug]) await tab.showLab(slug, { theme: THEME, style: { padding: room, fontSize: `${type}px` }, close: true, hide, more });
      notes.push(await tab.save(path.join(ROOT, 'assets', 'previews', `${slug}.jpg`), { quality: 90 }));
      if (tab.problems.length) failed.push(`${slug}: ${tab.problems[0]}`);
    }
  }));
  console.log(notes.sort().join('\n')); if (failed.length) console.error(`Script errors:\n${failed.join('\n')}`);
} finally { await browser.close(); }
process.exit(unknown.length || failed.length ? 1 : 0);
