# How the site fits together

Read `docs/INTENT.md` first. Two complete versions, painted frosting and fully fondant, share one set of code. `settings.js` picks between them and between every option inside them.

## Douglas's picks (24 December)

| Part | Frosting | Fondant | Kept as options |
|---|---|---|---|
| Loading | one dollop | pressed ball | stroke by stroke; draped sheet |
| Letters | chunky piping | knife-cut capitals | loose piping; rolled ropes |
| Changing page | scrape and repaint | smooth and press | |
| Cake being made | moulded and dressed | the same | more ways wanted, more handmade; then every other cake |
| Touch | as it is | as it is | |

His words: "I want to see the loading of each of these letters." "Right now it's like a 3D assembly, but like a more handmade looking assembly." "The smears at the corner of the fondant site look kind of weird and unrealistic." "Just make it look like what actual fondant texture is."

The fondant surface in `kitchen/scene/scene.py` is already corrected (no corner folds; smoother marks, pinholes, grain). Leave it alone. Pictures and `bare-*.npz` files made before that are out of date.

## Layers, back to front

One unit is 100 css pixels, y down the page in the browser, up in Blender. Everything is drawn in one WebGL canvas so it shares one light.

1. **Ground**, `assets/ground/KIND-PLACE.bin`: the icing with nothing on it, taken apart the way `experiments/e/layers.py` does (low, detail, slope, field, shadow). PLACE is `home` (3.9 x 8.44, the hill for the cake, with the button's yellow as its own layer) or `page` (7.8 x 16.88, no hill, no yellow, **repeats seamlessly both ways**, used for every scrolling page and for wide screens).
2. **Words**, `assets/words/STYLE/SLUG.webp` with `index.json`: each line of text baked by Blender on flat icing, as colour + cover + the shade it casts, plus a map of when each spot is laid (0 to 1) so the browser can pipe it on or set it down.
3. **Cakes**: `site/assets/cakes/NNN.webp` standing still; `assets/make/NNN-WAY.mp4` being made, on nothing (left half colour, right half cover, with its shadow as a separate strip or film).
4. **Loading**, `assets/load/NAME.mp4`: the whole home screen, bare board to finished bare ground with its yellow button and no words. Its last frame has to match the `home` ground exactly.

## Working together on one machine

- There are four cores. Every heavy command goes through `experiments/slot` (three places, one core each, two minutes at most). Don't start work outside it.
- Never list full process command lines (`ps aux`, `ps -ef`, `pgrep -a`, `/proc/*/cmdline`): they hold keys. Keep the id of what you start. Never print environment variables.
- Don't use Douglas's computer or `experiments/far`.
- Don't commit; the site's builder does. Stay in your own files, and say in your report what else needs changing.
- Judge every result cold, at full size, against `docs/INTENT.md`. Say what still looks fake.
- No borders, trims, outlines, patterns, sponge, hands or invented facts. Text that people read: headings are topic nouns, buttons are verbs, no dashes, no selling.
