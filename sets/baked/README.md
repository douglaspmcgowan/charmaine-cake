# Baked

The page is a cut cake. The margins are the cut side (sponge, jam, buttercream), sections are frosting, dough and custard, dividers are whole layers seen from the side, and controls are sugar biscuits with browned rims and flooded icing. The hero cake is cut by dragging the knife.

Open `index.html` directly or from any static server. Add `cake.css` and `cake.js` to another page to use the set; both look for `assets/` beside them.

## Tokens (`:root` in cake.css)

- Colour: `--ck-rasp`, `--ck-rasp-deep`, `--ck-choc`, `--ck-choc-soft`, `--ck-yolk`, `--ck-milk`, `--ck-jam`, `--ck-room`
- Type: `--ck-display` (Chango), `--ck-body` (Figtree)
- Space and depth: `--ck-edge`, `--ck-gap`, `--ck-pad`, `--ck-shadow`, `--ck-press`

`.ck-skin` is the shared nine-slice biscuit. Set `--ck-img`, `--ck-slice` and `--ck-bw` to give it another skin.

## Markup

| Part | Markup |
|---|---|
| Hero cut | `<ck-cutter src="assets/cut" frames="0 1 2 ...">` holding `.ck-stage` with a `<canvas>`, a range input and a button |
| Button | `.ck-btn`, plus `--second`, `--yolk`, `--small`; `disabled` turns it to dough |
| Card | `<ck-slice><article class="ck-skin ck-card">`, plus `--rasp`, `--choc`; the range input sets how far the slice starts out; `--ck-cake` is a six-frame sheet |
| Photo card | `<li class="ck-skin ck-photo">` |
| Divider | `<ck-divider kind="cut \| cutchoc \| drip \| drip-rasp \| piped">` |
| Heading | `.ck-heading`, plus `--xl`, `--sm`, `--milk`, `--choc`; live text, biscuit drawn by an SVG filter from cake.js |
| Surface | `.ck-frost--rasp \| milk \| yolk \| choc \| dough` |
| Navigation | `.ck-nav > .ck-nav__bar` with `.ck-nav__name`, `.ck-menu`, `.ck-nav__links` |
| Field | `.ck-field` > label, `.ck-skin.ck-field__box` > control, `.ck-field__note`; `.is-wrong` for errors, `data-wrong` for the message |
| Choice | `label.ck-choice` > input, `<b>`, span; plus `--radio`, `--toggle` |
| Slider | `.ck-slider` > `__track`, `__jam`, range input |
| Tabs | `.ck-tabs[role=tablist] > .ck-tab`, `.ck-skin.ck-tabpanel` |
| Accordion | `.ck-acc > .ck-acc__item > h3 > .ck-acc__head`, `.ck-acc__panel` |
| Progress | `.ck-progress` with `--ck-v` from 0 to 1 |
| Badge, quote | `.ck-skin.ck-badge`, `.ck-skin.ck-quote`; plus `--rasp`, `--choc` on badges |
| Footer | `.ck-footer > .ck-footer__grid` |

## Regenerating the assets

Python needs `bpy`, `numpy`, `scipy` and `pillow`. Run from `src/`. `KITCHEN_OUT` is the output folder; `RENDER_LOCK` is an optional shared lock file.

```
KITCHEN_OUT=/tmp/b/hero  python hero.py 760 760 14 $(seq -s, 0 35)
KITCHEN_OUT=/tmp/b/ct    python catalog.py ruby 480 14 0,1,2,3,4,5 .003   # also silk, quilt, petal
KITCHEN_OUT=/tmp/b/parts python parts.py        # tiles, biscuits, dividers, sprites
python post.py /tmp/b ../../../media-inbox/crops ../assets
python page.py                                  # writes ../index.html
```

`cake.py` holds the sponge, fruit and cut faces, `designs.py` the cake designs, `food.py` the crumb, and `shade.py` the fast lighting for flat parts.

The rendered cakes are samples and have to be labelled that way. The photos in `assets/hers/` are Charmaine's own cakes; they are 220 px originals, so show them small.
