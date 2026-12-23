/* Orbit camera for the 3D labs. Plain math and pointer handling, no WebGL: a 2D canvas can draw with
   project(), and a WebGL layer can use the same matrix. World space is right-handed with z up. */
window.SG3D = (() => {
  'use strict';
  const clamp = (v, lo, hi) => Math.min(hi, Math.max(lo, v));
  const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];

  function camera(options = {}) {
    const cam = {
      yaw: .6, pitch: .6, zoom: 1, fov: .52, target: [0, 0, 0], distance: 5, shift: [0, 0],
      width: 1, height: 1, right: [1, 0, 0], up: [0, 0, 1], forward: [0, 1, 0], eye: [0, -5, 0], matrix: new Float32Array(16),
      ...options,
      update(width = cam.width, height = cam.height) {
        cam.width = width; cam.height = height;
        const cy = Math.cos(cam.yaw), sy = Math.sin(cam.yaw), cp = Math.cos(cam.pitch), sp = Math.sin(cam.pitch);
        cam.right = [cy, sy, 0]; cam.forward = [-sy * cp, cy * cp, -sp]; cam.up = [-sy * sp, cy * sp, cp];
        const d = cam.distance / cam.zoom;
        cam.eye = cam.target.map((t, i) => t - cam.forward[i] * d);
        const f = 1 / Math.tan(cam.fov / 2), aspect = width / height, near = d * .05, far = d * 4;
        const { right: r, up: u, forward: w, eye: e, shift: s } = cam, depth = (far + near) / (far - near), offset = -2 * far * near / (far - near);
        // Rows of projection x view, written out; shift slides the picture sideways without turning it.
        const rows = [0, 1, 2].map(i => [f / aspect * r[i] + s[0] * w[i], f * u[i] + s[1] * w[i], depth * w[i], w[i]]);
        const last = [-(f / aspect * dot(r, e) + s[0] * dot(w, e)), -(f * dot(u, e) + s[1] * dot(w, e)), -depth * dot(w, e) + offset, -dot(w, e)];
        [...rows, last].forEach((column, c) => column.forEach((v, k) => { cam.matrix[c * 4 + k] = v; }));
        return cam;
      },
      // Screen x, y in CSS pixels, plus the distance along the view direction (larger is further away).
      project(x, y, z) {
        const m = cam.matrix, w = m[3] * x + m[7] * y + m[11] * z + m[15];
        return [((m[0] * x + m[4] * y + m[8] * z + m[12]) / w * .5 + .5) * cam.width, (.5 - (m[1] * x + m[5] * y + m[9] * z + m[13]) / w * .5) * cam.height, w];
      },
      ray(px, py) {
        const f = 1 / Math.tan(cam.fov / 2), nx = (px / cam.width * 2 - 1 - cam.shift[0]) * cam.width / cam.height / f, ny = (1 - py / cam.height * 2 - cam.shift[1]) / f;
        const d = cam.forward.map((w, i) => w + cam.right[i] * nx + cam.up[i] * ny), length = Math.hypot(...d);
        return { origin: cam.eye, direction: d.map(v => v / length) };
      },
      // The distance at which every corner stays inside the frame. margins are fractions of the half width and height.
      fit(corners, marginX = .9, marginY = .9) {
        const cy = Math.cos(cam.yaw), sy = Math.sin(cam.yaw), cp = Math.cos(cam.pitch), sp = Math.sin(cam.pitch);
        const right = [cy, sy, 0], forward = [-sy * cp, cy * cp, -sp], up = [-sy * sp, cy * sp, cp];
        const ty = Math.tan(cam.fov / 2) * marginY, tx = Math.tan(cam.fov / 2) * cam.width / cam.height * marginX;
        return Math.max(...corners.map(c => { const v = c.map((q, i) => q - cam.target[i]); return Math.max(Math.abs(dot(v, right)) / tx, Math.abs(dot(v, up)) / ty) - dot(v, forward); }));
      },
      // The distance and the sideways shift that make these points fill box, a part of a canvas of this size.
      // The rest of the canvas shows more of the scene around it. For a camera on a full canvas: set both, then update().
      frame(points, box, width, height) {
        const cy = Math.cos(cam.yaw), sy = Math.sin(cam.yaw), cp = Math.cos(cam.pitch), sp = Math.sin(cam.pitch);
        const right = [cy, sy, 0], forward = [-sy * cp, cy * cp, -sp], up = [-sy * sp, cy * sp, cp], k = height / 2 / Math.tan(cam.fov / 2);
        const seen = points.map(p => { const v = p.map((q, i) => q - cam.target[i]); return [dot(v, right), dot(v, up), dot(v, forward)]; });
        const nearest = Math.min(...seen.map(v => v[2]));
        const span = d => { let x0 = Infinity, x1 = -Infinity, y0 = Infinity, y1 = -Infinity; for (const [x, y, z] of seen) { const s = k / (z + d); if (x * s < x0) x0 = x * s; if (x * s > x1) x1 = x * s; if (y * s < y0) y0 = y * s; if (y * s > y1) y1 = y * s; } return [x0, x1, y0, y1]; };
        let lo = -nearest + .05, hi = -nearest + 400;
        for (let i = 0; i < 44; i++) { const d = Math.sqrt((lo + nearest + 1e-3) * (hi + nearest + 1e-3)) - nearest, [x0, x1, y0, y1] = span(d); if (x1 - x0 > box.width || y1 - y0 > box.height) lo = d; else hi = d; }
        const [x0, x1, y0, y1] = span(hi);
        return { distance: hi, shift: [(box.x + box.width / 2 - width / 2 - (x0 + x1) / 2) / (width / 2), (height / 2 - box.y - box.height / 2 - (y0 + y1) / 2) / (height / 2)] };
      },
    };
    return cam.update();
  }

  // Drag to turn, pinch or Ctrl + wheel to zoom, arrow keys when focused. Plain wheel and vertical swipes keep
  // scrolling the page. A press without movement is a tap. A finger turns the scene sideways only, unless `tilt` is on.
  function orbit(element, cam, { change = () => {}, tap = () => {}, hover = () => {}, leave = () => {}, enabled = () => true, pitch = [.12, 1.45], yaw = null, inertia = true, tilt = false } = {}) {
    const pointers = new Map();
    let moved = 0, vx = 0, vy = 0, glide = 0, pinch = 0, latest = 0;
    const level = event => event.pointerType === 'touch' && !tilt;
    element.style.touchAction = 'pan-y';
    const turn = (dx, dy) => {
      cam.yaw -= dx * .0075; if (yaw) cam.yaw = clamp(cam.yaw, yaw[0], yaw[1]);
      cam.pitch = clamp(cam.pitch + dy * .006, pitch[0], pitch[1]);
      change();
    };
    const zoom = factor => { cam.zoom = clamp(cam.zoom * factor, .6, 4); change(); };
    const at = event => { const box = element.getBoundingClientRect(); return [event.clientX - box.left, event.clientY - box.top]; };
    const spread = () => { const [a, b] = [...pointers.values()]; return Math.hypot(a[0] - b[0], a[1] - b[1]); };
    element.addEventListener('pointerdown', event => {
      if (event.button) return;
      cancelAnimationFrame(glide); pointers.set(event.pointerId, at(event)); moved = 0; vx = vy = 0;
      if (pointers.size === 2) pinch = spread();
      element.setPointerCapture(event.pointerId);
    });
    element.addEventListener('pointermove', event => {
      const now = at(event), last = pointers.get(event.pointerId);
      if (!last) { if (event.pointerType !== 'touch') hover(now[0], now[1], event); return; }
      pointers.set(event.pointerId, now);
      if (pointers.size === 2) { const size = spread(); if (pinch) zoom(size / pinch); pinch = size; moved = 99; return; }
      const dx = now[0] - last[0], dy = now[1] - last[1]; moved += Math.hypot(dx, dy);
      if (moved < 4 || !enabled()) return;
      element.dataset.turning = ''; latest = performance.now();
      vx = vx * .6 + dx * .4; vy = vy * .6 + dy * .4; turn(dx, level(event) ? 0 : dy);
    });
    const end = event => {
      const last = pointers.get(event.pointerId); if (!last) return;
      pointers.delete(event.pointerId); delete element.dataset.turning;
      if (event.type === 'pointerup' && moved < 4) tap(last[0], last[1], event);
      // Letting go in full swing keeps it turning. Stopping first leaves it where it is.
      else if (event.type === 'pointerup' && inertia && performance.now() - latest < 90 && enabled() && moved < 99999 && Math.hypot(vx, vy) > 1.2) {
        let before = performance.now();
        const step = time => { const k = Math.min(3, (time - before) / 16.7); before = time; vx *= .93 ** k; vy *= .93 ** k; turn(vx * k, level(event) ? 0 : vy * k); if (Math.hypot(vx, vy) > .15) glide = requestAnimationFrame(step); };
        glide = requestAnimationFrame(step);
      }
    };
    element.addEventListener('pointerup', end);
    element.addEventListener('pointercancel', end);
    element.addEventListener('pointerleave', leave);
    element.addEventListener('wheel', event => { if (!event.ctrlKey && !event.metaKey) return; event.preventDefault(); zoom(Math.exp(-event.deltaY * .0022)); }, { passive: false });
    element.addEventListener('keydown', event => {
      const move = { ArrowLeft: [-18, 0], ArrowRight: [18, 0], ArrowUp: [0, 14], ArrowDown: [0, -14] }[event.key];
      if (move && enabled() && event.target === element) { event.preventDefault(); event.stopPropagation(); turn(...move); }
      else if (event.target === element && (event.key === '+' || event.key === '=')) zoom(1.12);
      else if (event.target === element && event.key === '-') zoom(1 / 1.12);
    });
    return { stop() { cancelAnimationFrame(glide); } };
  }
  return { camera, orbit, clamp };
})();
