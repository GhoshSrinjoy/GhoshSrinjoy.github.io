# Srinjoy Ghosh · Portfolio

A portfolio for Srinjoy Ghosh, AI/ML engineer and researcher. A living aurora backdrop, glass surfaces, large fluid typography, morphing page transitions, and the original interactive ML playgrounds.

## Included

- Home and engineering profile, with selected work and writing.
- The full project archive, with category filters, text search, technology tags, and repository links, plus a page for each project that shows step by step how it works, with real outputs and pictures.
- Three articles built on measurements in `research/`, plus links to an interactive guide on quantization and an article on clustering.
- Seven locally hosted interactive ML labs, each with a short explanation of the idea behind it, plus a card for the object detection demo in its own repository.
- Contact page with email, phone, LinkedIn, and the author's GitHub profile.
- Keyboard navigation, visible focus styles, a mobile menu, reduced-motion support, and a motion toggle.
- Three accent themes (Aurora, Ember, Acid), switchable from the header or footer and remembered between visits.
- Self-hosted fonts and pinned local JavaScript dependencies. The portfolio and seven local labs do not require a CDN connection.

## Run locally

No npm install or build service is required. With Python 3 installed, run this from the repository root:

```sh
python -m http.server 8000
```

Then open `http://localhost:8000` in your browser.

## GitHub Pages

The site is live at https://ghoshsrinjoy.github.io/, published from the `GhoshSrinjoy.github.io` repository. The checked-in HTML is ready to publish: in repository **Settings → Pages**, select **Deploy from a branch**, then **main** and **/ (root)**. The `.nojekyll` file enables direct static-file hosting. Links and assets use relative paths, so the pages also work from a project subdirectory. The one exception is `404.html`, which GitHub serves at any missing URL, so its `<base>` points at `SITE_URL` in `scripts/build.py`; change that if the site moves. The build also writes `sitemap.xml`, `robots.txt`, and each page's canonical link from `SITE_URL`, so search engines credit that address rather than a mirror. Internal links name folders (`projects/`) rather than `projects/index.html`, so each page has one address. Shared links show `assets/og-image.png` (1200×630) as their preview image. The home page carries structured data for the site and its author, and every page below it describes itself and its breadcrumb (Home › Spaces › K-Means clustering) the same way, from `page_schema` in `scripts/build.py`. The standalone lab files in `labs/` carry `noindex`, so search results point to their `spaces/` pages instead. The sitemap also lists the pages on the same host that other repositories publish and the portfolio links to (project web apps, articles, the external lab), taken from the `SITE_URL` links in `scripts/content.py`. The sitemap is submitted in Google Search Console as `sitemap.xml`. Every generated page loads the Google Analytics tag for `GA_MEASUREMENT_ID`, also set in `scripts/build.py`; the standalone lab files in `labs/` do not, since they normally run inside a page that already counts the visit.

## Edit content

Edit `scripts/content.py`, then regenerate the pages:

```sh
python scripts/build.py
```

- `PROJECTS` holds the project cards, in display order. `FEATURED` in `scripts/build.py` picks the three on the home page.
- Every project has its own page at `projects/<page>/`. `page` is its address, and its content is a file in `scripts/pages/`, listed in `SLUGS` there. `scripts/walk.py` explains the screens a step can show. Pictures live in `assets/projects/`, recorded outputs in `research/projects/`.
- `node scripts/capture_cards.mjs <page>` takes the picture on the project's card: a close-up of a screenshot, or of a step of its page. A new project needs an entry in the `CARDS` list of that script.
- `node scripts/capture_previews.mjs <page>` makes the picture that appears when someone shares a link. A new page needs an entry in the `PREVIEWS` list of that script.
- `LABS` holds the playground pages: search title, heading, quick start, and the "how it works" text. A lab with an `old_slug` keeps a redirect at that address, so old links go on working.
- Titles for the section pages are `SECTION_TITLES` in `scripts/build.py`.
- `scripts/articles.py` holds the articles on this site. Their numbers and charts are read from the results in `research/`, next to the scripts that made them.
- `published` and `updated` are set by hand, and only when a page really changed. The page, its structured data, and the sitemap show the same day. `UPDATED` has the days of the section pages.

