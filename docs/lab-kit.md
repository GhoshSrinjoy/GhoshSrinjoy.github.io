# Lab kit

Every playground in `labs/` is a standalone HTML document built on two shared files:

- `assets/lab.css` supplies the interface: tokens, layout, panels, controls, data display.
- `assets/lab-bridge.js` supplies `window.SGLab`: data colours, marker shapes, colour ramps, responsive canvas helpers, a tooltip, theme sync with the portfolio, settings that travel in a link, and iframe height reporting.

Labs with a 3D view add a third: `assets/lab-3d.js` supplies `window.SG3D`, an orbit camera and its pointer handling.

There are two layouts. **Studio** is the one to use. `labs/gradient-descent-visualizer.html` is its reference implementation, `labs/manifold-learning-visualizer.html` shows it with a row of results instead of a chart, and `labs/attention-visualization.html` puts real buttons on top of the canvas: read one of them before building or changing a lab. The older card layout further down remains for labs that haven't been moved yet.

## The studio layout

One window, divided by hairlines, that always fits the visitor's screen: nobody has to scroll between a control and the thing it changes.

```text
+--------+--------------------------+-------------+
| rail   | stage                    | inspector   |
| scenes |   .hud-top               |  .sect      |
|        |                          |  .sect      |
|        |              .hud-bottom |             |
|        +--------------------------+             |
|        | note: what to notice     |             |
+--------+--------------------------+             |
| transport | strip: chart, timeline|             |
+-----------+-----------------------+-------------+
```

```html
<div class="lab">
  <header class="lab-head">…h1 + back link…</header>            <!-- hidden automatically when embedded -->
  <div class="studio">                                          <!-- add .no-rail when there are no scenes -->
    <div class="rail" role="group">…button.scene (picture + name)…</div>
    <section class="stage"><canvas></canvas>
      <div class="hud hud-top">….pill….hud-side…</div>
      <div class="hud hud-bottom">….key…</div>
    </section>
    <div class="note"><p></p><div class="tries">…button.try…</div></div>
    <section class="dock"><div class="transport">…</div><div class="strip"><canvas></canvas></div></section>
    <aside class="inspector">….sect….dial….pair….figures…</aside>
  </div>
</div>
```

What makes a lab feel right, in order of importance:

1. **Work the result out ahead of time, then play it back.** A slider change recomputes the whole run and redraws in the same frame. Play, step and scrub only move a playhead.
2. **Touch the picture, not the panel.** Whatever can be dragged on the stage should be: start points, centroids, the view itself. Give it a keyboard way too.
3. **The note says what to notice**, and each `.try` button changes one thing that proves the point. Run every try and read the outcome before writing its sentence. Defaults come from measurements, not guesses. Once a visitor changes something else, a prepared sentence may no longer be true: replace it with one worked out from the result.
4. **Open on something worth looking at**, already running.
5. Controls are single lines (`.dial`: name, track, value). Rare ones go under "More settings".

The page passes in how much height it has (`--room`), and the studio is exactly that tall. The stage takes what the other rows leave, so draw into whatever size you get (`SGLab.surface`). Below 1080px the rail becomes a strip above the stage; below 860px everything stacks.

The dock holds a `.strip` with a chart, or a `.shelf`: a row of results to pick from.

```html
<div class="shelf" role="group" aria-label="Methods"><button type="button" aria-pressed="true"><canvas aria-hidden="true"></canvas><span>Isomap<b>91%</b></span></button>…</div>
```

### When a file goes missing

The kit shows "Part of this playground didn't load" with a **Try again** button when one of a lab's scripts doesn't arrive. If a lab stays silent altogether, its page goes back to the picture and says so (`checkLab` in `assets/main.js`). Neither needs anything from the lab itself.

### Settings in a link

