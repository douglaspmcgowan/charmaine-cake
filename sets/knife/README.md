# Palette knife

Every part is one or two passes of buttercream with a palette knife, lit from the upper left. The hero is a relief you can light and add to.

## Files

- `index.html`: the showcase, written by `src/page.py`. Edit the copy there and run `python3 src/page.py`.
- `cake.css`: tokens and components. `cake.js`: the hero, the lettering filters and small behaviours. No dependencies.
- `assets/`: WebP only. `assets/hers/` holds copies of six crops from `media-inbox/crops`.
- `src/`: the generators.

## Tokens (`:root`)

- Colours: `--ck-chalk`, `--ck-cornflower`, `--ck-sky`, `--ck-indigo`, `--ck-persimmon`, `--ck-ember`, `--ck-butter`, `--ck-honey`, `--ck-blush`, `--ck-ink`, `--ck-ink-soft`, `--ck-error`
- Lettering colours with enough contrast: `--ck-bluebell` on chalk, `--ck-cherry` on butter and blush, `--ck-indigo` on sky, `--ck-plum` on persimmon
- Type: `--ck-font-display` (Sansita Swashed), `--ck-font-body` (Hanken Grotesk), `--ck-text`
- Space and light: `--ck-step`, `--ck-edge`, `--ck-shadow`, `--ck-shadow-near`, `--ck-ease`

## How the tinting works

Strokes, dabs, walls and lips are stored as a grey relief. CSS blends it over `--c` with `hard-light`, and masks it to its own outline. Set `--c` (and `--c2`, the streak colour) to recolour a part.

## Markup

- Page sides: `<body class="ck-sides">`
- Hero: `<ck-relief label="..."><picture>...</picture><div class="ck-relief__in">...</div></ck-relief>`; optional `[name=ck-load][data-cream="#light,#streak"]`, `[data-lamp]`, `[data-wipe]`, `[data-help]`
- Button: `<button class="ck-btn ck-stroke ck-tint-persimmon">`; add `ck-btn--small`, `ck-stroke--b`, or another `ck-tint-*`
- Card: `article.ck-card > div.ck-frame.ck-card__pic > div > img`, then `div.ck-card__label.ck-stroke.ck-stroke--b.ck-tint-chalk`
- Section: `<section class="ck-surface ck-surface--butter ck-tier"><div class="ck-in">`
- Section edge: `<div class="ck-lip ck-surface--butter">` after a butter section
- Divider: `<div class="ck-divider ck-divider--petals">`, or `--ridge`, `--torn`, `--cut`, `--drip`
- Heading: `<h2 class="ck-heading ck-heading--l">`, or `--xl`, `--m`
- Nav: `<nav class="ck-nav ck-stroke ck-stroke--long ck-tint-chalk">`
- Field: `<div class="ck-field"><label for><input id></div>`; `aria-invalid="true"` turns the well red, `.ck-error` holds the message
- Choice: `<label class="ck-choice"><input type="checkbox">`; also `radio`, or `role="switch"`
- Slider: `.ck-slider > .ck-slider__track > .ck-stroke + input[type=range]`
- Progress: `.ck-progress[role=progressbar]` with `--v` from 0 to 1
- Tabs: `[role=tablist].ck-tabs > button.ck-btn.ck-tab.ck-stroke[role=tab]`
- Accordion: `.ck-slab.ck-acc > details`; quotation: `figure.ck-quote.ck-slab`; badge: `span.ck-badge.ck-stroke`

## Hero behaviour

The pointer carries the lamp, and a drag spreads buttercream. Arrow keys move the lamp; Space lowers and lifts the knife; Escape lifts it. The relief needs WebGL2 with float render targets. Without it, or when a timing test finds slow software graphics, the page shows `hero.webp` instead. For tests, `window.CK_RELIEF_FORCE = 0.6` before load skips the timing test and sets the resolution.

## Regenerating assets

Needs Python with numpy, scipy, pillow and numba. The hero takes several minutes on two threads.

    python3 src/strips.py                     # every part, or name some: strips.py wall lip
    python3 src/cakes.py bloom assets/cake-bloom.webp   # also swell, moon, drape, sail
    python3 src/cakes.py hero assets/hero.webp          # also hero_tall; writes the four relief maps

Hero renders also write a large `.npz`; delete it. If the printed `range` changes, copy it to `Relief.range` in `cake.js`.
