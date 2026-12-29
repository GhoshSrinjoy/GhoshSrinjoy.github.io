# Verification record

20 September 2026

- All 12 original Google Sites pages were inspected, including rendered content inside the embedded applications.
- All 14 linked project READMEs were retrieved and reviewed.
- The Medium article, quantization explorer, and external object-detection page were retrieved.
- Generated 12 main portfolio/lab-wrapper pages, a 404 page, and eight original embedded documents (seven labs plus the clustering comparison table).
- `python scripts/check.py` passes: 21 HTML documents; 238 local links and resources; unique IDs; document language and titles; local font assets; syntax checks for application JavaScript and the original inline lab scripts.
- Lab algorithms were retained. Changes inside the migrated documents are dependency paths, shared styles, accessibility/resize helpers, explanatory notes, and PCA canvas colors.
- The portable preview's bundled page scripts were separately syntax checked.

## Remaining verification

Live visual QA and browser interaction testing of the rebuilt pages have not been completed. The available cloud browser rejected the local file preview under its URL policy. The next verification should inspect the deployed GitHub Pages site at desktop and phone widths, exercise project filtering and the mobile menu, and launch each playground.

The checked-in static files are ready for GitHub Pages. Deployment settings and live browser verification are separate from the static checks recorded above.

## Visual redesign

20 September 2026

- Replaced the visual system (typography, color, layout, motion) without changing the content in `scripts/content.py` or the lab algorithms. The lab theme received a palette and radius update plus a contrast fix for inline stat labels.
- `python scripts/check.py` passes: 21 HTML documents; 264 local links and resources.
- Rendered in headless Chrome at 1440x900, 1024x768, 820x1180, and 390x844 (phone emulation): home, projects, spaces, a lab page, articles, contact, and 404. No console errors or uncaught exceptions on the pages served locally. The 404 page resolves its assets only under `/portfolio/`, as before.
- Exercised: project filtering and search, the empty state, all three accent themes, the mobile menu, hover states (spotlight, tilt, cursor labels), all five point-cloud shapes, click navigation between pages, and launching the K-Means playground inside the new shell.
- `python scripts/package_preview.py` now runs on Windows; it previously failed with a `UnicodeEncodeError` because files were written with the system code page.

### Remaining verification

- Cross-document page transitions were exercised in Chromium only. Safari 18.2+ supports them; Firefox falls back to normal navigation. Neither was tested here.
- Animation smoothness and GPU cost were not measured on real hardware; headless rendering used a software rasterizer.
- The deployed GitHub Pages site has not been checked after this change.

## Playground rebuild

20 September 2026

- All seven playgrounds and the clustering comparison table were rebuilt on the lab kit (`docs/lab-kit.md`). `assets/lab-theme.css`, the old `!important` override sheet, was removed; nothing references it.
- `python scripts/check.py` passes: 21 HTML documents; 278 local links and resources; every inline lab script passes `node --check`.
- Each lab was exercised in headless Chrome standalone at 1240x900 and in phone emulation at 390x844, then launched inside the sandboxed frame on its portfolio page. No console errors or uncaught exceptions, and no horizontal overflow at 390px, in any of them.
- Data colours: the categorical palette was run through a palette validator against the plot surface `#0b0d16` (lightness band, chroma floor, adjacent colour-vision-deficiency separation, normal-vision separation, 3:1 contrast: all pass). Only the first three slots stay distinct when any two marks can touch, so scatter plots pair every slot with a marker shape.
- The decision tree's new sample, Fisher's Iris (150 rows), was checked against the published dataset: overall and per-species column means match exactly. On it the lab grows the textbook CART tree (root split `petal_length <= 2.45`).
- The gradient descent lab checks each analytic gradient against a central finite difference on load; the largest relative gap measured was 6.6e-10.

Defects fixed, by lab:

