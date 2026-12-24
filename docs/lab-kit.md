# Lab kit

Every playground in `labs/` is a standalone HTML document built on two shared files:

- `assets/lab-kit.css` supplies the interface: tokens, layout, panels, controls, explanations.
- `assets/lab-kit.js` supplies `window.SGLab`: color palettes for each theme, foldable panels, hover explanations, canvas helpers, settings that travel in a link, and everything a lab says to the page around it.

Labs with a 3D view add a third: `assets/lab-3d.js` supplies `window.SG3D`, an orbit camera and its pointer handling.

Labs that read a visitor's own table add `assets/lab-table.js` (`window.SGTable`), together with Papa Parse from `assets/vendor/`. `assets/data/samples.js` holds small public tables for them.

Read a finished lab before building or changing one. `labs/gradient-descent-visualizer.html` has a 3D stage and a chart that folds away, `labs/manifold-learning-visualizer.html` shows results side by side in a panel, `labs/attention-visualization.html` puts real buttons on the picture, and `labs/decision-tree-builder.html` uses one piece of drawing code for the screen, the small pictures on the left, and the SVG file.

## The layout

The picture fills the whole window. Everything else floats on top of it as a panel that can be folded away, and nobody has to scroll between a control and the thing it changes.

```text
+--------------------------------------------------+
| .bar     what is on the stage       views, tools |
| +------+                            +----------+ |
| |scenes|                            | controls | |
| |      |        .free               |  .sect   | |
| |      |  (the part no panel covers)|  .sect   | |
| |      |                            |  .sect   | |
| +------+      +------------+        |          | |
|               |  caption   |        |          | |
| +--------------------------------+  |          | |
| | dock: play, slider, chart      |  +----------+ |
+--------------------------------------------------+
        .stage lies under all of it
```

```html
<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex">   <!-- search lands on spaces/<slug>/, not on the bare lab -->
<title>… playground | Srinjoy Ghosh</title>
<link rel="icon" type="image/svg+xml" href="../assets/favicon.svg">
<link rel="stylesheet" href="../assets/lab-kit.css">
<script src="../assets/lab-kit.js"></script>   <!-- synchronous on purpose: SGLab must exist first -->
<style>/* only rules for this lab's own drawing */</style>
</head>
<body>
<div class="lab">
  <header class="lab-head">…h1 + a.lab-back…</header>            <!-- hidden when embedded -->
  <div class="studio">
    <section class="stage" aria-label="…"><canvas tabindex="0" role="img" aria-label="…"></canvas></section>
    <div class="free">….corner….corner-left….key…</div>          <!-- small things in the corners of the picture -->
    <div class="bar"><div>….pill…</div><div>….pill.seg…</div></div>
    <div class="card scenes" role="group" aria-label="…">…button.scene (canvas + span)…</div>
    <section class="card dock" aria-label="…">
      <div class="transport">….transport-row, .transport-text, .moment, .dock-tools…</div>
      <div class="dock-body"><div class="strip"><canvas></canvas></div></div>       <!-- optional; this part folds -->
    </section>
    <div class="caption"><p></p><div class="tries">…button.try…</div></div>
    <aside class="card controls" aria-label="Settings">
      <section class="sect"><header><h2>…</h2><button class="quiet">Reset</button></header>….dial….pair….figures…</section>
    </aside>
  </div>
</div>
<script>
(() => {
  'use strict';
  SGLab.studio({ left: 'the shapes', bottom: 'the loss chart', title: 'What everything does', keys: [['Space', 'Play or pause']], tips: { … } });
  …
})();
</script>
```

`SGLab.studio()` comes first in a lab's script, before anything is measured. It turns the headings of the `.sect`s into fold buttons and adds the panel buttons, the `?` list and the keys `H` (only the picture) and `?`. `left` and `bottom` complete the sentence "Hide …". Leave `bottom` out if the dock has nothing to fold.

