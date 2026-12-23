# The site

Charmaine's Cakes. There is no build step: serve the repository with any file server and open `site/index.html`.

    python3 -m http.server 8123
    NODE_PATH=$(npm root -g) node site/test/smoke.js

The test runs in parts (`pages`, `phone`, `plain`, `order`, `orderphone`, `motion`). Name one or more to run only those.

## Structure

The page is ordinary HTML, laid out by `css/site.css`. `js/icing.js` reads where everything landed and draws the same page as one cake with WebGL: knifed buttercream, rolled and quilted fondant, sponge, ganache, buttons, plaques, piped borders and all the lettering. One lamp lights the whole sheet, so a letter casts its shadow on the strokes under it. The real text stays in the page, unseen, for screen readers, search and copying.

The cakes she made are pictures rendered with Blender by `kitchen/renders/`. `js/turn.js` plays two runs of them: the front page cake from every side (`assets/turn/`) and the same cake being made (`assets/make/`). `js/cake3d.js` builds the cake on the order form with three.js, which is kept in `vendor/`.

Without WebGL, or with the visitor's own high-contrast colours, the page falls back to flat colours and ordinary letters.

## Files

| Change | File |
|---|---|
| Cakes: name, occasion, shape, details | `js/cakes.js` |
| Flavours, colours, finishes, flowers, care answers | `js/data.js` |
| Pages and their text | `js/pages.js` |
| Order steps, checks and summary | `js/order.js` |
| Buttons, cakes, tags, cards and fields, and the material of each colour | `js/parts.js` |
| Moving between pages, the knife and rolling pin, piping, the cut | `js/app.js` |
| How icing looks | `js/icing.js` |
| 3D cakes, knife and tools | `js/cake3d.js` |
| Letter shapes for piping | `js/glyphs.js`, made by `kitchen/trace.py` |

Pages live after the `#` in the address, such as `#/cakes/gramophone`, so any static host works.

## Marking up a part

- `data-ice="cream"` on a section: what it is covered in (`cream`, `fondant`, `quilt`, `sponge` or `ganache`), with `data-c` for its colours
- `data-cut="scallop"` on a fondant section: its top edge is cut in scallops with eyelets
- `data-trim="pearls:#fff8ea"` on a section: what covers the join above it (`pearls`, `shells`, `rope` or `ruffle`)
- `data-slab="button"`: a raised or pressed shape (`button`, `panel`, `field`, `plaque`, `bar`, `cake`)
- `class="piped"`: lettering piped with a nozzle
- `data-rope="#fff6e2"`: a piped shell border in that colour

After changing the page from a script, call `CC.reice()`.

## A new cake

Model it in `kitchen/renders/` and run `python render.py NNN` (it needs `pip install bpy pillow numpy`), or cut the cake out of a photograph. Save it as `assets/cakes/NNN.webp`, square, at least 800 pixels wide, with a clear background. Add its line to `js/cakes.js`; the gallery, filters, page and order link follow from that line.

## Before it opens for business

- The order and contact forms send nothing.
- There are no prices.
- Flavours, the tier rule and the care answers are samples. Contact details and Charmaine's story are blank.
- The cakes are renderings modelled on 220 pixel photographs. Names are left off, and logos and figures are simplified.