- K-Means: status stuck on "Running" after convergence; 148 points for N=150 (remainder dropped); near-identical cluster colours; Reset during a run threw a TypeError; raising K after initialisation crashed the assignment step; an unbounded search loop when placing cluster centres.
- PCA: white panels with invisible titles; 198 points for N=200; the 3D view drew no points before the first run.
- Decision tree: root label clipped and the tree unfitted; errors shown through `alert()`, which the sandbox blocks.
- Neural network: visualization tabs blank on load; the label defaulted to 0 with auto-correct on, so Predict taught the network that any non-zero drawing was a 0; training could be started twice at once.
- Gradient descent: learning-rate and momentum sliders had no effect until the optimizer type changed; momentum and Adam state carried over between runs; pressing Play repeatedly multiplied the speed; a diverged run was silently moved to the origin; the self-test took a real step; display settings wiped the run; smoothing was baked into stored values; step labels drifted after 1,000 steps; contour lines were mostly missing because of a bit-mask comparison bug in the marching-squares code.
- Attention: Sankey labels and next-token bars unreadable; duplicate tokens now get separate lanes; more than 10 tokens are capped with a message.
- Manifold: rainbow colouring replaced by a one-hue ramp shared by both views; default camera now shows each dataset as a surface.

### Remaining verification

- Real devices, Safari and Firefox were not tested. Touch drawing and drag-to-rotate were only driven with synthetic pointer events.
- The SVG and JSON exports in the tree builder report success, but the downloaded files were not opened and inspected.
- Frame rate was not measured on real hardware; headless rendering used a software rasterizer.
- Fonts inside the sandboxed lab frames fall back to the system font on a plain local server, because it sends no CORS header. GitHub Pages does send `Access-Control-Allow-Origin: *`, which was confirmed on the live site.

## Search and content update

23 December 2026

- Every page has a title that names its topic, one H1 that matches, and its own description. `scripts/check.py` now checks this, along with canonical links and a sitemap that lists exactly the indexable pages: 23 HTML documents, 318 local links and resources, 14 indexable pages, all pass.
- The attention page moved to `spaces/attention-visualization/`. The old, misspelled address redirects; checked in Chrome, it lands on the new page.
- New pages: `projects/overleaf-mcp/` and `projects/ghost-job-radar/`. Their facts were checked against the project READMEs on the same day.
- The clustering comparison on the K-Means page is now a normal table in the page instead of a frame, so search engines can read it. `labs/k-means-1.html` was removed.
- Changed pages were rendered at 1440x900 and in phone emulation at 390x844: no overflow and no script errors. All seven playgrounds launch from their pages.
- Fixed on the way: the bottom of the "j" and "y" in the home page heading and in the italic accent words was cut off, and `scripts/package_preview.py` failed on Windows because of the Analytics tag's external address. The offline preview now leaves that tag out, so it can't count visits.

## Gradient descent playground, second generation

23 December 2026

- The lab was rewritten on the new studio layout (`docs/lab-kit.md`): a WebGL terrain with contour lines, five optimizers side by side, a loss chart that doubles as a timeline, formulas typed by the visitor, and settings that travel in a link.
- Mathematics: symbolic gradients and second derivatives match central finite differences to 2.7e-8 or better on eight functions. Formulas are parsed, never evaluated as code; malformed ones are rejected with a readable message.
- Every caption and every one-click experiment was run and its outcome read back before its sentence was written. The rates each landscape opens with come from a search over learning rates.
- In Chrome: opens inside its page and fits the window at 1366x650, 1440x790, 1536x730 and 1920x960. Checked in phone emulation at 390x844, with motion off, without WebGL (a flat map replaces the 3D view), in full screen, in all three themes, and through a copied link. No console errors and no sideways scrolling.
- Checked by driving real pointer and key events: dragging the start, clicking the surface, turning the view, scrubbing the chart, stepping, typing good, bad and hostile formulas, and opening links with nonsense values.
- Found and fixed while testing: after a change of landscape the run didn't start until the mouse moved, because the last frame of the transition never asked for the next one.
- Playback inside the page ran at 145 frames per second on the development machine (discrete GPU). Slower hardware, Safari and Firefox were not tested.

## Manifold learning playground, second generation

23 December 2026

