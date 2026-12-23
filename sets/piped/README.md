# Piped

A component set made of vintage Lambeth icing: shell borders, ruffled swags, rope, sugar roses and glossy cherries on smoothed buttercream. Every texture is a Blender render of modelled piping, cut into parts the browser can repeat, stretch and recolour. Text stays real text.

Open `index.html`. Load `cake.css`, then `assets/letters.js` and `cake.js`. There is no build step for the browser.

## Tokens

Set these on `:root`, or put `data-flavour="strawberry | vanilla | butter | pistachio"` on any element.

- `--ck-wall`, `--ck-back`, `--ck-fondant`: icing on a tier, behind the tiers, and under text
- `--ck-ink`, `--ck-ink-soft`, `--ck-cherry`, `--ck-on-cherry`, `--ck-focus`: text and accents
- `--ck-shells`, `--ck-side`, `--ck-kiss`: which piping picture to use
- `--ck-pipe`: scale of all piping (0.72 on phones); `--ck-edge`: width of the piped page edge

## Markup

- Cake that turns: `<ck-turntable class="ck-stage" spin="24" cut="1,2,3,4,5,6,9,12" still="assets/hero.webp"><img ...></ck-turntable>`; inside `.ck-hero`, `[data-turn]` (range) and `[data-cut]` (button) control it
- Lettering: `<h2 class="ck-h2"><ck-lettering>Any words</ck-lettering></h2>`
- Tier: `<section class="ck-tier ck-tier--1" data-flavour="vanilla">` with a strip as its first child
- Border: `<div class="ck-strip ck-strip--shells" aria-hidden="true"></div>`, or `--swag --curtain --rope --drip --cut --board`
- Button: `<button class="ck-btn">`, plus `ck-btn--second`, `ck-btn--small`, `disabled`
- Card: `<article class="ck-card"><img><h3></h3><p></p></article>`; panel: `<div class="ck-panel">`
- Menu: `<nav class="ck-nav">` with `.ck-nav__name`, `button.ck-nav__menu` and a list of `a.ck-chip`
- Filter: `<div class="ck-chips" data-filter="shelf">` with `button.ck-chip[value]`; items carry `data-kind`
- Field: `<div class="ck-field"><label><input>`; wrap a select in `.ck-select`; errors use `aria-invalid` and `.ck-error`
- Choice: `<label class="ck-choice"><input type="checkbox"><i></i>Text</label>`; also `type="radio"`, or add `ck-choice--switch`
- Slider: `<input class="ck-range" type="range" data-output="id">`
- Tabs: standard `role="tablist"`, `tab` and `tabpanel` markup with `.ck-chip`
- Folding panel: `<details class="ck-fold"><summary></summary><div></div></details>`
- Progress: `<div class="ck-progress" role="progressbar" style="--v:.6"><i></i></div>`
- Badge: `<span class="ck-badge">`, plus `--cherry`, `--topped`; quote: `<blockquote class="ck-panel ck-quote">`
- Footer: `<footer class="ck-footer">` with a shell strip first and a board strip last

## Making the pictures again

You need Python with `bpy` 5.3, numpy, scipy and Pillow. `bash run.sh python` makes every render in order and skips finished ones. Set `KITCHEN_OUT` (raw renders), `CK_FONT` (path to Pacifico) and, on a shared machine, `CK_LOCK`.

    cd src
    python parts.py              # borders, frame, controls, letters, flavours; or name the ones you want
    python turntable.py spin     # 24 frames and a full-size still
    python turntable.py cut      # 8 frames of the slice coming out
    python cakes.py heart .8 8   # also gown and garden
    python post.py               # tints, shadows and WebP into assets/
    python build.py              # index.html

`kit.py` holds the icing tips, `pastry.py` the piping patterns and `cakes.py` the four cakes.

The photos in `assets/her/` are Charmaine's own cakes. Everything else is a computer drawing and is labelled that way.
