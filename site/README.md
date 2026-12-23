# The site

Crafty Cakes, built from the Palette knife set. No build step and no dependencies: serve the repository with any file server and open `site/index.html`.

    python3 -m http.server 8123
    NODE_PATH=$(npm root -g) node site/test/smoke.js

## Files

| Change | File |
|---|---|
| Cakes: name, occasion, shape, details | `js/cakes.js` |
| Flavours, colours, finishes, flowers, care answers | `js/data.js` |
| Pages and their text | `js/pages.js` |
| Order steps, checks and summary | `js/order.js` |
| Buttons, cards, fields, the drawn cake and slice | `js/parts.js` |
| Icing letters | `js/type.js`, `css/type.css` |
| Knife, cut and piping animations | `js/spread.js`, `js/app.js`, `css/loaders.css` |
| Layout | `css/site.css` |
| The component set | `kit/`, a copy of `sets/knife/` |

Pages live after the `#` in the address, such as `#/cakes/gramophone`, so any static host works.

## A new cake

1. Save the photograph as `media-inbox/NNN.jpg`.
2. Run `kitchen/portraits.py` to paint it. It writes `assets/cakes/NNN.webp` and `assets/photos/NNN.jpg`.
3. Add its line to `js/cakes.js`. The gallery, filters, page and order link follow from that line.

## Art

`kitchen/builder.py` makes the tiers, stand, flowers and slice in grey. The browser colours them, so a new icing colour is one line in `js/data.js`. `kitchen/masks.py` makes the spreading masks. `assets/loaders/README.md` covers the knife, cut and piping frames.

## Animations

- Opening the site: a wall of icing with the name spread on it, scraped away by the knife.
- Changing page: the knife spreads cream across, then scrapes it off.
- Pictures and headings: spread on as they come into view.
- Ordering: piped shells mark the steps, and the last button cuts the cake.

The cream is drawn live with WebGL. A slow graphics card gets a lighter CSS version, and "reduce motion" turns movement off.

## Before it opens for business

The order and contact forms send nothing. There are no prices yet. Flavours, the tier rule, contact details and Charmaine's story are samples or blanks for the family to fill in.
