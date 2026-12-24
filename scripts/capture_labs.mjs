// Takes the pictures of the playgrounds that the site shows, from the playgrounds themselves: one per color theme,
// without panels, large for the page of the playground and small for the cards.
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
const LABS = {
  'k-means': { wait: 700, before: 'lab.still(); lab.finishAll()' },
  'gradient-descent-visualizer': { wait: 900, before: 'lab.setPlaying(false); lab.seek(lab.total)' },
  'pca-dimensionality-reduction': { state: 's=penguins&z=1', wait: 700, before: 'lab.still(); lab.facing = lab.after(lab.spun(0, 1, 0, .55), lab.after(lab.spun(1, 0, 0, -.62), lab.facingMap("12"))); lab.zoom = .84' },
  'decision-tree-builder': { wait: 700, before: 'lab.still()' },
  'neural-network-playground': { wait: 700, before: 'lab.still()' },
  'attention-visualization': { wait: 500, before: "lab.openScene(lab.sceneOf('tie')); lab.still()" },
  'manifold-learning-visualizer': { wait: 600, before: 'lab.still(); lab.finishAll(); lab.seek(0)' },
};
const WIDTH = 1280, HEIGHT = 720, DENSITY = 1.5, SIZES = [['', 1, 82], ['-small', .5, 78]];

const sleep = ms => new Promise(resolve => setTimeout(resolve, ms));
const TYPES = { '.html': 'text/html', '.css': 'text/css', '.js': 'text/javascript', '.svg': 'image/svg+xml', '.woff2': 'font/woff2', '.webp': 'image/webp', '.png': 'image/png', '.json': 'application/json' };
const FRAME = `<!doctype html><style>html,body{margin:0;background:#07080e}iframe{display:block;width:${WIDTH}px;height:${HEIGHT}px;border:0}</style><iframe></iframe>`;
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
const browser = spawn(chrome, ['--headless=new', `--remote-debugging-port=${port}`, `--user-data-dir=${profile}`, '--no-first-run', '--hide-scrollbars', '--force-color-profile=srgb', '--ignore-gpu-blocklist', 'about:blank'], { stdio: 'ignore' });

async function openTab() {
  for (let i = 0; ; i++) {
    try { const page = await (await fetch(`http://127.0.0.1:${port}/json/new?about:blank`, { method: 'PUT' })).json(); if (page.webSocketDebuggerUrl) return connect(page.webSocketDebuggerUrl); }
    catch (error) { if (i > 80) throw error; }
    await sleep(150);
  }
}
async function connect(address) {
  const socket = new WebSocket(address); await new Promise((ok, bad) => { socket.onopen = ok; socket.onerror = bad; });
  let id = 0; const waiting = new Map();
  socket.onmessage = event => { const m = JSON.parse(event.data); if (!m.id) return; const w = waiting.get(m.id); waiting.delete(m.id); if (m.error) w.bad(new Error(m.error.message)); else w.ok(m.result); };
  const send = (method, params = {}) => new Promise((ok, bad) => { const n = ++id; waiting.set(n, { ok, bad }); socket.send(JSON.stringify({ id: n, method, params })); });
  const run = async expression => { const r = await send('Runtime.evaluate', { expression, awaitPromise: true, returnByValue: true }); if (r.exceptionDetails) throw new Error(r.exceptionDetails.exception?.description || r.exceptionDetails.text); return r.result.value; };
  await send('Page.enable'); await send('Emulation.setDeviceMetricsOverride', { width: WIDTH, height: HEIGHT, deviceScaleFactor: DENSITY, mobile: false });
  return { send, run };
}
const wanted = process.argv.slice(2), unknown = wanted.filter(slug => !LABS[slug]);
if (unknown.length) console.error(`Not in the LABS list of this script: ${unknown.join(', ')}`);
const list = wanted.length ? wanted.filter(slug => LABS[slug]) : Object.keys(LABS), notes = [];
try {
  mkdirSync(OUT, { recursive: true });
  // One tab per theme, side by side.
  await Promise.all(THEMES.map(async theme => {
    const { send, run } = await openTab();
    for (const slug of list) {
      const lab = LABS[slug]; await send('Page.bringToFront'); await send('Page.navigate', { url: `${base}/__frame` }); await sleep(300);
      // In a frame, because that is how visitors see it. motion=off skips the opening animation.
      await run(`new Promise(ok => { const f = document.querySelector('iframe'); f.onload = ok; f.src = '/labs/${slug}.html?motion=off&panels=none&theme=${theme}&room=${HEIGHT}#${lab.state || ''}'; })`);
      await sleep(600); if (lab.before) await run(`frames[0].eval(${JSON.stringify(lab.before)})`); await sleep(lab.wait);
      for (const [suffix, scale, quality] of SIZES) {
        const { data } = await send('Page.captureScreenshot', { format: 'webp', quality, clip: { x: 0, y: 0, width: WIDTH, height: HEIGHT, scale } });
        const file = path.join(OUT, `${slug}-${theme}${suffix}.webp`); writeFileSync(file, Buffer.from(data, 'base64')); notes.push(`${path.relative(ROOT, file)}  ${Math.round(statSync(file).size / 1024)} KB`);
      }
    }
  }));
  console.log(notes.sort().join('\n'));
} finally { browser.kill(); server.close(); await sleep(400); try { rmSync(profile, { recursive: true, force: true }); } catch { /* Chrome may hold a lock for a moment; it is a temp folder. */ } }
process.exit(unknown.length ? 1 : 0);
