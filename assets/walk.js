/* Moves the walkthrough of a project page (scripts/walk.py writes it, walk.css draws it): it plays by itself while it is
   on the screen, waits while someone points at it, and stops for good as soon as someone chooses a step. */
(() => {
  'use strict';
  const root = document.documentElement, still = () => root.dataset.motion === 'off', phone = matchMedia('(max-width:900px)');
  const clamp = (v, lo, hi) => Math.min(hi, Math.max(lo, v));

  for (const walk of document.querySelectorAll('[data-walk]')) {
    const box = walk.querySelector('.walk-box'), steps = [...walk.querySelectorAll('[data-step]')], play = walk.querySelector('.walk-play');
    const names = steps.map(step => step.querySelector('.walk-name button')), screens = steps.map(step => step.querySelector('.walk-screen'));
    let now = 0, playing = !still(), seen = false, held = false, open = null;
    box.style.setProperty('--n', steps.length);
    steps.forEach(step => { const text = step.querySelector('.walk-text'); text.firstElementChild.dataset.name = text.dataset.name; });

    /* Playing ------------------------------------------------------------- */
    function update() {
      const runs = playing && !still();
      walk.classList.toggle('is-playing', runs);
      walk.classList.toggle('is-waiting', !seen || held || document.hidden);
      play.setAttribute('aria-pressed', String(runs)); play.lastElementChild.textContent = runs ? 'Pause' : 'Play';
      play.firstElementChild.innerHTML = runs ? '<path d="M7 5h4v14H7zM14 5h4v14h-4z"/>' : '<path d="m8 4 12 8-12 8V4Z"/>';
    }
    function show(index) {
      now = (index + steps.length) % steps.length; explain(null);
      steps.forEach((step, i) => { step.classList.toggle('is-on', i === now); names[i].setAttribute('aria-expanded', String(i === now)); });
      for (const flow of screens[now].querySelectorAll('.walk-flow')) draw(flow);
    }
    function stop() { if (playing) { playing = false; update(); } }
    names.forEach((button, i) => {
      button.addEventListener('click', () => { stop(); show(i); });
      button.addEventListener('keydown', event => {
        const to = { ArrowDown: i + 1, ArrowRight: i + 1, ArrowUp: i - 1, ArrowLeft: i - 1, Home: 0, End: -1 }[event.key]; if (to === undefined) return;
        event.preventDefault(); stop(); show(to); names[now].focus();
      });
    });
    walk.addEventListener('animationend', event => { if (event.animationName === 'walk-time' && event.target.classList.contains('walk-no') && playing) show(now + 1); });
    play.hidden = false; play.addEventListener('click', () => { playing = !playing; if (playing && still()) { root.dataset.motion = 'on'; dispatchEvent(new Event('sg-motion')); } update(); if (playing) show(now); });
    // Whoever points at the screen is reading: time stands still until the pointer leaves.
    for (const screen of screens) { screen.addEventListener('pointerenter', event => { if (event.pointerType === 'mouse') { held = true; explain(null); update(); } }); screen.addEventListener('pointerleave', () => { held = false; update(); }); }
    new IntersectionObserver(entries => { seen = entries[0].isIntersecting; update(); }, { threshold: .35 }).observe(box);
    document.addEventListener('visibilitychange', update); addEventListener('sg-motion', update);

    // While a step plays, its points explain themselves one after the other, and a list goes through its entries.
    setInterval(() => {
      if (!playing || still() || !seen || held || document.hidden) return;
      const share = parseFloat(getComputedStyle(names[now].querySelector('.walk-no')).getPropertyValue('--p')) || 0, screen = screens[now];
      const options = screen.querySelectorAll('.walk-pick [role=tab]');
      if (options.length) { const i = Math.min(options.length - 1, Math.floor(share * options.length)); if (options[i].getAttribute('aria-selected') !== 'true') choose(options[i]); return; }
      const points = [...screen.querySelectorAll('.walk-spot,.walk-node button')]; if (!points.length) return;
      const i = Math.floor(share * (points.length + .6) - .6); explain(i >= 0 && i < points.length ? points[i] : null, true);
    }, 200);

    /* Explanations next to points and parts --------------------------------- */
    // guided: the walkthrough plays, so the picture moves closer to the point. It keeps its size for someone with a mouse.
    let near = null;
    function frame(shot, zoom, x, y) { for (const [name, value] of [['--z', zoom], ['--fx', x], ['--fy', y]]) value === null ? shot.style.removeProperty(name) : shot.style.setProperty(name, value); }
    function explain(button, guided = false) {
      if (near && !phone.matches && !(guided && button)) { frame(near, null, 50, 50); near = null; }
      if (open === button) return;
      if (open) { open.classList.remove('is-open'); document.getElementById(open.getAttribute('aria-describedby')).classList.remove('is-open'); }
      open = button; if (!button) return;
      const tip = document.getElementById(button.getAttribute('aria-describedby')), screen = button.closest('.walk-screen'), inner = button.closest('.walk-inner');
      button.classList.add('is-open'); tip.classList.add('is-open');
      // The explanation belongs to the whole screen, or to the chosen entry of a list.
      const area = (button.closest('.walk-choice') || screen).getBoundingClientRect(), at = button.getBoundingClientRect(), w = tip.offsetWidth, h = tip.offsetHeight;
      let half = at.height / 2, x = at.left - area.left + at.width / 2, y = at.top - area.top + half;
      if (inner) {
        // Where the point will be once the picture has arrived.
        const shot = inner.parentElement, on = shot.getBoundingClientRect(), wide = shot.clientWidth, high = shot.clientHeight, value = name => Number(getComputedStyle(shot).getPropertyValue(name)), px = Number(button.style.getPropertyValue('--x')), py = Number(button.style.getPropertyValue('--y'));
        if (phone.matches) frame(shot, null, px, py + 8);
        else if (guided) { near = shot; frame(shot, clamp(value('--w') / wide, 1, 1.9).toFixed(2), px, py); }
        const full = Math.max(value('--z') * wide, high * value('--w') / value('--h')), tall = full * value('--h') / value('--w');
        x = on.left - area.left + clamp(wide / 2 - value('--fx') * full / 100, Math.min(0, wide - full), 0) + px * full / 100;
        y = on.top - area.top + clamp(high / 2 - value('--fy') * tall / 100, Math.min(0, high - tall), 0) + py * tall / 100;
        if (button.classList.contains('is-box')) half = Number(button.style.getPropertyValue('--bh')) * tall / 200;
      }
      // On phones, the explanation stays at the bottom, or at the top if the point is down there.
      if (phone.matches) { tip.classList.toggle('is-top', y + half > area.height - h - 26); return; }
      const below = y + half + h + 14 < area.height;
      tip.style.setProperty('--tx', `${clamp(x - w / 2, 12, area.width - w - 12)}px`); tip.style.setProperty('--ty', `${below ? y + half + 6 : Math.max(10, y - half - h - 6)}px`);
    }
    for (const button of walk.querySelectorAll('.walk-spot,.walk-node button')) {
      button.addEventListener('pointerenter', event => { if (event.pointerType === 'mouse') explain(button); });
      button.addEventListener('pointerleave', event => { if (event.pointerType === 'mouse' && open === button) explain(null); });
      button.addEventListener('focus', () => { if (button.matches(':focus-visible')) { stop(); explain(button); } });
      button.addEventListener('blur', () => { if (open === button) explain(null); });
      button.addEventListener('click', () => { stop(); explain(button); });
    }
    walk.addEventListener('keydown', event => { if (event.key === 'Escape') explain(null); });

    /* Lists to choose from -------------------------------------------------- */
    function choose(tab) {
      const pick = tab.closest('.walk-pick'), tabs = [...pick.querySelectorAll('[role=tab]')];
      for (const other of tabs) { const on = other === tab; other.setAttribute('aria-selected', String(on)); other.tabIndex = on ? 0 : -1; document.getElementById(other.getAttribute('aria-controls')).classList.toggle('is-on', on); }
      const list = tab.parentElement, top = tab.offsetTop - list.offsetTop, left = tab.offsetLeft - list.offsetLeft;
      list.scrollTo({ top: top - list.clientHeight / 2 + tab.offsetHeight / 2, left: left - list.clientWidth / 2 + tab.offsetWidth / 2, behavior: still() ? 'auto' : 'smooth' });
      for (const flow of document.getElementById(tab.getAttribute('aria-controls')).querySelectorAll('.walk-flow')) draw(flow);
    }
    for (const tab of walk.querySelectorAll('.walk-pick [role=tab]')) {
      tab.addEventListener('click', () => { stop(); choose(tab); });
      tab.addEventListener('keydown', event => {
        const tabs = [...tab.parentElement.children], i = tabs.indexOf(tab), to = { ArrowDown: i + 1, ArrowRight: i + 1, ArrowUp: i - 1, ArrowLeft: i - 1, Home: 0, End: tabs.length - 1 }[event.key]; if (to === undefined) return;
        event.preventDefault(); const next = tabs[(to + tabs.length) % tabs.length]; stop(); choose(next); next.focus();
      });
    }

    /* Before and after ------------------------------------------------------ */
    for (const slider of walk.querySelectorAll('.walk-compare input')) {
      const set = value => slider.parentElement.style.setProperty('--at', `${value}%`);
      slider.addEventListener('input', () => { stop(); set(slider.value); });
      slider.addEventListener('pointermove', event => { if (event.pointerType !== 'mouse') return; const area = slider.getBoundingClientRect(); slider.value = 100 * (event.clientX - area.left) / area.width; set(slider.value); });
      const step = slider.closest('[data-step]'), number = step.querySelector('.walk-no');
      setInterval(() => { if (!playing || held || !seen || still() || !step.classList.contains('is-on')) return; const share = parseFloat(getComputedStyle(number).getPropertyValue('--p')) || 0; slider.value = 50 + 42 * Math.sin(share * Math.PI * 2); set(slider.value); }, 33);
    }

    /* Parts and the lines between them -------------------------------------- */
    // With enough room, every part holds its explanation. Otherwise, the explanation shows up next to the part. If there is
    // not even room for the names, they go below the icons.
    for (const button of walk.querySelectorAll('.walk-node button')) {
      const more = document.createElement('span'); more.className = 'walk-more'; more.setAttribute('aria-hidden', 'true');
      more.textContent = document.getElementById(button.getAttribute('aria-describedby')).lastChild.textContent.trim(); button.append(more);
    }
    // Takes the largest text that fits into all diagrams of a step, so that they look the same.
    function fit(flows) {
      const value = (flow, name) => Number(flow.style.getPropertyValue(name)), wide = Math.min(...flows.map(flow => flow.clientWidth / value(flow, '--cols'))), small = 14;
      const inside = flow => flow.querySelector('ol').offsetHeight <= flow.clientHeight && [...flow.querySelectorAll('button,b,small')].every(item => item.scrollWidth <= item.clientWidth);
      const works = (look, size) => { for (const flow of flows) { flow.className = `walk-flow ${look}`; flow.style.setProperty('--t', `${size}px`); flow.style.setProperty('--row', `${flow.clientHeight / value(flow, '--rows')}px`); } return flows.every(inside); };
      if (phone.matches) return works('', small);
      if (wide >= 230) for (const look of ['is-roomy', 'is-roomy is-beside']) if (works(look, small)) { for (let size = Math.min(20, Math.floor(wide / 18)); size > small; size--) if (works(look, size)) return; return works(look, small); }
      ['', 'is-stacked', 'is-stacked is-short'].some(look => works(look, small));
    }
    function draw(flow) {
      const svg = flow.firstElementChild; if (!flow.offsetWidth) return;
      const at = {}; for (const node of flow.querySelectorAll('.walk-node')) { const l = node.offsetLeft, t = node.offsetTop, w = node.offsetWidth, h = node.offsetHeight; at[node.dataset.node] = { l, r: l + w, t, b: t + h, x: l + w / 2, y: t + h / 2 }; }
      let paths = ''; const links = flow.dataset.links.split(' ').map(link => link.split('>'));
      links.forEach(([from, to], i) => {
        const a = at[from], b = at[to]; let d;
        if (b.l > a.r - 4 || a.l > b.r - 4) { const right = b.l > a.r - 4, x1 = right ? a.r : a.l, x2 = right ? b.l : b.r, bend = (x2 - x1) / 2; d = `M${x1} ${a.y}C${x1 + bend} ${a.y} ${x2 - bend} ${b.y} ${x2} ${b.y}`; }
        else { const down = b.y > a.y, y1 = down ? a.b : a.t, y2 = down ? b.t : b.b, bend = (y2 - y1) / 2; d = `M${a.x} ${y1}C${a.x} ${y1 + bend} ${b.x} ${y2 - bend} ${b.x} ${y2}`; }
        paths += `<path d="${d}"/><path class="is-light" d="${d}" style="--late:${(-i * .55).toFixed(2)}s"/>`;
      });
      svg.innerHTML = paths; for (const path of svg.querySelectorAll('.is-light')) path.style.setProperty('--gap', path.getTotalLength().toFixed(1));
    }
    const diagrams = steps.map(step => [...step.querySelectorAll('.walk-flow')]).filter(flows => flows.length), lay = () => { diagrams.forEach(fit); diagrams.flat().forEach(draw); };
    if (diagrams.length) { new ResizeObserver(lay).observe(box); document.fonts.ready.then(lay); }
    phone.addEventListener('change', () => { explain(null); });
    update();
  }
})();
