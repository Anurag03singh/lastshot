# Lastshot README visuals

The [repository README](../../README.md) uses the `lastshot-lockup.png` masthead, the animated
example graph (with reduced-motion stills), the Boreal before-and-after comparison
(`../assets/boreal-before-after.webp`), and the graph mechanisms strip
(`../assets/graph-mechanisms.png`). All use the light palette on GitHub. The
[docs home](../index.md) embeds the graph as animated SVGs. See the [design guide](../../ui/DESIGN.md)
for typography and colors.

## Example graph

The [landing page](https://lastshot.sh/#one-graph) owns the issue-to-merge drawing. The current
freeze comes from `lastshot-landing-page` commit `10cffbe` (November 10, 2026). To refresh it,
check out the deployed revision of the [landing page repository](https://github.com/the-open-engine/lastshot-landing-page)
and run these commands from the Lastshot repository root. The GIF renderer requires FFmpeg on `PATH`.

```sh
npm install --prefix /tmp/open-engine-banner-tools playwright@1.61.0
/tmp/open-engine-banner-tools/node_modules/.bin/playwright install chromium
export NODE_PATH=/tmp/open-engine-banner-tools/node_modules
python3 docs/brand/freeze-example-graph.py ../lastshot-landing-page .
node docs/brand/render-example-graph.cjs
```

The freeze writes wide and tall SVGs to `diagram-sources/` and `../overrides/partials/`. The
renderer writes GIFs and reduced-motion PNGs for both layouts and themes to `../assets/`. Record
the new source revision here when refreshing the drawing.

## Workflow diagrams

The [first-run guide](../getting-started/first-run.md) uses `lastshot-workflow.svg` and
`lastshot-workflow-mobile.svg`. The advanced API example in the README uses
`lastshot-workflow-api.svg` and `lastshot-workflow-api-mobile.svg`. Keep its routes in sync with
[the example for agents](../llms.txt). Edit the labeled SVGs in `diagram-sources/`, then regenerate
the outlined copies in `../assets/`. The exporter preserves accessible labels.

```sh
python3 -m venv /tmp/open-engine-diagram-tools
/tmp/open-engine-diagram-tools/bin/pip install fonttools==4.63.0
/tmp/open-engine-diagram-tools/bin/python docs/brand/outline-diagrams.py
```

The `lastshot-demo` GIFs come from the [shared animation source](https://github.com/the-open-engine/assets/tree/main/compositions/lastshot-readme).
The older `product-graph-*` exports come from the [product page](https://lastshot.sh/#topology).
With `NODE_PATH` and FFmpeg set up as above, `node docs/brand/render-product-graphs.cjs` renders
both feature GIFs from their frozen SVGs.

## Re-render a masthead, banner or social image

The HTML sources use local fonts and images, except Spline Sans in `lastshot-og.html`, which loads
from Google Fonts. With the Playwright installation above, run the following from the repository
root. Substitute the source, selector, output and viewport for the asset you need. Append `light` or
`dark` for a social image.

```sh
node - docs/brand/lastshot-lockup.html '#lockup' docs/brand/lastshot-lockup.png 840 104 <<'JS'
const { chromium } = require('playwright');
const { pathToFileURL } = require('node:url');
const { resolve } = require('node:path');
const [source, selector, output, width, height, theme] = process.argv.slice(2);
(async () => {
  const browser = await chromium.launch();
  try {
    const viewport = { width: Number(width), height: Number(height) };
    const page = await browser.newPage({ viewport, deviceScaleFactor: 2 });
    await page.goto(pathToFileURL(resolve(source)).href);
    if (theme) await page.evaluate(t => { document.documentElement.dataset.theme = t; }, theme);
    await page.evaluate(async () => {
      await document.fonts.ready;
      if ([...document.fonts].some(font => font.status === 'error') ||
          [...document.images].some(image => !image.naturalWidth)) throw new Error('Asset failed to load');
    });
    await page.locator(selector).screenshot({ path: output, omitBackground: true });
  } finally {
    await browser.close();
  }
})().catch(error => { console.error(error); process.exitCode = 1; });
JS
```

| Source under `docs/brand/`        | Element                                | Output                                                         | Viewport   |
| --------------------------------- | -------------------------------------- | -------------------------------------------------------------- | ---------- |
| `lastshot-lockup.html`            | `#lockup`                              | `lastshot-lockup.png`                                          | 840 × 104  |
| `boreal-before-after.html`        | `#boreal`                              | `../assets/boreal-before-after.webp` (via PNG + `cwebp -q 90`) | 840 × 500  |
| `graph-mechanisms.html`           | `#mechanisms`                          | `../assets/graph-mechanisms.png`                               | 840 × 600  |
| `lastshot-hero-{light,dark}.html` | `.hero`                                | Matching `lastshot-hero-*.png`                                 | 1280 × 400 |
| `lastshot-hero-mobile.html`       | `.hero`                                | `lastshot-hero-mobile.png`                                     | 561 × 701  |
| `social/buttons.html`             | `#discord-cta`, `#lastshot-site`, `#x` | `social/<id>-<theme>.png`                                      | 480 × 160  |
| `social/starred-by.html`          | `.strip`                               | `social/starred-by-<theme>.png`                                | 1100 × 300 |
| `lastshot-og.html`                | `.og`                                  | `lastshot-og.png`                                              | 1200 × 630 |

## Asset provenance

- The mascot in `assets/oec-mascot.png` comes from [The Open Engine](https://theopenengine.com/landing/oec-mascot.png).
- `assets/` contains [Fraunces](https://github.com/google/fonts/tree/main/ofl/fraunces),
  [Reenie Beanie](https://github.com/google/fonts/tree/main/ofl/reeniebeanie),
  [Spline Sans](https://github.com/google/fonts/tree/main/ofl/splinesans) and
  [Caveat](https://github.com/google/fonts/tree/main/ofl/caveat), with their SIL Open Font Licenses.
- `assets/fraunces.ttf` is a modified Fraunces SemiBold, and `assets/fraunces-latin.woff2` and
  `assets/fraunces-italic-latin.woff2` are the same change to the variable roman and italic Latin
  subsets: f, j and their ligatures have a plain stem and hook instead of ball terminals. Keep that
  change when updating the font from upstream.
- The Boreal flight-game stills (`assets/boreal-original.jpg`, `assets/boreal-reviewed.jpg`) and
  the six mechanism SVGs in `graph-mechanisms.html` come from `lastshot-landing-page` commit
  `ead599b` (December 14, 2026): `public/boreal/{original,reviewed}.jpg`,
  `partials/graph-{map,nested,ask}.html`, and `partials/example-graphs.html`
  (`votes`, `peers`, `wait`).
- The [starred-by strip](social/starred-by.html) names companies that individual stargazers listed
  on their GitHub profiles. Its marks come from Simple Icons (CC0), including the v11 Amazon and
  Microsoft marks.
