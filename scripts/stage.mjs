// What the scripts that take pictures share: a server for the site's files, a headless Chrome, and what each playground
// shows in a picture. Needs Node 22+ and Google Chrome (set CHROME to its path if it isn't found). Nothing is installed.
import { spawn } from 'node:child_process';
import { createServer } from 'node:http';
import { existsSync, mkdirSync, mkdtempSync, readFileSync, rmSync, statSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

export const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
export const sleep = ms => new Promise(resolve => setTimeout(resolve, ms));

// state: settings the lab opens with, in the form of a shared link. wait: milliseconds until it looks its best.
// before: script to run in the lab before the picture is taken. close: the same from closer up, for pictures that are
// shown small.
export const LABS = {
  'k-means': { wait: 700, before: 'lab.still(); lab.finishAll()' },
  'gradient-descent-visualizer': { wait: 900, before: 'lab.setPlaying(false); lab.seek(lab.total)', close: 'lab.setPlaying(false); lab.seek(lab.total); lab.pose.zoom = 1.12; lab.redraw()' },
  'pca-dimensionality-reduction': { state: 's=penguins&z=1', wait: 700, before: `${turnPenguins()} lab.zoom = 1.04`, close: `${turnPenguins()} lab.zoom = 1.08` },
  'decision-tree-builder': { wait: 700, before: 'lab.still()' },
  'neural-network-playground': { wait: 700, before: 'lab.still()' },
  'attention-visualization': { wait: 500, before: "lab.openScene(lab.sceneOf('tie')); lab.still()" },
  'manifold-learning-visualizer': { wait: 600, before: 'lab.still(); lab.finishAll(); lab.seek(0)' },
};
// The flat map, seen from above at an angle, with the cloud still standing on it.
function turnPenguins() { return 'lab.still(); lab.facing = lab.after(lab.spun(0, 1, 0, .55), lab.after(lab.spun(1, 0, 0, -.62), lab.facingMap("12")));'; }

/** One step of a project's walkthrough, alone. page: the HTML of the project's page. lines: which part of a terminal or file. */
export function walkStep(page, step, lines) {
  let html = page.match(/<section class="walk .*?<\/section>(?=<section class="container lab-section">)/s)[0].replace('walk-step is-on', 'walk-step'), at = 0;
  html = html.replace(/class="walk-step"/g, found => ++at === step ? 'class="walk-step is-on"' : found);
  if (lines) html = html.replace(new RegExp(`(id="step-${step}">.*?--rows:)\\d+;--cols:\\d+(.*?<code>)(.*?)(</code>)`, 's'), (_, a, b, text, c) => {
    const kept = text.match(/<span class="ln.*?<\/span>/gs).slice(lines[0] - 1, lines[1]), long = Math.max(...kept.map(line => line.replace(/<[^>]+>/g, '').replace(/&\w+;/g, '.').trimEnd().length));
    return `${a}${kept.length};--cols:${long}${b}${kept.join('')}${c}`;
  });
  return `<link rel="stylesheet" href="/assets/walk.css"><script src="/assets/walk.js" defer></script><div class="one-step">${html}</div>`;
}

const TYPES = { '.html': 'text/html', '.css': 'text/css', '.js': 'text/javascript', '.svg': 'image/svg+xml', '.woff2': 'font/woff2', '.webp': 'image/webp', '.png': 'image/png', '.jpg': 'image/jpeg', '.json': 'application/json' };

/** pages: extra addresses for the server, as { '/__frame': html }. Call close() at the end, or Chrome keeps running. */
export async function openBrowser(pages) {
  const server = createServer((request, response) => {
    const url = new URL(request.url, 'http://localhost');
    if (pages[url.pathname]) { response.setHeader('content-type', 'text/html; charset=utf-8'); response.end(pages[url.pathname]); return; }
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

  return {
    // Every tab gets a window of its own: a tab behind another one may never draw the frame that a picture waits for.
    async openTab() {
      for (let i = 0; ; i++) {
        try {
          const address = (await (await fetch(`http://127.0.0.1:${port}/json/version`)).json()).webSocketDebuggerUrl, { send } = await connect(address);
          return pageTools(await connect(`ws://127.0.0.1:${port}/devtools/page/${(await send('Target.createTarget', { url: 'about:blank', newWindow: true })).targetId}`), base);
        } catch (error) { if (i > 80) throw error; }
        await sleep(150);
      }
    },
    async close() {
      browser.kill(); server.close(); await sleep(400);
      try { rmSync(profile, { recursive: true, force: true }); } catch { /* Chrome may hold a lock for a moment; it is a temp folder. */ }
    },
  };
}

async function connect(address) {
  const socket = new WebSocket(address); await new Promise((ok, bad) => { socket.onopen = ok; socket.onerror = bad; });
  let id = 0; const waiting = new Map(), problems = [];
  socket.onmessage = event => { const m = JSON.parse(event.data); if (m.method === 'Runtime.exceptionThrown') problems.push(m.params.exceptionDetails.exception?.description?.split('\n')[0] || m.params.exceptionDetails.text); if (!m.id) return; const w = waiting.get(m.id); waiting.delete(m.id); if (m.error) w.bad(new Error(m.error.message)); else w.ok(m.result); };
  const send = (method, params = {}) => new Promise((ok, bad) => { const n = ++id; waiting.set(n, { ok, bad }); socket.send(JSON.stringify({ id: n, method, params })); setTimeout(() => bad(new Error(`${method} got no answer for a minute`)), 60000).unref(); });
  return { send, problems };
}

async function pageTools({ send, problems }, base) {
  await send('Page.enable'); await send('Runtime.enable');
  const run = async expression => { const r = await send('Runtime.evaluate', { expression, awaitPromise: true, returnByValue: true }); if (r.exceptionDetails) throw new Error(r.exceptionDetails.exception?.description || r.exceptionDetails.text); return r.result.value; };
  let size;
  return {
    problems, // script errors since the last open()
    async open(address, { width, height, density = 1 }) {
      size = { width, height };
      await send('Emulation.setDeviceMetricsOverride', { width, height, deviceScaleFactor: density, mobile: false });
      await send('Page.bringToFront'); await send('Page.navigate', { url: base + address }); await sleep(300); problems.length = 0;
      await run('document.fonts.ready.then(() => Promise.all([...document.images].map(image => image.decode()))).then(() => 0)');
    },
    /** Show a playground in the page's frame, because that is how visitors see it. motion=off skips the opening animation. */
    async showLab(slug, { theme, style, close, hide, more = '' }) {
      const lab = LABS[slug], script = close && lab.close || lab.before;
      await run(`new Promise(ok => { const f = document.querySelector('iframe'); f.onload = ok; f.src = '/labs/${slug}.html?motion=off&panels=none&theme=${theme}&room=${size.height}#${lab.state || ''}'; })`);
      await sleep(600);
      await run(`Object.assign(frames[0].document.querySelector('.studio').style, ${JSON.stringify(style)}); void frames[0].dispatchEvent(new Event('resize'))`); await sleep(500);
      if (hide) await run(`frames[0].document.querySelector(${JSON.stringify(hide)}).style.display = 'none'`);
      await run(`void frames[0].eval(${JSON.stringify(`${script}; ${more}`)})`);
      await sleep(lab.wait);
    },
    /** Save what the tab shows. The file's extension decides the format. Returns a line about the file. */
    async save(file, { quality, scale = 1 }) {
      const format = path.extname(file) === '.jpg' ? 'jpeg' : 'webp', { data } = await send('Page.captureScreenshot', { format, quality, clip: { x: 0, y: 0, ...size, scale } });
      mkdirSync(path.dirname(file), { recursive: true }); writeFileSync(file, Buffer.from(data, 'base64'));
      return `${path.relative(ROOT, file)}  ${Math.round(statSync(file).size / 1024)} KB`;
    },
  };
}
