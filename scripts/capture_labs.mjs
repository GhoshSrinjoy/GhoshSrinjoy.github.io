// Takes the pictures of the playgrounds that the site shows, from the playgrounds themselves: one per color theme,
// without panels. Each playground's page gets a wide one. The cards get their own with larger text and marks, because
// a wide picture shrunk to a card has labels nobody can read. Both come in two sizes.
//
//   node scripts/capture_labs.mjs                      every playground listed below
//   node scripts/capture_labs.mjs k-means              only these
//
// Needs Node 22+ and Google Chrome (set CHROME to its path if it isn't found). Nothing is installed.
import { spawn } from 'node:child_process';
import { createServer } from 'node:http';
import { existsSync, mkdirSync, mkdtempSync, readFileSync, rmSync, statSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const OUT = path.join(ROOT, 'assets', 'labs');
const THEMES = ['aurora', 'ember', 'acid'];
// state: settings the lab opens with, in the form of a shared link. wait: milliseconds until it looks its best.
// before: optional script to run in the lab before the picture is taken.
// type: text size on the card picture in pixels (everything on the stage scales with it). card: a different script for it.
const LABS = {
  'k-means': { wait: 700, type: 24, before: 'lab.still(); lab.finishAll()' },
  'gradient-descent-visualizer': { wait: 900, type: 24, before: 'lab.setPlaying(false); lab.seek(lab.total)', card: 'lab.setPlaying(false); lab.seek(lab.total); lab.pose.zoom = 1.12; lab.redraw()' },
  'pca-dimensionality-reduction': { state: 's=penguins&z=1', wait: 700, type: 24, before: `${turnPenguins()} lab.zoom = 1.04`, card: `${turnPenguins()} lab.zoom = 1.08` },
  'decision-tree-builder': { wait: 700, type: 25, before: 'lab.still()' },
  'neural-network-playground': { wait: 700, type: 16, before: 'lab.still()' },
  'attention-visualization': { wait: 500, type: 25, before: "lab.openScene(lab.sceneOf('tie')); lab.still()" },
  'manifold-learning-visualizer': { wait: 600, type: 24, before: 'lab.still(); lab.finishAll(); lab.seek(0)' },
};
// The flat map, seen from above at an angle, with the cloud still standing on it.
function turnPenguins() { return 'lab.still(); lab.facing = lab.after(lab.spun(0, 1, 0, .55), lab.after(lab.spun(1, 0, 0, -.62), lab.facingMap("12")));'; }
// Every file is `<slug>-<theme><suffix>.webp` and `width * density * scale` pixels wide.
// The page's photo is so wide because it has to fit on a laptop's first screen, below the heading. A low window still
// crops it, by up to a quarter of its height, so `air` keeps the subject away from the upper and lower edge.
const PICTURES = [
  { width: 1440, height: 626, density: 5 / 3, air: '3.8em 2.4em', files: [{ suffix: '', scale: 1, quality: 80 }, { suffix: '-small', scale: .6, quality: 80 }] },
  { width: 1280, height: 800, density: 5 / 4, files: [{ suffix: '-card', scale: 1, quality: 80 }, { suffix: '-card-small', scale: .5, quality: 80 }], isCard: true },
];

const sleep = ms => new Promise(resolve => setTimeout(resolve, ms));
const TYPES = { '.html': 'text/html', '.css': 'text/css', '.js': 'text/javascript', '.svg': 'image/svg+xml', '.woff2': 'font/woff2', '.webp': 'image/webp', '.png': 'image/png', '.json': 'application/json' };
const FRAME = `<!doctype html><style>html,body{margin:0;background:#07080e}iframe{display:block;width:100vw;height:100vh;border:0}</style><iframe></iframe>`;
const server = createServer((request, response) => {
  const url = new URL(request.url, 'http://localhost');
  if (url.pathname === '/__frame') { response.setHeader('content-type', 'text/html'); response.end(FRAME); return; }
  const file = path.join(ROOT, decodeURIComponent(url.pathname));
  if (!file.startsWith(ROOT) || !existsSync(file) || !statSync(file).isFile()) { response.statusCode = 404; response.end(); return; }
  response.setHeader('content-type', TYPES[path.extname(file)] || 'application/octet-stream'); response.end(readFileSync(file));
});
await new Promise(resolve => server.listen(0, '127.0.0.1', resolve));
const base = `http://127.0.0.1:${server.address().port}`;

const chrome = [process.env.CHROME, 'C:/Program Files/Google/Chrome/Application/chrome.exe', 'C:/Program Files (x86)/Google/Chrome/Application/chrome.exe', '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', '/usr/bin/google-chrome', '/usr/bin/chromium'].find(p => p && existsSync(p));
if (!chrome) { console.error('Google Chrome was not found. Set CHROME to its path.'); process.exit(1); }
const profile = mkdtempSync(path.join(tmpdir(), 'capture-')), port = 9400 + Math.floor(Math.random() * 500);
const browser = spawn(chrome, ['--headless=new', `--remote-debugging-port=${port}`, `--user-data-dir=${profile}`, '--no-first-run', '--hide-scrollbars', '--force-color-profile=srgb', '--ignore-gpu-blocklist', '--disable-background-timer-throttling', '--disable-renderer-backgrounding', '--disable-backgrounding-occluded-windows', 'about:blank'], { stdio: 'ignore' });

// Every tab gets a window of its own: a tab behind another one may never draw the frame that a picture waits for.
async function openTab() {
  for (let i = 0; ; i++) {
    try { const browserAddress = (await (await fetch(`http://127.0.0.1:${port}/json/version`)).json()).webSocketDebuggerUrl, { send } = await connect(browserAddress); return await connect(`ws://127.0.0.1:${port}/devtools/page/${(await send('Target.createTarget', { url: 'about:blank', newWindow: true })).targetId}`, true); }
    catch (error) { if (i > 80) throw error; }
    await sleep(150);
  }
}
async function connect(address, isPage = false) {
  const socket = new WebSocket(address); await new Promise((ok, bad) => { socket.onopen = ok; socket.onerror = bad; });
  let id = 0; const waiting = new Map(), problems = [];
  socket.onmessage = event => { const m = JSON.parse(event.data); if (m.method === 'Runtime.exceptionThrown') problems.push(m.params.exceptionDetails.exception?.description?.split('\n')[0] || m.params.exceptionDetails.text); if (!m.id) return; const w = waiting.get(m.id); waiting.delete(m.id); if (m.error) w.bad(new Error(m.error.message)); else w.ok(m.result); };
  const send = (method, params = {}) => new Promise((ok, bad) => { const n = ++id; waiting.set(n, { ok, bad }); socket.send(JSON.stringify({ id: n, method, params })); setTimeout(() => bad(new Error(`${method} got no answer for a minute`)), 60000).unref(); });
  const run = async expression => { const r = await send('Runtime.evaluate', { expression, awaitPromise: true, returnByValue: true }); if (r.exceptionDetails) throw new Error(r.exceptionDetails.exception?.description || r.exceptionDetails.text); return r.result.value; };
  if (isPage) { await send('Page.enable'); await send('Runtime.enable'); }
  return { send, run, problems };
}
const wanted = process.argv.slice(2), unknown = wanted.filter(slug => !LABS[slug]);
if (unknown.length) console.error(`Not in the LABS list of this script: ${unknown.join(', ')}`);
const list = wanted.length ? wanted.filter(slug => LABS[slug]) : Object.keys(LABS), notes = [], failed = [];
try {
  mkdirSync(OUT, { recursive: true });
  // One tab per theme, side by side.
  await Promise.all(THEMES.map(async theme => {
    const { send, run, problems } = await openTab();
    for (const slug of list) for (const { width, height, density, air, files, isCard } of PICTURES) {
      const lab = LABS[slug], script = isCard && lab.card || lab.before;
      await send('Emulation.setDeviceMetricsOverride', { width, height, deviceScaleFactor: density, mobile: false });
      await send('Page.bringToFront'); await send('Page.navigate', { url: `${base}/__frame` }); await sleep(300); problems.length = 0;
      // In a frame, because that is how visitors see it. motion=off skips the opening animation.
      await run(`new Promise(ok => { const f = document.querySelector('iframe'); f.onload = ok; f.src = '/labs/${slug}.html?motion=off&panels=none&theme=${theme}&room=${height}#${lab.state || ''}'; })`);
      await sleep(600);
      const look = isCard ? { fontSize: `${lab.type}px` } : { padding: air };
      await run(`Object.assign(frames[0].document.querySelector('.studio').style, ${JSON.stringify(look)}); void frames[0].dispatchEvent(new Event('resize'))`); await sleep(500);
      if (script) await run(`void frames[0].eval(${JSON.stringify(script)})`);
      await sleep(lab.wait);
      for (const { suffix, scale, quality } of files) {
        const { data } = await send('Page.captureScreenshot', { format: 'webp', quality, clip: { x: 0, y: 0, width, height, scale } });
        const file = path.join(OUT, `${slug}-${theme}${suffix}.webp`); writeFileSync(file, Buffer.from(data, 'base64')); notes.push(`${path.relative(ROOT, file)}  ${Math.round(statSync(file).size / 1024)} KB`);
      }
      if (problems.length) failed.push(`${slug} (${theme}): ${problems[0]}`);
    }
  }));
  console.log(notes.sort().join('\n')); if (failed.length) console.error(`Errors in the playgrounds:\n${failed.join('\n')}`);
} finally { browser.kill(); server.close(); await sleep(400); try { rmSync(profile, { recursive: true, force: true }); } catch { /* Chrome may hold a lock for a moment; it is a temp folder. */ } }
process.exit(unknown.length || failed.length ? 1 : 0);
