// Takes the picture of each playground that its page shows before launch, from the playground itself.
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
// state: settings the lab opens with, in the form of a shared link. wait: milliseconds until it looks its best.
// before: optional script to run in the lab before the picture is taken.
const LABS = {
  'gradient-descent-visualizer': { wait: 900, before: 'lab.setPlaying(false); lab.seek(lab.total)' },
  'attention-visualization': { wait: 400, before: "lab.openScene(lab.sceneOf('tie')); lab.still()" },
  'manifold-learning-visualizer': { wait: 500, before: 'lab.still(); lab.finishAll(); lab.seek(.47)' },
};
const WIDTH = 1280, HEIGHT = 720, DENSITY = 1.5;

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

async function connect() {
  for (let i = 0; i < 80; i++) { try { const pages = await (await fetch(`http://127.0.0.1:${port}/json/list`)).json(); const page = pages.find(p => p.type === 'page'); if (page) return page.webSocketDebuggerUrl; } catch { /* still starting */ } await sleep(150); }
  throw new Error('Chrome did not start.');
}
let failed = false;
try {
  const socket = new WebSocket(await connect()); await new Promise((ok, bad) => { socket.onopen = ok; socket.onerror = bad; });
  let id = 0; const waiting = new Map();
  socket.onmessage = event => { const m = JSON.parse(event.data); if (!m.id) return; const w = waiting.get(m.id); waiting.delete(m.id); if (m.error) w.bad(new Error(m.error.message)); else w.ok(m.result); };
  const send = (method, params = {}) => new Promise((ok, bad) => { const n = ++id; waiting.set(n, { ok, bad }); socket.send(JSON.stringify({ id: n, method, params })); });
  const run = async expression => { const r = await send('Runtime.evaluate', { expression, awaitPromise: true, returnByValue: true }); if (r.exceptionDetails) throw new Error(r.exceptionDetails.exception?.description || r.exceptionDetails.text); return r.result.value; };
  await send('Page.enable'); await send('Emulation.setDeviceMetricsOverride', { width: WIDTH, height: HEIGHT, deviceScaleFactor: DENSITY, mobile: false });
  mkdirSync(OUT, { recursive: true });
  const wanted = process.argv.slice(2);
  for (const slug of wanted.length ? wanted : Object.keys(LABS)) {
    const lab = LABS[slug]; if (!lab) { console.error(`${slug}: not in the LABS list of this script`); failed = true; continue; }
    await send('Page.navigate', { url: `${base}/__frame` }); await sleep(300);
    // In a frame, because that is how visitors see it. motion=off skips the opening animation.
    await run(`new Promise(ok => { const f = document.querySelector('iframe'); f.onload = ok; f.src = '/labs/${slug}.html?motion=off&room=${HEIGHT}#${lab.state || ''}'; })`);
    await sleep(500); if (lab.before) await run(`frames[0].eval(${JSON.stringify(lab.before)})`); await sleep(lab.wait);
    const { data } = await send('Page.captureScreenshot', { format: 'webp', quality: 84 });
    const file = path.join(OUT, `${slug}.webp`); writeFileSync(file, Buffer.from(data, 'base64')); console.log(`${path.relative(ROOT, file)}  ${Math.round(statSync(file).size / 1024)} KB`);
  }
  socket.close();
} finally { browser.kill(); server.close(); await sleep(400); try { rmSync(profile, { recursive: true, force: true }); } catch { /* Chrome may hold a lock for a moment; it is a temp folder. */ } }
process.exit(failed ? 1 : 0);