- The handcrafted projections were replaced by working implementations of PCA, Isomap, LLE, Laplacian eigenmaps, t-SNE and UMAP, on the studio layout. Shapes turn in 3D and unroll into the map, A and B can be dragged to compare the straight distance with the distance along the links, and visitors can draw a shape of their own.
- Compared with scikit-learn and umap-learn 0.5.12 on 500 identical points (Swiss roll, S-curve, sphere, clusters). PCA, Isomap, LLE and Laplacian eigenmaps give the same maps: the difference after rotation and scaling is 1.8e-11 or lower on the first three. On fully separate clusters LLE and Laplacian eigenmaps have no single right answer, and the maps differ.
- t-SNE ends at a loss of 0.475, 0.346, 0.573 and 0.333; scikit-learn reaches 0.457, 0.324, 0.584 and 0.312. Trustworthiness, a standard score for kept neighbors, agrees within 0.003. UMAP builds exactly the same weighted neighbor pairs as umap-learn, and its trustworthiness agrees within 0.001.
- Every caption and every one-click experiment was run and its picture looked at before its sentence was written. After any other change the caption is worked out from the result; all 48 combinations of shape and method were read back.
- Checked by driving real pointer and key events: turning, hovering, dragging A and B, drawing lines (also straight ones and ones that cross themselves), all sliders and switches, the keyboard, copied links and links with nonsense values.
- Checked in Chrome inside its page at 1024x700, 1366x650, 1440x790 and 1920x960 and at 820x1100, in phone emulation at 390x844, in all three themes and with reduced motion. No sideways scrolling and no script errors. All six methods together take about 1.6 seconds for 700 points and 3.5 for 1,000, spread over many frames; playback stayed at the display's 145 frames per second.
- New for all playgrounds: when a file doesn't arrive, the visitor gets a message and a way to try again. Tested with a server that drops chosen files on purpose.
- Not tested: Safari, Firefox and real phones.

## Attention playground, second generation

23 December 2026

- The random patterns, the fixed ribbons and the fixed list of next words are gone. The playground now works out scaled dot-product attention from queries and keys. Their weights are set by hand so that each head has one job (pronouns, the word before, the same word, nearby words, or a mix); the page and the playground say so.
- Every weight was calculated again in Python with numpy, from the word vectors and two fixed tables per head: 9 sentences, 7 heads and 5 combinations of the switches, 315 cases. The largest difference is 3.6e-15. Each row adds up to 1, and later words get exactly 0 when the mask is on.
- Captions take their numbers from the calculation. All 17 scenes and one-click changes were pressed and read next to the weights; after any other change the caption is worked out from the result.
- Checked by driving real pointer and key events: words, matrix cells, rows of the calculation, playback, all sliders and switches, the keyboard, typing (empty field, markup, a 45-letter word, Japanese, emoji), copied links and links with nonsense values. Typed text is always shown as text.
- Checked in Chrome inside its page at 1024x700, 1366x650, 1440x790 and 1920x960 and at 820x1100, in phone emulation at 390x844, in all three themes, with reduced motion, and with 16 long words. No sideways scrolling and no script errors.
- Not tested: Safari, Firefox and real phones.

## Playgrounds that fill the window

23 and 24 December 2026

- All seven playgrounds moved to the second lab kit (`assets/lab-kit.css`, `assets/lab-kit.js`): the picture fills the window, and the panels around it fold away.
- Each of the seven was driven with a real mouse and keyboard in headless Chrome: every button, slider and switch, all scenes and one-click experiments, dragging on the picture, links with settings (including malformed ones), and changing the color theme while it runs. No console errors.
- Every visible control in every playground shows an explanation on hover. A test walks through all of them.
- The page around them: shared links, Copy link, full screen, the theme button while a playground runs, a playground that doesn't arrive, and a playground with a missing script. A page loads only the picture of the current theme.
- The neural network was tested at 52 combinations of window size (330 to 2,300 pixels wide) and network size (2 to 128 neurons): nothing sticks out and nothing overlaps the panels.
- K-Means was checked at ten window sizes from 360 to 2,039 pixels wide, with pictures from 1 × 1 to 2,400 × 900 pixels, a file that isn’t a picture, and 300 sprayed points. The text of every scene was compared with what the run really does there.
- PCA's eigenvalues and eigenvectors agree with NumPy to 14 digits on the iris, penguin and car tables, raw and standardized, and on a table with 196 columns. Its CSV reader was tried with commas, semicolons and tabs, decimal commas, missing names, gaps, uneven rows, 20,000 rows, HTML in names, and files that aren’t tables.
- The decision tree asks the same questions as scikit-learn 1.6.1 (`DecisionTreeClassifier` and `DecisionTreeRegressor`, best first) on the iris, penguin and car tables and on random numbers, with Gini, entropy and the squared error and with smallest groups of 1 and 5. After every question the mix and the score are the same to 13 digits, apart from ties, where either question is as good.
- The Python code it saves was run on every row of six tables (3,427 rows, with gaps, quotes, markup and umlauts in names) and gives the same answers as the picture. The SVG files were opened and looked at, from 5 to 211 questions.
- What its texts claim was checked on 99 different splits: the first question about the Titanic is always about sex, a level border always takes one question, and on the checkerboard a first cut through the middle leads to the shorter tree 98 times.
- Data colors were run through the palette validator for each of the three themes on its own plot surface.