```js
SGLab.share(() => new URLSearchParams({ s: scene, k }).toString()); // asked for when a visitor presses Copy link
SGLab.touched();                                                   // after every change, keeps the address current
const k = clamp(Number(SGLab.saved.get('k')) || 3, 2, 8);          // on load; untrusted, so always clamp
```

### Pictures

`node scripts/capture_labs.mjs <slug>` takes the picture a lab's page shows before launch and saves it as `assets/labs/<slug>.webp`. Run it again after changing how a lab looks when it opens. Add the lab to `LABS` in that script and write its `picture` description in `scripts/content.py`.

`window.lab` exposes a lab's state and main functions, for the capture script and for the checks in `docs/verification.md`.

## The card layout

```html
<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex">   <!-- search lands on spaces/<slug>/, not the bare lab -->
<title>… playground | Srinjoy Ghosh</title>
<link rel="icon" type="image/svg+xml" href="../assets/favicon.svg">
<link rel="stylesheet" href="../assets/lab.css">
<script src="../assets/lab-bridge.js"></script>   <!-- synchronous on purpose: SGLab must exist first -->
<style>/* only rules specific to this lab's plots */</style>
</head>
<body>
<div class="lab">
  <header class="lab-head">…back link + h1…</header>          <!-- hidden automatically when embedded -->
  <aside class="lab-note">…</aside>                            <!-- optional honesty note -->
  <div class="lab-app">                                        <!-- add .side-wide for a 380px sidebar -->
    <aside class="lab-side"><section class="group">…</section></aside>
    <main class="lab-stage"><div class="panel">…</div></main>
  </div>
</div>
<script>(() => { 'use strict'; … })();</script>
</body>
</html>
```

`labs/k-means.html` shows it in use. On screens under 860px the stage moves above the sidebar, so the main actions live in the panel's `.toolbar`, next to the plot.

## Components

| Class | Use |
|---|---|
| `.group` + `.group-title` | A sidebar card and its mono heading. `details.group` makes it collapsible. |
| `.panel`, `.panel-head` (h2 + `.toolbar`), `.panel-body`, `.plot`, `.statusbar` | A stage card. `.plot` owns the opaque chart surface. |
| `.stage-grid` | Auto-fitting grid for several panels. |
| `.field` (label + `output` + control), `.field-pair`, `.hint` | Form rows. Range inputs get their filled track automatically. |
| `.btn`, `.btn-primary`, `.btn-ghost`, `.btn-danger`, `.btn-block`, `.btn-row` | Buttons. One primary action per toolbar. |
| `.seg`, `.tabs` / `.tab` | Segmented control and tabs (`aria-pressed` / `aria-selected`). |
| `.check` | Checkbox rendered as a switch. |
| `.stat-grid` / `.stat` (`.stat-label`, `.stat-value`) | Stat tiles. Proportional figures. |
| `.kv` | Definition list for label and value rows. |
| `.chip`, `.chip-row` | Small mono tags. |
| `.legend` | Legend list. Text stays in ink; only the swatch is coloured. |
| `.scale` (`.scale-bar`, `.scale-ends`) | Legend for a colour ramp. |
| `.explain`, `.lab-note` | Body copy and the honesty note. |
| `.table-wrap` + `table` | Data tables. |
| `.statusbar[data-state]` | `idle`, `running`, `done`, `warn`, `error`. Set it with `SGLab.status(el, state, text)`. |

## `SGLab`