What makes a lab feel right, in order of importance:

1. **The picture comes first.** It gets the window, and it stays large when the window is small. If something competes with it for room, that something folds.
2. **Work the result out ahead of time, then play it back.** A slider change recomputes the whole run and redraws in the same frame. Play, step and scrub only move a playhead.
3. **Touch the picture, not the panel.** Whatever can be dragged on the stage should be: start points, centers, the view itself. Give it a keyboard way too.
4. **The caption says what to notice**, and each `.try` button changes one thing that proves the point. Run every try and read the outcome before writing its sentence. Once a visitor changes something else, a prepared sentence may no longer be true: replace it with one worked out from the result.
5. **Every control explains itself** (next section).
6. **Open on something worth looking at**, already running.

### Size

All sizes are in `em`. One font size on `.studio` (13 to 15.5 px) scales the interface with the window, and `SGLab.em()` gives the same unit to canvas code, so text on the picture grows with everything else. The page passes in how much height it has (`--room`), and the studio is exactly that tall.

`SGLab.surface(canvas, draw)` returns a view of the canvas in CSS pixels. On the stage, `view.box` is the part that no panel covers. Center the picture in it and let the rest run on under the panels; `box` changes while a panel folds, and `draw` is called every time. `SG3D.camera().frame(points, box, width, height)` does this for a 3D scene.

Below 860 px everything stacks: picture, dock, caption, scenes, settings. Panels don't fold there, but the parts of the settings do.

### Explanations

Every button, slider and switch says what it means when the pointer rests on it, when it gets keyboard focus, and in the list behind `?`.

```js
tips: {
  '#play': () => [playing ? 'Pause' : 'Play', 'Runs through the steps one after another.', 'Space'],
  '.dial:has(#beta)': ['Momentum β', 'How much of the last step is kept: 0 keeps nothing, 0.9 is common.'],
}
```

A key is any selector, a value is `[title, text, key, side]` or a function that gets the element and returns that. Later entries win. Say what the thing does and why someone would touch it, in words a newcomer knows. Give the label in the panel the class `has-tip`. `title` attributes are not used: they are slow, can't be styled, and don't reach the keyboard.

### Settings in a link

```js
SGLab.share(() => new URLSearchParams({ s: scene, k }).toString()); // asked for when a visitor presses Copy link
SGLab.touched();                                                   // after every change, keeps the address current
const k = clamp(Number(SGLab.saved.get('k')) || 3, 2, 8);          // on load; untrusted, so always clamp
```

### Pictures

`node scripts/capture_labs.mjs <slug>` photographs a lab once per color theme and saves the results in `assets/labs/`. The lab opens with `?panels=none`, which leaves only the stage; anything that makes no sense in a still picture gets the class `handle`. There are two kinds of photos, each in two sizes:

- `<slug>-<theme>.webp` (2400 x 1043) stands on the page of the lab until it is launched. It looks like the lab when it opens. It is this wide so that it fits on a laptop's first screen below the heading. A low window still crops up to a quarter of its height, so `air` in the script keeps the subject away from the upper and lower edge.
- `<slug>-<theme>-card.webp` (16:10) stands on the cards, and on the page of the lab in windows up to 860 pixels wide. A card is only about 420 pixels wide on a laptop, so this one is taken with larger text: `TYPE` in the script sets the text size, and everything on the stage grows with it.

`node scripts/capture_previews.mjs <slug>` makes the picture that appears when someone shares a link to the page: `assets/previews/<slug>.jpg`, 1200 x 630, with the page's heading. It exists in the standard theme only. The project pages, `spaces/` and the articles have one as well; an article's shows its first chart. Google advises against titles in the pictures meant for its results, so the structured data of a page names the card photo instead.

What a lab shows in its pictures is set in `LABS` in `scripts/stage.mjs`: the settings it opens with, a script to run `before` the photo, and a `close` version of that script for the small pictures, for example with the camera nearer.

