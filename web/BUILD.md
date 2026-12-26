# How the site fits together

Read `docs/INTENT.md` first. Two complete versions, painted frosting and fully fondant, share one set of code. `settings.js` picks between them and between every option inside them.

## Douglas's picks (24 December)

| Part | Frosting | Fondant | Kept as options |
|---|---|---|---|
| Loading | one dollop | pressed ball | stroke by stroke; draped sheet |
| Letters | loose piping, cursive | rolled ropes, cursive | chunky piping; knife-cut capitals |
| Changing page | scrape and repaint | smooth and press | |
| Cake being made | moulded and dressed | the same | more ways wanted, more handmade; then every other cake |
| Touch | as it is | as it is | |

His words: "I want to see the loading of each of these letters." "Right now it's like a 3D assembly, but like a more handmade looking assembly." "The smears at the corner of the fondant site look kind of weird and unrealistic." "Just make it look like what actual fondant texture is."

The fondant surface in `kitchen/scene/scene.py` is already corrected (no corner folds; smoother marks, pinholes, grain). Leave it alone. Pictures and `bare-*.npz` files made before that are out of date.

## Layers, back to front

One unit is 100 css pixels, y down the page in the browser, up in Blender. Everything is drawn in one WebGL canvas so it shares one light.

1. **Ground**, `assets/ground/KIND-PLACE.json`: the icing with nothing on it, taken apart the way `experiments/e/layers.py` does (low, detail, slope, field, shadow). PLACE is `home` (3.9 x 8.44, the hill for the cake, with the button's yellow as its own layer) or `page` (7.8 x 16.88, no hill, no yellow, **repeats seamlessly both ways**, used for every scrolling page and for wide screens).
2. **Words**, `assets/words/STYLE/SLUG.webp` with `index.json`: each line of text baked by Blender on flat icing, as colour + cover + the shade it casts, plus a map of when each spot is laid (0 to 1) so the browser can pipe it on or set it down.
3. **Cakes**: `site/assets/cakes/NNN.webp` standing still; `assets/make/NNN-WAY.mp4` being made, on nothing (left half colour, right half cover, with its shadow as a separate strip or film).
4. **Loading**, `assets/load/NAME.mp4`: the whole home screen, bare board to finished bare ground with its ledge, no button and no words. Its last frame has to match the bare picture `ledge.py pack` writes (`ledge-NAME-KIND-ground.png`).

## Working together on one machine

- There are four cores. Every heavy command goes through `experiments/slot` (three places, one core each, two minutes at most). Don't start work outside it.
- Never list full process command lines (`ps aux`, `ps -ef`, `pgrep -a`, `/proc/*/cmdline`): they hold keys. Keep the id of what you start. Never print environment variables.
- Don't use Douglas's computer or `experiments/far`.
- Don't commit; the site's builder does. Stay in your own files, and say in your report what else needs changing.
- Judge every result cold, at full size, against `docs/INTENT.md`. Say what still looks fake.
- No borders, trims, outlines, patterns, sponge, hands or invented facts. Text that people read: headings are topic nouns, buttons are verbs, no dashes, no selling.

## The kit: parts that drop in

Every part below has a name, a frosting form and a fondant form, and the same small set of calls: **still** (how it rests), **arrive** (how it comes), **leave** (how it goes) and **press** (how it gives). `settings.js` says which form each look uses; `web/makes.js` says which way of making each cake uses. A new part is one file and one line.

| Part | Where | Frosting | Fondant | Add one |
|---|---|---|---|---|
| Ground | `assets/ground/KIND-PLACE.json` | frosting-home, frosting-page | fondant-home, fondant-page | put the file there (`tools/have.sh` lists what is present) |
| Opening | `assets/load/NAME.mp4` + `.webp` | dollop, strokes | ball, drape | put both files there, name it in `OPTIONS.load`. A wide window uses `NAME-wide`. Where no film fits, or none plays, the page starts with the icing already there |
| Letters | `assets/words/STYLE/` | loose, chunky | ropes, cutouts | bake into a new folder, name it in `OPTIONS.letters` |
| Buttons and fields | `js/shaders.js` (`BUTF`) | piped yellow | pressed yellow | a new form is one shader branch chosen by `made` |
| Page changes | `js/turns/NAME.js` | scrape | smooth | add the file, add one line to `js/turns/index.js`, name it in `OPTIONS.turn` |
| How a hand lifts a cake away and sets one down | `js/turns/hands.js` | | | shared by both page changes |
| Ways of making | `assets/make/NNN-WAY.mp4` | | | job C, listed by `makes.js` |

**How letters arrive** (`hands()` in `web/js/words.js`, `WORDV`/`WORDF` in `web/js/shaders.js`): knife-cut letters are brought from in front one at a time, small ones in threes, at uneven gaps. Each one's shadow draws in as it comes down, one edge touches first, it is laid flat, and a fingertip presses it twice. Piped lines follow the nozzle's real path (`path` in `index.json`), so the end of the rope is round while it is being piped. The curves are simplified from `assets/words/arrivals.json`.

### Page changes

A page change module exports `{ name, way, dur, dir(origin, w), hit(ctx, x, y), carry(ctx, item, k), arrive(e, o) }`.

- `dir` picks the side the tool starts from, from where the finger pressed.
- `hit` says when the tool reaches a point of the page (0 to 1 of `dur`). The old words and pictures are taken at that moment, and the new ones are laid after it.
- `carry` says where an old cake is while the tool pushes or lifts it. `arrive` says how a new cake is set down.
- `way` is the shader branch that draws the tool (0 knife, 1 palms). `dur` is under .7 s.
- `ctx` is `{ w, h, ox, oy, dir, t0, dur, top }`, the page size, the place pressed, the direction, the start time, the length, and the height of the menu.

What does not change between two pages (the menu, a heading that is the same) is kept in place and never baked into the old picture. A cake opened from the list is the same cake: it is picked up, carried over and set down in its new place, never swapped for another picture. Previous and next carry the cake off to one side while the next is set down from the other. Pressing again during a change goes straight on. With reduced motion everything is simply there.

### Wide screens

`html.wide` is on when the window is wider than tall. The hill melts into the repeating page ground; no picture is ever mirrored (the checks look for it in the shaders). Pictures that are too narrow are cropped to fill. The layout scales with `--z` in `style.css` (1.2 from 1100 px, 1.45 from 1500, 1.8 from 2000), the cakes go five across and then six, a pointer lifts a cake slightly, and keyboard focus shows as a pressed dent.

### Preview

`web/tools/preview.sh DIR` gathers a self-contained copy (about 11 MB). Serve it with `cd DIR && python3 -m http.server 8000` and open `http://localhost:8000/`. The options bar at the top switches looks. It does not need the rest of the repository.

### Speed and failure

The icing files start downloading from the page itself (`window.PRELOAD` in `index.html`) before the code is read. Films stop when the page is hidden. If a film will not play, or there is no WebGL2, or the file is missing, the page still arrives, with the icing already there and a short placing.
