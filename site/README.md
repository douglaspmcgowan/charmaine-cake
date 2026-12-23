# The site

Charmaine's Cakes. There is no build step: serve the repository with any file server and open `site/index.html`.

    python3 -m http.server 8123
    NODE_PATH=$(npm root -g) node site/test/smoke.js

The test runs in parts (`pages`, `phone`, `plain`, `order`, `orderphone`, `motion`). Name one or more to run only those.

## Structure

The page is ordinary HTML, laid out by `css/site.css`. `js/icing.js` reads where everything landed and draws the same page as one tiered buttercream cake with WebGL. Every section is a tier, and so is every row of cakes. The tiers get wider on the way down, the cakes stand on the ledges between them, and the footer is the cake board. The tiers follow the content, so a longer page or a narrower screen gives a taller cake. Buttons are swipes of a palette knife, fields are pressed in, and the lettering is piped on. One lamp lights the whole cake. The real text stays in the page, unseen, for screen readers, search and copying.

The cakes she made are pictures rendered with Blender by `kitchen/renders/`. `js/turn.js` plays two runs of them: the front page cake from every side (`assets/turn/`) and the same cake being made (`assets/make/`). `js/cake3d.js` builds the cake on the order form with three.js, which is kept in `vendor/`.

Without WebGL, or with the visitor's own high-contrast colours, the page falls back to flat colours and ordinary letters.

## Files

| Change | File |
|---|---|
| Cakes: name, occasion, shape, details | `js/cakes.js` |
| Flavours, colours, finishes, flowers, care answers | `js/data.js` |
| Pages and their text | `js/pages.js` |
| Order steps, checks and summary | `js/order.js` |
| Buttons, cakes, tags, cards and fields, and the colours | `js/parts.js` |
| Moving between pages, the knife, piping, the cut, the floating menu button | `js/app.js` |
| How the icing looks, and the shape of the tiers | `js/icing.js` |
| 3D cakes, knife and tools | `js/cake3d.js` |
| Letter shapes for piping | `js/glyphs.js`, made by `kitchen/trace.py` |

Pages live after the `#` in the address, such as `#/cakes/gramophone`, so any static host works.

## Marking up a part

- `data-ice` on a section, with `data-c="#light,#deep"`: a tier and its colours. `data-ombre="#a,#b"` shades the rows inside it, and `data-back="#colour"` sets the colour behind the cake
- `data-row="feet"` on an item with a cake picture: a new tier starts under the picture, so the cake stands on the ledge. Any other value starts the tier at the top of the item
- `data-slab="button"`: a swipe of icing (`button`), a pressed hollow (`field`), a cut face (`sponge`) or a picture of a cake (`cake`)
- `class="piped"`: lettering piped with a nozzle, with `data-c` for its colour

After changing the page from a script, call `CC.reice()`.

## A new cake

Model it in `kitchen/renders/` and run `python render.py NNN` (it needs `pip install bpy pillow numpy`), or cut the cake out of a photograph. Run `python stand.py OUT IN` on the result, which trims it so the cake stands on the bottom edge, and save it as `assets/cakes/NNN.webp`. Add its line to `js/cakes.js`; the gallery, filters, page and order link follow from that line.

## Before it opens for business

- The order and contact forms send nothing.
- There are no prices.
- Flavours, the tier rule and the care answers are samples. Contact details and Charmaine's story are blank.
- The cakes are renderings modelled on 220 pixel photographs. Names are left off, and logos and figures are simplified.