The shared visual system lives in `assets/styles.css`; navigation, search, filtering, pointer effects, themes, and lab launch behavior live in `assets/main.js`. The WebGL aurora backdrop and the hero's morphing point cloud live in `assets/fx.js`.

### Design system

- **Tokens.** Colors, radii, easing, and font stacks are CSS custom properties at the top of `assets/styles.css`. Each accent theme only overrides `--a1`, `--a2`, `--a3`, and `--warm`; the canvases read the same variables, so a new theme is one CSS rule plus an entry in `THEMES` in `scripts/build.py`. To change the default theme, edit the `:root` values.
- **Type.** Geist (variable, 100 to 900) for interface and headlines, Instrument Serif Italic for the gradient accent words (`<em>` inside a headline), and Geist Mono for labels.
- **Page transitions.** Navigation uses the cross-document View Transitions API: the next page opens from the click point, while the nav indicator, lab visuals, and project cards travel to their new positions through matching `view-transition-name` values. Browsers without support navigate normally.
- **Motion.** Every animation respects the footer toggle and the operating system's reduced-motion setting. With motion off, the backdrop and point cloud hold a still frame.
- **Progressive enhancement.** Content is fully readable without JavaScript or WebGL. A CSS gradient backdrop stands in when WebGL is unavailable.

Run the static integrity checks with Python and Node.js. They cover links, resources, IDs, script syntax, what search engines read (unique titles and descriptions, one H1 per page, canonical links, and a sitemap that matches), and the pictures for shared links:

```sh
python scripts/check.py
```

Create a self-contained HTML preview and clean source ZIP in the adjacent `deliverables` directory:

```sh
python scripts/package_preview.py
```

The portable preview bundles all pages and lab dependencies into one file. Its links and lab launch buttons work through a preview-only router; the deployed website uses normal static HTML URLs.

## Labs

The playgrounds began as the embedded applications on the author's Google Site. They have since been rebuilt by hand on a shared lab kit, `assets/lab-kit.css` and `assets/lab-kit.js`: the picture fills the window, the panels around it fold away, and every control explains itself on hover, on keyboard focus and in a list behind the `?` button. `docs/lab-kit.md` documents the kit, and `labs/gradient-descent-visualizer.html` is its reference implementation.

Data colors follow the site's accent theme, live, even though each lab runs in a sandboxed frame. Each theme has its own palettes, checked for color-vision deficiency and contrast on its plot surface: categories use fixed colors paired with marker shapes or letters, magnitudes use a one-hue ramp, and signed values run from one color through grey to the opposite one.

Each lab launches on demand to avoid running expensive visualizations in the background. Until then its page shows a picture of the playground itself in the visitor's theme, taken with `node scripts/capture_labs.mjs`. The cards on the home page and in `spaces/` show photos from the same script, with larger text and marks. `node scripts/capture_previews.mjs` makes the pictures that appear when someone shares a link to a playground or project. **Copy link** shares a playground with its current settings, **Full screen** fills the screen with it, and **New tab** opens it on its own. The PCA and decision tree playgrounds read a visitor's own CSV file. It is processed in the browser and never leaves the device.

The manifold playground contains working implementations of PCA, Isomap, LLE, Laplacian eigenmaps, t-SNE, and UMAP; `docs/verification.md` compares them with scikit-learn and umap-learn. The attention playground works out real attention (queries, keys, scaling, softmax) from weights that were set by hand, and its page says so; it isn’t a trained model.

To fetch the untouched originals for comparison:

```sh
python scripts/migrate_labs.py --fetch
```

This saves them to a folder outside the repository and never writes into `labs/`. Source URLs and local destinations are recorded in `docs/lab-provenance.json` and `docs/source-inventory.md`.

## Project structure

```text
index.html                 Home
projects/index.html        Searchable project archive
projects/*/index.html      Pages for single projects
articles/index.html        Writing
contact/index.html         Contact
spaces/index.html          Lab directory
spaces/*/index.html        Lab introduction and workspace
labs/*.html                Interactive playgrounds built on the lab kit
assets/                    Styles, scripts, fonts, and pinned dependencies
scripts/                   Content and reproducible page generation
docs/                      Content sources and migration notes
```

Third-party notices and font licenses are included in `assets/vendor/NOTICE.md` and `assets/fonts/`.
