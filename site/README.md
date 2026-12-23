# The site

Crafty Cakes. There is no build step: serve the repository with any file server and open `site/index.html`.

    python3 -m http.server 8123
    NODE_PATH=$(npm root -g) node site/test/smoke.js

The test runs in parts (`pages`, `phone`, `plain`, `order`, `orderphone`, `motion`). Name one or more to run only those.

## Structure

The page is ordinary HTML, laid out by `css/site.css`. `js/icing.js` reads where everything landed and draws the same page as one sheet of icing with WebGL: knife strokes, fondant, sponge, ganache, buttons, photo borders and all the lettering. One lamp lights the whole sheet, so a letter casts its shadow on the strokes under it. The real text stays in the page, unseen, for screen readers, search and copying.

`js/cake3d.js` builds the 3D cakes with three.js, which is kept in `vendor/`.

Without WebGL, or with the visitor's own high-contrast colours, the page falls back to flat colours and ordinary letters.

## Files

| Change | File |
|---|---|
| Cakes: name, occasion, shape, details | `js/cakes.js` |
| Flavours, colours, finishes, flowers, care answers | `js/data.js` |
| Pages and their text | `js/pages.js` |
| Order steps, checks and summary | `js/order.js` |
| Buttons, photos, cards and fields | `js/parts.js` |
| Moving between pages, piping, the cut | `js/app.js` |
| How icing looks | `js/icing.js` |
| 3D cakes, knife and tools | `js/cake3d.js` |
| Letter shapes for piping | `js/glyphs.js`, made by `kitchen/trace.py` |

Pages live after the `#` in the address, such as `#/cakes/gramophone`, so any static host works.

## Marking up a part

- `data-ice="cream"` on a section: what it is covered in (`cream`, `fondant`, `sponge` or `ganache`), with `data-c` for its colours
- `data-slab="button"`: a raised or pressed shape (`button`, `panel`, `field`, `photo`, `bar`)
- `class="piped"`: lettering piped with a nozzle
- `data-rope="#fff6e2"`: a piped shell border in that colour

After changing the page from a script, call `CC.reice()`.

## A new cake

Save a square photograph as `assets/photos/NNN.jpg`, at least 640 pixels wide, and add its line to `js/cakes.js`. The gallery, filters, page and order link follow from that line.

## Before it opens for business

- The order and contact forms send nothing.
- There are no prices.
- Flavours, the tier rule and the care answers are samples. Contact details and Charmaine's story are blank.
- The photographs were enlarged from 220 pixels. The originals would be much sharper.
