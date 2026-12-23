# Glaze

The page is one cake. Every surface at rest is bare mousse; whatever is switched on, pressed or filled in gets a coat of mirror glaze. The hero is a dark room with one cake, ray-marched live in WebGL2 where the device can manage it and shown as a baked still where it can't.

## Use it

Load `cake.css` and `cake.js` (plain script, no build step), the Shrikhand and Albert Sans fonts, and wrap the page in `<div class="ck-page">`, which pipes the rope down both sides.

## Tokens (`:root` in cake.css)

- Colours: `--ck-milk`, `--ck-mousse`, `--ck-mousse-deep`, `--ck-cassis`, `--ck-raspberry`, `--ck-passion`, `--ck-pistachio`, `--ck-cocoa`, `--ck-gold`, `--ck-ink`, `--ck-ink-soft`
- Strip colours that must match the drip images: `--ck-glaze-cassis`, `--ck-glaze-milk`, `--ck-glaze-passion`
- Type and space: `--ck-display`, `--ck-body`, `--ck-edge` (rope width), `--ck-gap`, `--ck-drip`, `--ck-slip` (motion)

## Components

| Part | Markup |
|---|---|
| Hero | `<section class="ck-room" data-track><div class="ck-room__pin"><ck-stage><picture>…three stills…</picture></ck-stage>…</div></section>` |
| Button | `<button class="ck-btn">`, plus `ck-btn--milk`, `ck-btn--small`; `disabled` leaves it bare |
| Showpiece card | `<figure class="ck-show ck-show--rasp"><div class="ck-frame"><ck-cake name="point"><img …></ck-cake></div><figcaption>…` (`rasp`, `cassis`, `passion`) |
| Panel or photo card | `<div class="ck-frame">…</div>`; `--rim:url(assets/frame-cassis.webp)` glazes the rim |
| Divider | `<div class="ck-divider ck-divider--drip">` (add `ck-divider--passion`), `--piped`, `--cut`, `--board` |
| Section | `<section class="ck-tier">`, dark: `ck-tier--cassis`; content in `ck-wrap` |
| Heading | `<h2 class="ck-h2"><ck-letters glaze="rasp">Text</ck-letters></h2>`: `cassis`, `rasp`, `passion`, `pist`, `cocoa`, `milk`; `plain` removes the drips |
| Nav | `<header class="ck-nav">` with `ck-nav__name`, `ck-nav__toggle` (`data-menu`), `ck-nav__list`; `aria-current="page"` gets the pearl |
| Field | `<div class="ck-field"><label><span class="ck-frame"><input></span></div>`; `ck-select` on the frame of a select, `ck-field--error` for an error |
| Choice | `<label class="ck-choice"><input type="checkbox">Text</label>`; `radio`, or `role="switch"` for a toggle |
| Slider | `<input class="ck-slider" type="range" data-unit="guests"><output>` |
| Tabs | `<ck-tabs>` around a `role="tablist"` of `ck-pill ck-tab` buttons and `role="tabpanel"` panels |
| Accordion | `<div class="ck-accordion"><details><summary class="ck-pill">…<div class="ck-accordion__in">` |
| Progress | `<div class="ck-progress" role="progressbar" style="--v:.5">` |
| Badge | `<span class="ck-pill ck-badge ck-badge--rasp">`; gold seal: `<span class="ck-seal">` |
| Quote | `<blockquote class="ck-quote"><p>…</p><footer>…` |
| Smear surface | `<ck-smear tabindex="0" role="application" aria-label="…">`; arrow keys move the knife, space pours |

## Rendering

- One WebGL2 context serves the hero, letters, smear and relit cakes. It stops when nothing moves, when offscreen and when the tab is hidden.
- The hero draws about 240,000 pixels a frame on phones and 450,000 on larger screens, then adjusts to the measured frame time. If it's still slow at 70,000 it shows the stills.
- `prefers-reduced-motion`, no WebGL and software WebGL all get the stills. Test flags: `?still`, `?nogl`, `?live`, `?poured`.
- The four showpieces and the hero are computer drawings, so don't present them as cakes Charmaine baked. The pictures in `assets/hers/` are hers.

## Rebuild

- `sh src/build.sh` joins `src/lib.glsl.js` and `src/runtime.js` into `cake.js`.
- `python3 src/page.py` writes `index.html`.
- `sh src/bake-all.sh [names]` redraws the images from `src/scenes.js` and `src/jobs.js` with Playwright and Pillow; `src/mousse.py` draws the page background. `NODE_PATH=$(npm root -g) node src/bake.js --draft hero1` makes a quick proof.
