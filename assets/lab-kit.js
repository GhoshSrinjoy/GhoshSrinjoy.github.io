/* Lab kit runtime. Load this synchronously in <head> so window.SGLab exists before a lab's own script runs.
   A lab says when it is ready, and sends its height, and its settings when the visitor asks for a link. It
   receives the theme and the height the page has to offer. */
window.SGLab = (() => {
  'use strict';
  const root = document.documentElement;
  const embedded = parent !== window;
  if (embedded) root.classList.add('is-embedded');
  const params = new URLSearchParams(location.search);
  if (params.get('panels') === 'none') root.classList.add('is-bare');

  /* --------------------------------------------------------------- Palettes */
  // Every theme brings its own data colors, and each set passes the same checks on its plot surface: lightness
  // band, chroma floor, neighbors that stay apart with color-blind and with full vision, 3:1 contrast.
  // series: which one. Assign slots in this order, never cycle past eight. Any two of the first three can touch.
  // ramp: how much, one hue from near the surface to light. pos and neg: which side of zero, from a neutral grey.
  // land: height of a surface. words: what the two sides are called, and names what each series is called, for
  // captions that name a color.
  const PALETTES = {
    aurora: {
      plot: '#0b0d18', grid: '#1b1e30', axis: '#30344e',
      series: ['#9864ff', '#01b98c', '#dc8600', '#54a4e9', '#d02f83', '#08b12e', '#be3a00', '#ff606a'],
      ramp: ['#13123a', '#27207d', '#393cae', '#4b5cd8', '#6080fa', '#86a8ff', '#b4ccfe', '#e6effe'],
      pos: ['#383838', '#664abb', '#9377ff', '#c1bbfe'], neg: ['#383838', '#895700', '#c38407', '#e5bd7e'],
      land: ['#101234', '#20215f', '#363a94', '#5464bf', '#8fa6e6'], words: { pos: 'violet', neg: 'amber' },
      names: ['violet', 'teal', 'amber', 'blue', 'pink', 'green', 'rust', 'coral'],
    },
    ember: {
      plot: '#140c10', grid: '#2a1c21', axis: '#4a333a',
      series: ['#ee6326', '#a07cff', '#00b0a0', '#c99300', '#d11c6d', '#2f8df5', '#b9303c', '#49b835'],
      ramp: ['#2b0d0a', '#630f00', '#8b2902', '#b34403', '#dc6101', '#fa8939', '#ffbc8b', '#feebda'],
      pos: ['#383838', '#a24101', '#e06d05', '#fdb175'], neg: ['#383838', '#684bb6', '#9b75f9', '#c9b7fe'],
      land: ['#220f1e', '#4a1a33', '#7d2c3d', '#b0533f', '#e39a66'], words: { pos: 'orange', neg: 'violet' },
      names: ['orange', 'violet', 'teal', 'gold', 'pink', 'blue', 'red', 'green'],
    },
    acid: {
      plot: '#0a110e', grid: '#18241e', axis: '#2c4036',
      series: ['#71b400', '#fe50ac', '#03a6fe', '#b76501', '#08977f', '#a169ff', '#c12501', '#ff5669'],
      ramp: ['#0c2309', '#133f00', '#2d5d00', '#4c7d04', '#6d9d02', '#94bc36', '#bfd978', '#eaf6be'],
      pos: ['#383838', '#5a6d00', '#889e07', '#bdcf74'], neg: ['#383838', '#0166ae', '#0599ee', '#86cdfe'],
      land: ['#0a1d17', '#123a2a', '#22603a', '#57883a', '#abc05c'], words: { pos: 'green', neg: 'blue' },
      names: ['green', 'pink', 'blue', 'orange', 'teal', 'violet', 'red', 'coral'],
    },
  };
  const THEMES = Object.keys(PALETTES);
  const SHAPES = ['circle', 'square', 'triangle', 'diamond', 'triangle-down', 'plus', 'cross', 'hexagon'];

  /* ----------------------------------------------------------------- Theme */
  const themeListeners = new Set();
  let theme = '', colors = PALETTES.aurora, chrome = {};
  function applyTheme(name) {
    if (!THEMES.includes(name) || name === theme) return;
    const first = !theme; theme = name; colors = PALETTES[name]; chrome = {};
    if (name === THEMES[0]) delete root.dataset.theme; else root.dataset.theme = name;
    const set = (key, value) => root.style.setProperty(key, value);
    for (const key of ['plot', 'grid', 'axis']) set(`--${key}`, colors[key]);
    colors.series.forEach((c, i) => set(`--s${i + 1}`, c));
    set('--ramp', `linear-gradient(90deg,${colors.ramp.join(',')})`); set('--pos', colors.pos[2]); set('--neg', colors.neg[2]);
    if (!first) themeListeners.forEach(listener => listener(name));
  }
  let initialTheme = params.get('theme');
  if (!initialTheme && !embedded) { try { initialTheme = localStorage.getItem('sg-theme'); } catch { /* Storage may be blocked. */ } }
  applyTheme(THEMES.includes(initialTheme) ? initialTheme : THEMES[0]);
  addEventListener('message', event => {
    if (event.source === parent && event.data?.type === 'sg-theme') applyTheme(event.data.theme);
  });
  const reducedMotion = params.get('motion') === 'off' || matchMedia('(prefers-reduced-motion: reduce)').matches;

  /* -------------------------------------------------------------- Missing files */
  // A script that got lost on the way would leave an empty playground. Say so, and offer another try.
  function incomplete() {
    if (document.querySelector('.lab-missing')) return;
    const bar = document.createElement('div');
    bar.className = 'lab-missing';
    bar.setAttribute('role', 'alert');
    bar.innerHTML = '<p>Part of this playground didn’t load.</p><button class="try" type="button">Try again</button>';
    bar.querySelector('button').addEventListener('click', () => location.reload());
    document.body.prepend(bar);
  }
  addEventListener('error', event => {
    if (event.target?.tagName !== 'SCRIPT') return;
    if (document.body) incomplete(); else document.addEventListener('DOMContentLoaded', incomplete, { once: true });
  }, true);

  /* ------------------------------------------------------------- Room and links */
  // How much height there is to fill. A frame can't see the visitor's window, so the page passes it in.
  let room = 760;
  function setRoom(height) { if (Number.isFinite(height)) { room = Math.round(Math.min(2200, Math.max(430, height))); root.style.setProperty('--room', `${room}px`); } }
  if (embedded) setRoom(parseFloat(params.get('room')));
  else { const measure = () => setRoom(innerHeight - 52); measure(); addEventListener('resize', measure); }
  // A lab registers describe() to turn its settings into a short query string. That string travels in the
  // address after #, comes back as SGLab.saved, and is untrusted: labs clamp whatever they read from it.
  const saved = new URLSearchParams(location.hash.slice(1, 1500));
  let describe = null, saveTimer = 0;
  function share(callback) { describe = callback; }
  function touched() {
    if (embedded || !describe) return;
    clearTimeout(saveTimer);
    saveTimer = setTimeout(() => { try { history.replaceState(null, '', `#${describe()}`); } catch { /* Some browsers limit how often the address may change. */ } }, 400);
  }
  addEventListener('message', event => {
    if (event.source !== parent) return;
    if (event.data?.type === 'sg-lab-room') setRoom(event.data.height);
    if (event.data?.type === 'sg-lab-describe') parent.postMessage({ type: 'sg-lab-state', state: describe ? describe() : '' }, '*');
  });

  /* ------------------------------------------------------------------ Color */
  const toRGB = hex => [1, 3, 5].map(i => parseInt(hex.slice(i, i + 2), 16));
  function sample(stops, t) {
    const x = Math.min(1, Math.max(0, Number.isFinite(t) ? t : 0)) * (stops.length - 1);
    const i = Math.min(stops.length - 2, Math.floor(x));
    const a = toRGB(stops[i]), b = toRGB(stops[i + 1]), f = x - i;
    return a.map((v, k) => Math.round(v + (b[k] - v) * f));
  }
  const side = t => sample(t < 0 ? colors.neg : colors.pos, Math.abs(t));
  // Dark or light text, whichever reads better on a color.
  const luminance = rgb => { const [r, g, b] = rgb.map(v => { const c = v / 255; return c <= .04045 ? c / 12.92 : ((c + .055) / 1.055) ** 2.4; }); return .2126 * r + .7152 * g + .0722 * b; };
  const inkOn = rgb => { const l = luminance(rgb) + .05; return l / .0532 > .955 / l ? '#05060b' : '#f4f3ef'; };
  const fade = (hex, a) => `rgba(${toRGB(hex).join(',')},${a})`;
  const slot = i => ((i % 8) + 8) % 8;
  // Read from the stylesheet once per theme: drawing code asks for these many times a frame.
  const css = name => (chrome[name] ??= getComputedStyle(root).getPropertyValue(name).trim());

  /* --------------------------------------------------------------- Markers */
  function tracePath(ctx, shape, x, y, r) {
    ctx.beginPath();
    const poly = points => { points.forEach(([px, py], i) => (i ? ctx.lineTo(x + px * r, y + py * r) : ctx.moveTo(x + px * r, y + py * r))); ctx.closePath(); };
    const plus = [[-.38, -1.15], [.38, -1.15], [.38, -.38], [1.15, -.38], [1.15, .38], [.38, .38], [.38, 1.15], [-.38, 1.15], [-.38, .38], [-1.15, .38], [-1.15, -.38], [-.38, -.38]];
    switch (shape) {
      case 'square': poly([[-.9, -.9], [.9, -.9], [.9, .9], [-.9, .9]]); break;
      case 'triangle': poly([[0, -1.2], [1.1, .8], [-1.1, .8]]); break;
      case 'triangle-down': poly([[0, 1.2], [1.1, -.8], [-1.1, -.8]]); break;
      case 'diamond': poly([[0, -1.25], [1.05, 0], [0, 1.25], [-1.05, 0]]); break;
      case 'plus': poly(plus); break;
      case 'cross': poly(plus.map(([px, py]) => [(px - py) * .7071, (px + py) * .7071])); break;
      case 'hexagon': poly([0, 1, 2, 3, 4, 5].map(k => [Math.cos(k * Math.PI / 3) * 1.12, Math.sin(k * Math.PI / 3) * 1.12])); break;
      default: ctx.arc(x, y, r, 0, Math.PI * 2);
    }
  }
  // Draws series `index` as its color and shape, separated from neighbors by a ring of the plot surface.
  function marker(ctx, index, x, y, r, options = {}) {
    tracePath(ctx, options.shape || SHAPES[slot(index)], x, y, r);
    ctx.fillStyle = options.color || colors.series[slot(index)];
    ctx.fill();
    if (options.ring !== false) {
      ctx.lineWidth = options.ringWidth || Math.max(1, r * .4);
      ctx.strokeStyle = options.ringColor || colors.plot;
      ctx.stroke();
    }
  }

  /* ---------------------------------------------------------------- Canvas */
  // The interface scales with the window. Text and marks on a canvas use the same unit: the studio's font size in pixels.
  let unit = 0;
  const em = () => (unit ||= parseFloat(getComputedStyle(document.querySelector('.studio') || document.body).fontSize) || 14);
  addEventListener('resize', () => { unit = 0; });
  // Runs draw() once on the next frame, however often it is asked to.
  function scheduler(draw) { let queuedFrame = 0; return () => { if (!queuedFrame) queuedFrame = requestAnimationFrame(now => { queuedFrame = 0; draw(now); }); }; }
  // A canvas that fills its box at any proportion, in CSS pixels. view.box is the part that no panel covers:
  // a picture on the stage is centered there, and may run on under the panels.
  function surface(canvas, draw) {
    const ctx = canvas.getContext('2d'), free = canvas.closest('.stage') && document.querySelector('.free');
    const view = {
      ctx, width: 1, height: 1, dpr: 1, box: { x: 0, y: 0, width: 1, height: 1 },
      begin() { ctx.setTransform(view.dpr, 0, 0, view.dpr, 0, 0); ctx.clearRect(0, 0, view.width, view.height); },
      at(event) { const box = canvas.getBoundingClientRect(); return { x: event.clientX - box.left, y: event.clientY - box.top }; },
    };
    function resize() {
      const width = canvas.clientWidth, height = canvas.clientHeight, dpr = Math.min(2, devicePixelRatio || 1);
      if (!width || !height) return false;
      let box = { x: 0, y: 0, width, height };
      if (free) { const a = canvas.getBoundingClientRect(), b = free.getBoundingClientRect(); if (b.width > 40 && b.height > 40) box = { x: b.left - a.left, y: b.top - a.top, width: b.width, height: b.height }; }
      const same = width === view.width && height === view.height && dpr === view.dpr, still = ['x', 'y', 'width', 'height'].every(k => Math.abs(box[k] - view.box[k]) < .5);
      if (same && still) return false;
      view.box = box;
      if (!same) { view.width = width; view.height = height; view.dpr = dpr; canvas.width = Math.round(width * dpr); canvas.height = Math.round(height * dpr); }
      return true;
    }
    view.resize = resize;
    resize();
    // Drawn right away on a size change: waiting for the next frame would show an empty canvas.
    queueMicrotask(() => { const watch = new ResizeObserver(() => { if (resize()) draw(); }); watch.observe(canvas); if (free) watch.observe(free); });
    return view;
  }

  /* --------------------------------------------------------------- Tooltips */
  const escapeHTML = value => String(value).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  let tip = null, asked = null, askTimer = 0, lastTip = -1e9;
  function bubble(html) {
    if (!tip) { tip = document.createElement('div'); tip.className = 'lab-tip'; tip.id = 'lab-tip'; tip.setAttribute('role', 'tooltip'); document.body.append(tip); }
    tip.innerHTML = html; tip.classList.add('is-on');
    return tip.getBoundingClientRect();
  }
  const putTip = (x, y, size) => { tip.style.transform = `translate(${Math.round(Math.min(innerWidth - size.width - 8, Math.max(8, x)))}px,${Math.round(Math.min(innerHeight - size.height - 8, Math.max(8, y)))}px)`; };
  // Values under the pointer, next to it.
  const tooltip = {
    show(clientX, clientY, html) {
      release(); const size = bubble(html), under = clientY + 20 + size.height > innerHeight;
      putTip(clientX + 16 + size.width > innerWidth ? clientX - size.width - 14 : clientX + 16, under ? clientY - size.height - 14 : clientY + 20, size);
    },
    hide() { if (!asked) tip?.classList.remove('is-on'); },
  };

  // What a control means, on hover and on keyboard focus. explain({selector: [title, text, key]}); a value may
  // also be a function that gets the element and returns the same. A fourth entry says where the bubble goes best:
  // left, right, top or bottom. data-tip="Title|Text" works on single elements.
  const texts = [];
  // Older versions of Firefox don't know :has(), so ".dial:has(#k)" is taken apart here: a dial with #k inside.
  function explain(entries) {
    for (const [selector, value] of Object.entries(entries)) { const [, outer, inner] = /^([^()]+):has\((.+)\)$/.exec(selector) || [0, selector]; texts.push([selector, value, el => el.matches(outer) && (!inner || !!el.querySelector(inner)), outer]); }
  }
  function textFor(el) {
    if (el.dataset?.tip) { const [title, text = '', key = ''] = el.dataset.tip.split('|'); return [title, text, key]; }
    for (let i = texts.length - 1; i >= 0; i--) if (texts[i][2](el)) { const value = texts[i][1]; return typeof value === 'function' ? value(el) : value; }
    return null;
  }
  const asHTML = ([title, text, key]) => `<b><span>${escapeHTML(title)}</span>${key ? `<kbd>${escapeHTML(key)}</kbd>` : ''}</b>${text ? escapeHTML(text) : ''}`;
  function release() {
    clearTimeout(askTimer); askTimer = 0;
    if (!asked) return;
    asked.removeAttribute('aria-describedby'); asked = null; lastTip = performance.now(); tip?.classList.remove('is-on');
  }
  function ask(el, content) {
    if (asked === el) return;
    release(); const show = () => {
      if (!el.isConnected) return;
      const card = innerWidth > 860 && el.closest('.controls,.scenes'), at = el.getBoundingClientRect(), wall = card ? card.getBoundingClientRect() : at, gap = 11;
      asked = el; const size = bubble(asHTML(content)), cx = at.left + at.width / 2 - size.width / 2, cy = at.top + at.height / 2 - size.height / 2;
      const places = { left: [wall.left - size.width - gap, cy], right: [wall.right + gap, cy], top: [cx, at.top - size.height - gap], bottom: [cx, at.bottom + gap] };
      const fits = ([x, y]) => x >= 8 && y >= 8 && x + size.width <= innerWidth - 8 && y + size.height <= innerHeight - 8;
      // Beside a side panel, below the toolbar, above everything else: never on top of the neighbors.
      const first = content[3] || (card ? (card.matches('.controls') ? 'left' : 'right') : el.closest('.bar') ? 'bottom' : 'top');
      const clamped = side => (side === 'left' || side === 'right' ? places[side][0] >= 8 && places[side][0] + size.width <= innerWidth - 8 : places[side][1] >= 8 && places[side][1] + size.height <= innerHeight - 8);
      const spot = places[[first, 'top', 'bottom', 'left', 'right'].find(side => (side === first ? clamped(side) : fits(places[side]))) || first];
      putTip(spot[0], spot[1], size); el.setAttribute('aria-describedby', 'lab-tip');
    };
    // The first one waits a moment. While someone goes along a row, the next ones follow at once.
    askTimer = setTimeout(show, performance.now() - lastTip < 400 ? 40 : 380);
  }
  const explained = start => { for (let el = start instanceof Element ? start : start?.parentElement; el && el !== document.body; el = el.parentElement) { const content = textFor(el); if (content) return [el, content]; } return null; };
  document.addEventListener('pointerover', event => {
    if (event.pointerType === 'touch') return;
    const found = event.buttons ? null : explained(event.target);
    if (found) ask(...found); else release();
  });
  // Pressing something also focuses it. Only focus from the keyboard asks for an explanation.
  let pressed = -1e9;
  document.addEventListener('pointerdown', () => { pressed = performance.now(); release(); }, true);
  document.addEventListener('focusin', event => { const found = performance.now() - pressed > 250 && event.target.matches(':focus-visible') && explained(event.target); if (found) ask(...found); else release(); });
  document.addEventListener('focusout', release);
  document.addEventListener('scroll', release, true);
  root.addEventListener('pointerleave', release);
  document.addEventListener('keydown', event => { if (event.key === 'Escape') release(); });
  // Nobody wants a bubble next to the words they are typing.
  document.addEventListener('input', event => { if (event.target.matches('input:not([type=range],[type=checkbox]),textarea')) release(); });

  /* ---------------------------------------------------------------- Panels */
  const ICONS = {
    left: '<rect x="3.6" y="5" width="16.8" height="14" rx="3.2"/><path class="fill" d="M4.4 8.2a2.4 2.4 0 0 1 2.4-2.4h2.9v12.4H6.8a2.4 2.4 0 0 1-2.4-2.4z"/>',
    right: '<rect x="3.6" y="5" width="16.8" height="14" rx="3.2"/><path class="fill" d="M19.6 8.2a2.4 2.4 0 0 0-2.4-2.4h-2.9v12.4h2.9a2.4 2.4 0 0 0 2.4-2.4z"/>',
    all: '<path d="M4 9V6.5A2.5 2.5 0 0 1 6.5 4H9M15 4h2.5A2.5 2.5 0 0 1 20 6.5V9M20 15v2.5a2.5 2.5 0 0 1-2.5 2.5H15M9 20H6.5A2.5 2.5 0 0 1 4 17.5V15"/>',
    help: '<path d="M8.7 9a3.3 3.3 0 1 1 5 2.850c-1.1.650-1.7 1.250-1.7 2.350v.3"/><path d="M12 18.2v.01" stroke-width="2.4"/>',
    fold: '<path d="m6 9.5 6 6 6-6"/>', close: '<path d="m6.5 6.5 11 11M17.5 6.5l-11 11"/>', plus: '<path d="M12 5.5v13M5.5 12h13"/>', minus: '<path d="M5.5 12h13"/>',
    home: '<path d="M4.5 11.5a7.5 7.5 0 1 1 1.7 4.8M4.5 16.5v-5h5"/>',
  };
  const icon = name => `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${ICONS[name].replace('class="fill"', 'fill="currentColor" stroke="none" opacity=".55"')}</svg>`;
  function iconButton(name, label, onClick) {
    const button = document.createElement('button');
    button.type = 'button'; button.className = 'icon'; button.innerHTML = icon(name); button.setAttribute('aria-label', label);
    button.addEventListener('click', onClick);
    return button;
  }
  const SIDES = ['left', 'right', 'bottom', 'note'];
  let box = null, names = {}, buttons = {}, before = null;
  const chosen = new Set();                                             // sides the visitor has folded or opened
  const stacked = () => innerWidth <= 860;
  const isOpen = name => box?.dataset[name] !== 'off';
  const partOf = { left: '.scenes', right: '.controls', bottom: '.dock-body', note: null };
  function setPanel(name, open, byVisitor = true) {
    if (!box || !buttons[name]) return;
    if (byVisitor) chosen.add(name);
    box.dataset[name] = open ? 'on' : 'off';
    const button = buttons[name], part = partOf[name] && box.querySelector(partOf[name]);
    if (part) { if (!open && part.contains(document.activeElement)) button.focus({ preventScroll: true }); part.inert = !open; }
    button.setAttribute(name === 'left' || name === 'right' ? 'aria-pressed' : 'aria-expanded', String(open));
    button.setAttribute('aria-label', `${open ? 'Hide' : 'Show'} ${names[name]}`);
    const none = SIDES.every(key => !buttons[key] || !isOpen(key)); buttons.all?.setAttribute('aria-pressed', String(none)); buttons.all?.setAttribute('aria-label', none ? 'Show the panels again' : 'Only the picture');
  }
  // Everything away, and back to what was open before.
  function onlyPicture() {
    if (stacked()) return;
    const none = SIDES.every(key => !buttons[key] || !isOpen(key));
    if (!none) { before = Object.fromEntries(SIDES.map(key => [key, isOpen(key)])); SIDES.forEach(key => setPanel(key, false)); }
    else SIDES.forEach(key => setPanel(key, before ? before[key] : true));
  }
  function fitPanels() {
    if (!box) return;
    const roomy = { left: true, right: true, bottom: room >= 820, note: true };
    for (const key of SIDES) if (buttons[key]) { if (stacked()) { if (!isOpen(key)) setPanel(key, true, false); } else if (!chosen.has(key)) setPanel(key, roomy[key], false); }
  }
  // Turns the marked-up panels into foldable ones. Call it first thing in a lab's script, before anything is measured.
  function studio({ left = '', right = 'the controls', bottom = '', title = '', tips = {}, keys = [] } = {}) {
    box = document.querySelector('.studio'); names = { left, right, bottom, note: 'the explanation' };
    const [start, end] = box.querySelectorAll('.bar>div'), group = document.createElement('div');
    if (left && box.querySelector('.scenes')) {
      const wrap = document.createElement('div'); wrap.className = 'pill icons panel-toggle';
      buttons.left = iconButton('left', '', () => setPanel('left', !isOpen('left'))); wrap.append(buttons.left); start.prepend(wrap);
    }
    group.className = 'pill icons'; group.append(iconButton('help', 'What everything does', openSheet));
    buttons.all = iconButton('all', '', onlyPicture); buttons.all.classList.add('panel-toggle'); group.append(buttons.all);
    if (box.querySelector('.controls')) { buttons.right = iconButton('right', '', () => setPanel('right', !isOpen('right'))); buttons.right.classList.add('panel-toggle'); group.append(buttons.right); }
    end.append(group);
    if (bottom && box.querySelector('.dock-body')) { buttons.bottom = iconButton('fold', '', () => setPanel('bottom', !isOpen('bottom'))); buttons.bottom.className = 'chip dock-fold panel-toggle'; buttons.bottom.prepend(Object.assign(document.createElement('span'), { textContent: bottom.replace(/^the ./, m => m.slice(4).toUpperCase()) })); box.querySelector('.dock-tools').append(buttons.bottom); }
    const caption = box.querySelector('.caption');
    if (caption) { buttons.note = iconButton('fold', '', () => setPanel('note', !isOpen('note'))); caption.append(buttons.note); }
    // Headings of the control sections become fold buttons.
    box.querySelectorAll('.sect').forEach((sect, i) => {
      const header = sect.querySelector(':scope>header'), heading = header?.querySelector('h2'); if (!heading) return;
      const body = document.createElement('div'), inner = document.createElement('div'), button = document.createElement('button');
      inner.append(...[...sect.childNodes].filter(node => node !== header)); body.className = 'sect-body'; body.id = `sect-${i}`; body.append(inner); sect.append(body);
      button.type = 'button'; button.className = 'fold'; button.append(...heading.childNodes); button.setAttribute('aria-controls', body.id); heading.append(button);
      const mark = () => button.setAttribute('aria-expanded', String(!sect.hasAttribute('data-closed'))); mark();
      button.addEventListener('click', () => { sect.toggleAttribute('data-closed'); mark(); });
    });
    for (const [key, button] of Object.entries(buttons)) button.dataset.panel = key;
    const verb = key => (isOpen(key) ? 'Hide' : 'Show');
    explain({
      '[data-panel=left]': () => [`${verb('left')} ${left}`, isOpen('left') ? 'Folds them away, so the picture gets the room.' : 'Brings them back.'],
      '[data-panel=right]': () => [`${verb('right')} the controls`, isOpen('right') ? 'Folds the settings away, so the picture gets the room.' : 'Brings the settings back.'],
      '[data-panel=all]': el => (el.getAttribute('aria-pressed') === 'true' ? ['Show the panels again', 'Everything goes back to where it was.', 'H'] : ['Only the picture', 'Folds every panel away at once.', 'H']),
      '[data-panel=bottom]': () => [`${verb('bottom')} ${bottom}`, isOpen('bottom') ? 'Playing and moving through the steps stays possible.' : ''],
      '[data-panel=note]': () => [`${verb('note')} the explanation`, isOpen('note') ? 'Only its first words stay.' : ''],
      '.icon[aria-label="What everything does"]': ['What everything does', 'A list of every control here and what it means.', '?'],
      '.tries .try': el => [el.textContent, 'Changes the settings for you and shows what happens.'],
      '.fold': el => (el.getAttribute('aria-expanded') === 'true' ? ['Fold this part', 'Click the heading again to bring it back.'] : ['Open this part', '']),
    });
    explain(tips);
    sheetText = { title, keys: [...keys, ['H', 'Only the picture, without panels'], ['?', 'This list']] };
    document.addEventListener('keydown', event => {
      if (event.ctrlKey || event.metaKey || event.altKey || event.target.matches?.('input:not([type=range],[type=checkbox]),select,textarea') || sheet?.open) return;
      if (event.key === 'h' || event.key === 'H') { event.preventDefault(); onlyPicture(); }
      if (event.key === '?') { event.preventDefault(); openSheet(); }
    });
    fitPanels(); addEventListener('resize', fitPanels);
    // Folding slides from now on, but not while the page is being built.
    box.style.transition = 'none'; requestAnimationFrame(() => requestAnimationFrame(() => { box.style.transition = ''; }));
  }

  // Buttons for a picture that can be turned and zoomed: by(factor) zooms, home() goes back to the first view.
  function zoomer(by, home) {
    const group = document.createElement('div'); group.className = 'pill icons zoomer';
    const parts = [iconButton('plus', 'Zoom in', () => by(1.25)), iconButton('minus', 'Zoom out', () => by(.8)), iconButton('home', 'Reset the view', home)];
    parts.forEach((button, i) => { button.dataset.zoom = ['in', 'out', 'home'][i]; }); group.append(...parts);
    explain({ '[data-zoom=in]': ['Zoom in', 'Holding Ctrl while you scroll works too, and so does pinching.', '+'], '[data-zoom=out]': ['Zoom out', '', '−'], '[data-zoom=home]': ['Reset the view', 'Back to the angle and size it opened with.'] });
    return group;
  }

  // The list behind "?": the same texts, grouped by where the controls sit.
  let sheet = null, sheetText = { title: '', keys: [] };
  function openSheet() {
    release(); if (!sheet) { sheet = document.createElement('dialog'); sheet.className = 'sheet'; sheet.setAttribute('aria-labelledby', 'sheet-title'); document.body.append(sheet); sheet.addEventListener('click', event => { if (event.target === sheet || event.target.closest('.icon')) sheet.close(); }); }
    const groups = new Map([['picture', ['In the picture', []]], ['bar', ['Above it', []]], ['dock', ['Below it', []]], ['controls', ['Settings', []]]]), seen = new Set();
    for (const [selector, , fits, outer] of texts) {
      if (/^\.fold|^\.tries|^\[data-panel|everything does|^\.scene/.test(selector)) continue;
      const el = [...document.querySelectorAll(outer)].find(e => fits(e) && !e.closest('[hidden]') && !(e.closest('.panel-toggle') && stacked())); if (!el || seen.has(el)) continue; seen.add(el);
      const content = textFor(el); if (!content || !content[1]) continue;
      groups.get(el.closest('.bar') ? 'bar' : el.closest('.dock') ? 'dock' : el.closest('.controls') ? 'controls' : 'picture')[1].push(content);
    }
    const row = ([title, text, key]) => `<dt>${escapeHTML(title)}${key ? `<kbd>${escapeHTML(key)}</kbd>` : ''}</dt><dd>${escapeHTML(text)}</dd>`;
    sheet.innerHTML = `<header><h2 id="sheet-title">${escapeHTML(sheetText.title || 'What everything does')}</h2><button class="icon" type="button" aria-label="Close">${icon('close')}</button></header><div>${[...groups.values()].filter(g => g[1].length).map(([name, rows]) => `<h3>${name}</h3><dl>${rows.map(row).join('')}</dl>`).join('')}<h3>Keys</h3><dl>${sheetText.keys.map(([key, text]) => `<dt><kbd style="margin:0">${escapeHTML(key)}</kbd></dt><dd>${escapeHTML(text)}</dd>`).join('')}</dl></div>`;
    sheet.showModal(); sheet.scrollTop = 0;
  }

  /* ------------------------------------------------------------------ Page */
  function syncRanges(scope = document) {
    scope.querySelectorAll('input[type=range]').forEach(input => {
      const min = Number(input.min || 0), max = Number(input.max || 100);
      input.style.setProperty('--p', `${max > min ? (Number(input.value) - min) / (max - min) * 100 : 0}%`);
    });
  }
  let lastHeight = 0, queued = false;
  function reportSize() {
    queued = false;
    const height = Math.ceil(document.body.getBoundingClientRect().height);
    if (Math.abs(height - lastHeight) > 3) { lastHeight = height; if (embedded) parent.postMessage({ type: 'sg-lab-height', height }, '*'); }
  }
  function queueSize() { if (!queued) { queued = true; requestAnimationFrame(reportSize); } }
  function ready() {
    if (embedded) parent.postMessage({ type: 'sg-lab-ready' }, '*');
    syncRanges();
    document.addEventListener('input', event => { if (event.target.type === 'range') syncRanges(event.target.parentElement); });
    new ResizeObserver(queueSize).observe(document.body);
    addEventListener('load', queueSize);
    addEventListener('resize', queueSize);
    queueSize();
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', ready); else ready();

  return {
    embedded, reducedMotion, bare: root.classList.contains('is-bare'),
    get theme() { return theme; }, themes: THEMES, palettes: PALETTES,
    get series() { return colors.series; }, shapes: SHAPES,
    color: i => colors.series[slot(i)], shape: i => SHAPES[slot(i)], marker, tracePath,
    rampRGB: t => sample(colors.ramp, t), ramp: t => `rgb(${sample(colors.ramp, t).join(',')})`,
    // Above zero is the theme's leading color, below zero the opposite one.
    divergingRGB: side, diverging: t => `rgb(${side(t).join(',')})`,
    get pos() { return colors.pos[2]; }, get neg() { return colors.neg[2]; }, word: key => colors.words[key], nameOf: i => colors.names[slot(i)],
    get rampCSS() { return `linear-gradient(90deg,${colors.ramp.join(',')})`; },
    get divergingCSS() { return `linear-gradient(90deg,${[...colors.neg].reverse().concat(colors.pos.slice(1)).join(',')})`; },
    get land() { return colors.land; }, landRGB: t => sample(colors.land, t), toRGB, fade, inkOn,
    // Chart chrome, read from the stylesheet so plots and interface always agree.
    ink: () => css('--ink'), muted: () => css('--muted'), faint: () => css('--faint'), grid: () => colors.grid, axis: () => colors.axis, plot: () => colors.plot,
    accent: n => css(`--a${n}`),
    onTheme(listener) { themeListeners.add(listener); return () => themeListeners.delete(listener); },
    surface, scheduler, em, tooltip, explain, studio, zoomer, setPanel, isOpen, icon, escapeHTML, syncRanges, resize: queueSize, saved, share, touched,
  };
})();