What the neural network can do, measured with the code that visitors run:

| Network | Test | Right |
| --- | --- | --- |
| The one that ships | MNIST, 10,000 test digits | 98.25% |
| The one that ships | All 3,498 pen digits by the 14 test writers | 97.11% |
| The one that ships | The 1,000 of them that ship with the playground | 96.6% |
| Trained in the browser with the settings it opens with | The same 1,000 | 94.6% |

The version before learned from synthetic digits and read 24 to 34% of real ones.

## Playground cards and pictures

24 December 2026

- The home page and `spaces/` show photos of the playgrounds instead of line drawings, in the visitor's color theme. They were looked at in all three themes and at the size they have on a card.
- Checked in Chrome at 2039x1343, 1440x860, 1366x650 and 900x1180 and in phone emulation at 390x844: two large pictures in the first screen of `spaces/`, no gap in the last row, no sideways scrolling.
- Scrolled to the end, `spaces/` loads 8 photos, the home page 5, and the home page on a phone 3, all of the current theme only. No photo is stretched.
- Cards work with mouse and keyboard and without scripts. Read aloud, a card's link is the name of the playground, followed by its description.
- The card of the object detection demo is a photo of the published demo. Taking it revealed that the demo never drew the names of the objects it found; that is fixed in its own repository. Two of the three models in its menu (YOLOv8n and DETR) didn't load. The demo was rebuilt on 24 December 2026 with models that do, and the card shows the new one.

- The picture on each playground's page has to fit on the first screen. Share of its height that shows there, before and after the wider photos and the compact heading:

  | Window | Before | After |
  | --- | --- | --- |
  | 2039x1343 | 78% | 100% |
  | 1440x860 | 50% | 83% |
  | 1920x960 | 46% | 74% |
  | 1536x730 | 36% | 59% |
  | 1366x650 | 32% | 56% |

  Phones used to show 54% of its width and now show the whole card photo. The play button is on the first screen at all 13 sizes measured.
- All seven playgrounds launch from their page and fill the window. The picture stays until the playground has drawn its first frame, and its edges fade instead of ending in a line.
- Pages that were not part of this change are identical pixel for pixel (articles, contact, projects and two project pages, animations off).