| Member | Purpose |
|---|---|
| `series`, `color(slot)` | The eight categorical colours, in fixed order. |
| `shapes`, `shape(slot)`, `marker(ctx, slot, x, y, r, options)` | Marker per slot. `options`: `color`, `shape`, `ring`, `ringWidth`, `ringColor`. |
| `ramp(t)`, `rampRGB(t)`, `rampCSS` | One-hue sequential ramp, `t` in 0..1. |
| `diverging(t)`, `divergingRGB(t)`, `divergingCSS` | Blue to grey to red, `t` in -1..1. |
| `ink()`, `muted()`, `faint()`, `grid()`, `axis()`, `plot()`, `unassigned()`, `accent(n)` | Chart chrome read from the stylesheet. |
| `fitCanvas(canvas, width, height, draw)` | Fixed logical coordinates with a crisp, responsive backing store. Returns `{ctx, begin(), px(n), mark(n), toLogical(event), toClient(x, y), scale, dpr}`. Call `view.begin()` at the top of `draw`. The first `draw` runs after your script finishes initialising. |
| `surface(canvas, draw)` | A canvas that fills its box at any proportion, in CSS pixels. Returns `{ctx, width, height, dpr, begin(), at(event)}`. |
| `scheduler(draw)` | Returns a function that runs `draw(now)` once on the next frame, however often it is called. When an animation has several phases, make sure the last frame of one asks for the first frame of the next. |
| `share(describe)`, `saved`, `touched()` | Settings in a link, as above. |
| `tooltip.show(clientX, clientY, html)`, `tooltip.hide()`, `escapeHTML(text)` | One shared tooltip. Escape any user-supplied text. |
| `status(el, state, text)`, `syncRanges()`, `resize()` | Status bar, refresh range fills after setting `value` from code, re-report height. |
| `onTheme(listener)`, `embedded`, `reducedMotion` | Redraw on theme change; skip non-essential animation when `reducedMotion` is true. |

## `SG3D`

| Member | Purpose |
|---|---|
| `camera({yaw, pitch, zoom, fov, target})` | World space is right-handed with z up. `update(width, height)`, then `project(x, y, z)` gives `[screenX, screenY, depth]`; `ray(px, py)` goes the other way; `fit(corners, marginX, marginY)` returns the distance that keeps every corner in view; `matrix` feeds a WebGL layer. |
| `orbit(element, pose, {change, tap, hover, leave, enabled, pitch, yaw, inertia})` | Drag to turn, pinch or Ctrl + wheel to zoom, arrow keys when focused. A plain wheel and vertical swipes still scroll the page. `tap` is a press without movement. |

## Data colour rules

These follow a validated method, so do not pick colours by eye.

1. **Categorical** (which series): use `SGLab.color(slot)` in slot order. Never cycle past eight, never invent a ninth, and never recolour a series when another is filtered out. The palette passes lightness, chroma, colour-vision-deficiency and contrast checks on `--plot`.
2. **Scatter plots**: only the first three slots stay distinct when any two marks can sit side by side, so draw points with `SGLab.marker`, which pairs every slot with its own shape.
3. **Sequential** (how much): `SGLab.ramp`. One hue, and on this dark surface low values recede while high values get lighter. No rainbow or multi-hue colormaps. Show a `.scale` legend.
4. **Diverging** (which side of zero): `SGLab.diverging`. The midpoint is neutral grey.
5. **Status** (`--good`, `--warning`, `--serious`, `--critical`) means state only, always with an icon or label. Never use it as "series 4".
6. Text, values and legend labels wear `--ink`, `--muted` or `--faint`, never a series colour. Put a coloured swatch beside the text instead.
7. Grids and axes are solid hairlines in `SGLab.grid()` / `SGLab.axis()`. No dashed grids. Lines are about 2px, markers at least 8px across, with a ring of `SGLab.plot()` where marks overlap.
8. Two or more series always get a legend. Inspectable marks get a hover tooltip, and the value must also be readable without hovering.

## Behaviour rules

- Keep each lab's algorithm and its documented controls. Presentation, layout and bugs are fair game.
- Guard timers with a token (see `cancel()` and `later()` in the reference) so Reset or a parameter change during a run cannot fire a stale step.
- Counts shown to the user must match what was asked for.
- No emoji in the interface and no network requests. Third-party libraries come from `assets/vendor/`.
- Inline scripts must pass `node --check`; `python scripts/check.py` enforces this along with unique IDs, a `<title>` and `lang`.