`node scripts/capture_cards.mjs <page>` takes the pictures on the project cards: a close-up of a screenshot in `assets/projects/`, or of one step of the project's page, once per color theme. Run it after replacing a screenshot or changing that step.

Run both `capture` scripts again after changing how a lab looks when it opens. They report script errors in the labs. For a new lab, add it to `LABS` and to `PREVIEWS` in `scripts/capture_previews.mjs`, write its `picture` description and the line for the `card` in `scripts/content.py`, and run `build.py` before the previews, which take their heading from the built page.

`window.lab` exposes a lab's state and main functions, for the picture script and for the checks in `docs/verification.md`.

### When a file goes missing

The kit shows "Part of this playground didn't load" with a **Try again** button when one of a lab's scripts doesn't arrive. If a lab stays silent altogether, its page goes back to the picture and says so (`checkLab` in `assets/main.js`). Neither needs anything from the lab itself.

## Parts

| Class | Use |
|---|---|
| `.pill`, `.seg`, `.icons`, `.icon` | The toolbar: a rounded box, a choice between views (`aria-pressed`), a group of icon buttons. |
| `.scenes` > `.scene` | A picture with its name. Draw the picture with the lab's own code. |
| `.sect` (`header` > `h2` + `.quiet`), `data-closed` | A foldable part of the settings; `data-closed` starts it folded. |
| `.dial` (`span`, range, `output`) | A slider on one line. |
| `.pair`, `.check` | A label with a control on the right; a checkbox drawn as a switch. |
| `.tiles` | Results side by side in a panel: picture, name, one number. `--across` sets how many per row. |
| `.shelf` | The same as one row in the dock. |
| `.figures` | Large numbers with a small label. |
| `.key` (`.scale-bar`, `.scale-ends`) | Legend of a color ramp. |
| `.explain` | A short paragraph in the settings. |
| `.chip`, `.try`, `.quiet` | Small buttons: a setting, a suggestion in the caption, a reset. |
| `.when-open`, `.when-folded` | Shown while the dock's chart is open, or folded. |

## `SGLab`

| Member | Purpose |
|---|---|
| `studio(options)`, `explain(tips)`, `setPanel(name, open)`, `isOpen(name)` | The layout, as above. Panels are `left`, `right`, `bottom` and `note`. |
| `zoomer(by, home)` | Zoom buttons for the corner of a picture. `by(factor)` zooms, `home()` goes back. |
| `surface(canvas, draw)` | A canvas that fills its box at any proportion: `{ctx, width, height, dpr, box, begin(), at(event), resize()}`. |
| `em()` | The interface's unit in pixels, for text and marks on a canvas. |
| `scheduler(draw)` | Returns a function that runs `draw(now)` once on the next frame, however often it is called. When an animation has several phases, make sure the last frame of one asks for the first frame of the next. |
| `series`, `color(slot)`, `nameOf(slot)` | The eight categorical colors of the theme, in fixed order, and what to call them in a sentence. |
| `shape(slot)`, `marker(ctx, slot, x, y, r, options)` | Marker per slot. `options`: `color`, `shape`, `ring`, `ringWidth`, `ringColor`. |
| `ramp(t)`, `rampRGB(t)`, `rampCSS` | How much, `t` in 0..1. |
| `diverging(t)`, `divergingRGB(t)`, `divergingCSS`, `pos`, `neg`, `word('pos')`, `word('neg')` | Which side of zero, `t` in -1..1, and what the two colors are called. |
| `land`, `landRGB(t)` | Height of a surface. Darker than the series colors, so that lines on top stand out. |
| `ink()`, `muted()`, `faint()`, `grid()`, `axis()`, `plot()`, `accent(n)` | Colors of the interface. |
| `toRGB(hex)`, `fade(hex, alpha)`, `inkOn(rgb)` | Helpers. `inkOn` picks dark or light text for a colored background. |
| `onTheme(listener)` | Called after the theme changed. Redraw everything, including pictures that were drawn once and kept. |
| `tooltip.show(clientX, clientY, html)`, `tooltip.hide()`, `escapeHTML(text)` | Values under the pointer. Escape any text a visitor typed. |
| `share(describe)`, `saved`, `touched()` | Settings in a link, as above. |
| `syncRanges()`, `resize()`, `embedded`, `reducedMotion`, `bare` | Refresh slider tracks after setting `value` from code; report the height again; skip animation that isn't needed when `reducedMotion` is true. |