- Each playground, both project pages and `spaces/` have their own picture for shared links: 1200 x 630 and at most 152 KB. [WhatsApp](https://developers.facebook.com/docs/whatsapp/link-previews) wants less than 600 KB, [LinkedIn](https://www.linkedin.com/help/linkedin/answer/a521928) at least 1200 x 627. `scripts/check.py` checks size, weight and description, and that no two pages share one.
- The offline preview from `scripts/package_preview.py` shows the new pictures and launches a playground.

### Remaining verification

- Safari, Firefox and real phones were not tested. Touch was emulated.
- How LinkedIn, WhatsApp and the others show the link pictures was not tested, because that takes a post or a message there.

## Answers, articles, and dates

24 December 2026

- Every playground page answers three to five questions that people really type into Google or ask on Stack Exchange, with what the playground shows. The articles page, the home page and the project descriptions say in plain words what is behind them.
- New pages: two articles and `projects/pdf-chat/`.
- Playgrounds, projects and articles name their author and the day of the last change. `scripts/check.py` compares that day with the structured data and the sitemap, and refuses a day to come.
- Rendered at 2039x1343, 820x1180 and in phone emulation at 390x844: home, projects, the three project pages, spaces, contact, articles and both articles. The seven playground pages at 1440x900. No sideways scrolling anywhere. Tables stack on phones, so no column is cut off.
- Share of a playground's picture that shows on the first screen, now that the heading is shorter:

  | Window | Before | Now |
  | --- | --- | --- |
  | 2039x1343 | 100% | 100% |
  | 1920x960 | 74% | 99% |
  | 1440x860 | 83% | 100% |
  | 1536x730 | 59% | 80% |
  | 1366x650 | 56% | 76% |

Later the same day:

- Third article, `articles/gguf-quantization-levels/`. Every number, table and chart in it is read from `research/gguf-levels/results.json`, and the build stops if a new measurement no longer fits what the text says about it.
- Bars in pairs are true to scale. They used to be cut off at the end of their column, so that 84% and more than 99% looked the same.
- Tables with small bars keep all four columns on a phone.
- The card of the object detection demo shows the rebuilt demo and loads a smaller file on small screens.
- Rendered at 2039x1343 (ember), 1440x900 (aurora), 820x1180 (acid) and in phone emulation at 390x844 (ember): the new article, the article with the paired bars and the list of articles. No sideways scrolling.

### Remaining verification

- Safari, Firefox and real phones were not tested.

## Other browsers, and the pages of two packages

24 and 25 December 2026

Everything before this section was tested in Chrome only. This is what ran in other browsers on Windows. "WebKit" is Safari's engine as it comes with Playwright.

| What | WebKit | Firefox 118 | Firefox 162 |
| --- | --- | --- | --- |
| All 34 pages of the portfolio, opened and scrolled to the end, on 25 December | 1440x900, 390x844 | 1440x900, 390x844 | 1440x900, 390x844 |
| The same with the nine pages of the quantization guide, on 24 December | 320x640, 360x740, 390x844, 768x1024, 1024x768 | 320x640, 360x740, 390x844, 2039x1343 | 1440x900 |
| All 19 walkthroughs, played to the end, with every step and entry opened | 1440x900, 390x844 | 1440x900, 390x844 | 1440x900 |
| Every slider, menu, and button in the seven playgrounds and in the guide | 1440x900, 390x844 | 1440x900 | not tested |
| All seven playgrounds, started from their page on the live site | 390x844 | 1440x900 | 1440x900 |
| Phone menu, color themes, project filters, and search | yes | yes | yes |
| The training report in its frame | 1440x900, 390x844 | 1440x900 | 1440x900 |

- What didn't work there is fixed in `assets/lab-kit.js`, `assets/walk.css`, `assets/styles.css`, and the manifold playground.
- Links and code in the texts of the steps are shown as links and code. On six project pages, visitors saw the raw tags instead. `scripts/check.py` now refuses pages with visible tags.
- The pages of hushed and Universal Report Generator, in Chrome at 2039x1343 (ember), 1440x900 (aurora), and in phone emulation at 390x844 (acid): every step was looked at.
- The embedded training report was used like a visitor would, in Chrome and in the three browsers above: open a warning, search, fold, switch to dark mode, read values from the chart, zoom, show the chart as a table, and copy. The two reports about stopped programs were opened, and their marks were clicked. The frames only allow scripts and, after a click, copying.
- Lines of code were cut off at the side in some windows. All 19 walkthroughs were measured in Chrome at eight sizes from 390 to 2039 pixels: now every line of code fits or continues on the next one. Windows with a lot of text still scroll up and down.

### Remaining verification

- Safari itself and real phones were not tested.
- In Firefox 162, the controls of the playgrounds and the walkthroughs at phone width were not tested.

## SummarizeFlow 2.0

25 December 2026

- The page of SummarizeFlow and its card are new, because the project is a new program. The walkthrough can show pictures without a frame (`bare` in `scripts/walk.py`), for windows that float.
- Looked at every step of the page in Chrome at 2039x1343 (ember), 1440x900 (aurora), and in phone emulation at 390x844 (acid), two steps also while they play by themselves, and the whole page at 1440x900. No script errors.
- Played, held, stopped, and used with the keyboard in Chrome at 1440x900 and 390x844, also without motion and without scripts, together with the page of PDF Chat.
- Measured in Chrome at seven sizes from 360 to 2039 pixels, together with PDF Chat and Kala: no line of code or text is cut off at the side.
- Every step, entry, and point opened in WebKit and Firefox 118 (1440x900 and 390x844) and in Firefox 162 (1440x900), together with Kala.
- Looked at the pictures without a frame in WebKit (1440x900, 390x844) and Firefox 162 (1440x900). WebKit on Windows draws every weight of the site’s font as the thinnest one. Safari has supported fonts with several weights in one file since version 11, so this only concerns the tests.
- All 34 pages opened and scrolled to the end in WebKit (1440x900, 390x844), Firefox 162 (1440x900), and Firefox 118 (390x844).
- In steps 2 and 3, the text was only 12.5 pixels high at 2039x1343. Its size was worked out from the longest line, even though that line wraps, and one function had 53 lines. Now `scripts/walk.py` reckons with lines that wrap, a function of 23 lines is the example, and the notes about the novel are cut to whole sentences. At 2039x1343, the text is 16 to 20 pixels high, and nothing has to be scrolled. In smaller windows, the whole function still has to be scrolled, by 18 pixels at 1920x1080 and 111 at 1440x900. The shortened one and the notes fit there. Measured at eight sizes from 390 to 2039 pixels, and every step opened again in Chrome (1440x900, 390x844), WebKit (2039x1343), and Firefox 118 (1440x900).
- The app itself was not started on a desktop for this page. Its interface ran in a browser, and its own code did the reading and answering.

### Remaining verification

- Safari itself and real phones were not tested.
- The app's ChatGPT and Claude connections were not used. The page only says what its code and its README say about them.

## Diagrams that explain themselves

25 December 2026

- In large windows, the diagrams of the walkthroughs were small boxes far apart, up to 461 pixels at 2039x1343. Now `assets/walk.js` puts the explanations into the boxes, in the largest text that fits. Where there isn't enough room, the boxes stay small, and the explanations show up next to them as before. The lists of steps and choices grow with the window.
- In windows between about 900 and 1,300 pixels wide, some names stuck out of their boxes. Earlier tests had missed that. Names that don't fit beside their icons now go below them.
- All 32 diagrams measured in Chrome at 2039x1343, 1920x1080, 1440x900, 1280x720, 1024x768, 901x800, and in phone emulation at 390x844: no box leaves the picture or touches another one, and no text is cut off. Looked at all of them at 2039x1343 and at some at the other sizes. Three diagrams at 2039x1343 have an empty cell of about 350 pixels between two boxes that aren’t connected (Kala, DeepSeek OCR, Dev on Demand). Connected boxes are at most 106 pixels apart from top to bottom.
- All 19 walkthroughs with every step, entry, and box opened: in Chrome (1440x900 and 390x844, also with the keyboard, without motion, and without scripts), WebKit (2039x1343, 1024x768, 390x844), Firefox 118 (2039x1343), and Firefox 162 (1440x900).
- Fitting the text costs a few milliseconds when the window changes, measured on the pages of ChatRoom and Kala, also with the processor four times slower.
- The link previews of SENSATION and Web Search MCP were taken again, because they show a diagram.

## SENSATION 2.2

29 December 2026

- The page of SENSATION, its card, and its link preview are new, because the project is a new program. Links can now stand in the cells of a table (`data_table` in `scripts/build.py`), and a page can name the picture that search results may show (`picture`).
- Looked at every step in Chrome at 2039x1343 (ember), 1366x768 (aurora), and in phone emulation at 390x844 (ember, aurora), and at the whole page at 2039x1343 and 390x844.
- Opened all seven steps, four choices, and 29 points in Chrome (2039x1343, 1366x768, 1024x768, 390x844, 360x740), WebKit (2039x1343, 390x844), Firefox 118 (1440x900), and Firefox 162 (1440x900), in all three color themes: every explanation shows up inside its picture, no point is hidden, no text is cut off, no script errors. The same test on a page that was broken on purpose found the mistakes. At 360x740, the text window has to be scrolled by 96 pixels.
- Every step played by itself in Chrome at 1440x900 and 390x844 and went on to the next one on time.
- In WebKit, the pictures on all project cards were 16% too low, so their lower edge was cut off. They now have a given width (`.card-shot` in `assets/styles.css`) and the same shape in Chrome, WebKit, and Firefox 118.
- On phones, a picture without a frame covered the note below it. Only pages with such a note changed.
- All links that lead out of the page answered, among them the download of the app and the four models.

### Remaining verification

- Safari itself and real phones were not tested.
- The app has not run on a real phone in this version. The page says so.