## `SG3D`

| Member | Purpose |
|---|---|
| `camera({yaw, pitch, zoom, fov, target})` | World space is right-handed with z up. `update(width, height)`, then `project(x, y, z)` gives `[screenX, screenY, depth]`; `ray(px, py)` goes the other way; `frame(points, box, width, height)` returns the `{distance, shift}` that make the points fill a part of the canvas; `fit(corners, marginX, marginY)` does the same for a whole canvas; `matrix` feeds a WebGL layer. |
| `orbit(element, pose, {change, tap, hover, leave, enabled, pitch, yaw, inertia, tilt})` | Drag to turn, pinch or Ctrl + wheel to zoom, arrow keys when focused. A plain wheel and vertical swipes still scroll the page. `tap` is a press without movement. A finger turns the scene sideways only, unless `tilt` is on. |

## `SGTable`

| Member | Purpose |
|---|---|
| `read(text, name)` | CSV text in, `{name, rows, columns, notes}` out. A column is `{name, kind, values, gaps, levels}`: numbers with `NaN` for gaps, or text with `''` for gaps and its `levels`, most common first. Throws an `Error` with a sentence for the visitor when there is no table in the text. `notes` are sentences too, about rows and cells that were odd. |
| `receive({button, done, fail, over})` | Takes a table from a button, from a file dropped anywhere, or from the clipboard, and hands its text to `done(text, name)`. |
| `write(lines)`, `download(name, content, type)` | Cells to CSV text, and any content to a file. |

Escape every name and value from a table before it goes into HTML.

## Color

The playgrounds follow the site's color theme. Each theme has its own palettes in `PALETTES` (`assets/lab-kit.js`), and each set was checked on its plot surface for lightness, chroma, contrast (3:1) and for neighbors that stay apart with full and with color-blind vision. Don't pick colors by eye, and don't write a color into a lab.

On a canvas, use hex values or `rgb()` only. Some browsers can’t read `color-mix()` or `var()` there, and `addColorStop()` then stops the whole playground.

1. **Which one** (categories): `SGLab.color(slot)` in slot order. Never cycle past eight, and never recolor a series when another is switched off.
2. **Where any two can touch**, as in a scatter plot, only the first three slots are safe on their own. Draw points with `SGLab.marker`, which pairs every slot with its own shape, or put a letter on them.
3. **How much**: `SGLab.ramp`. One hue; low values recede into the surface, high values get lighter. No rainbows. Show a `.key`.
4. **Which side of zero**: `SGLab.diverging`. The middle is a neutral grey.
5. **Status** (`--good`, `--warning`, `--critical`) means state only, always with an icon or a label.
6. Text and values wear `--ink`, `--muted` or `--faint`, never a series color. Put a colored swatch beside the text instead.
7. A sentence that names a color is a function that asks `SGLab.nameOf()` or `SGLab.word()`, so it stays true in every theme.
8. Grids and axes are solid hairlines. Two or more series get a legend or direct labels, and a value must also be readable without hovering.

## Rules

- Counts and claims shown to a visitor come from the calculation, not from the text.
- Nothing random without a seed, so the same settings always give the same picture.
- No emoji in the interface and no network requests. Data ships as a script; third-party libraries come from `assets/vendor/`.
- Inline scripts must pass `node --check`; `python scripts/check.py` enforces this along with unique IDs, a `<title>` and `lang`.
