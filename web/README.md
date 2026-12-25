# Charmaine's Cakes, the site

Plain files, no build step. Serve the repository root (some pictures come from `site/assets`) and open `web/index.html`:

    python3 -m http.server 8124        then http://localhost:8124/web/index.html

`settings.js` holds every choice: which icing, how it is laid, the letters, how a cake is made, how pages change, the speeds. To try them without editing, add to the address: `?made=fondant`, `?letters=loose`, `?load=none` and so on, or `?try` for a small panel.

| Address | Page |
|---|---|
| `#/` | home |
| `#/cakes`, `#/cakes/for/birthday` | all the cakes, or one occasion |
| `#/cakes/crown-on-a-pillow` | one cake |
| `#/order`, `#/order/date` ... | the order, one thing at a time. Nothing is sent: the answers stay in the browser and the summary can be copied |

## How it works

The HTML is real: links, headings, fields. One canvas behind it draws all of it in icing. `layout.js` reads the places of the elements and `stage.js` draws there, only while something moves.

| Element says | Canvas draws |
|---|---|
| `data-words="brown"` or `"cream"` | the text in icing, a capital .78 of the font size high |
| `data-button` | the yellow button, as wide as the element |
| `data-field` | a hollow, and what is typed in it |
| `data-cake="036"` | that cake and its shadow |

| File | What |
|---|---|
| `js/pages.js`, `js/cakes.js`, `js/order.js` | the pages, the 54 cakes, the steps of the order |
| `js/main.js` | addresses, the opening, the finger |
| `js/ground.js`, `js/words.js`, `js/cakeart.js` | baked icing, letters and cakes: each uses what is in `assets/` and has a stand-in for what is not |
| `js/shaders.js`, `js/gl.js` | the drawing itself |

After adding a file to `assets/ground`, `load`, `make` or `words`, run `tools/have.sh`. `tools/cut-cakes.py` cuts the cakes in `assets/cakes` from the renderings, without their painted shadows.

## Checks

    node web/test/site.mjs             every page at three sizes, back button, order by keyboard, rubbing, opening, reduced motion, plain page
    node web/test/look.mjs OUT.png '#/cakes' 390x844 'made=frosting'

Without WebGL2 the same pages show as plain text on pink (`?plain` shows it). With reduced motion everything is there at once.

## Next

Run everything from the repository root, with the server above running. Heavy commands go through `experiments/slot`; `PLACE=site` is the core kept for the site.

**Done.** All pages in both versions, the opening, the page changes, rubbing, the order and its summary, the `?try` panel, reduced motion and the plain page. The menu always fits one line (it measures the real words). Baked and in use: all four grounds, the big name in all four letter styles, the chunky alphabet in brown and cream, and the films listed under `make` in `js/have.js`. A cake without a film slides in and is set down.

**Left, in this order.**

1. *Cutouts alphabet, for fondant.* It is ready when `assets/words/alphabet.json` has `brown` and `cream` under `cutouts` (now only `chunky` is there). Until then the small words and most inner headings on fondant are drawn from the Playpen font and look puffy. No code should need changing; `load()` in `js/words.js` reads it.

       bash web/tools/have.sh
       PLACE=site experiments/slot node web/test/look.mjs OUT.png '#/order' 320x568 'made=fondant&load=none'
       PLACE=site experiments/slot node web/test/look.mjs OUT.png '#/cakes' 390x844 'made=fondant&load=none'

   Look that the menu fits at 320, 360 and 390, and that the choices on Cakes take two rows at 390 (three now). `letters=ropes` borrows the same alphabet for its small words. If the menu is too small, change `.top .quiet` in `style.css`; the fitting is the `bar` line in `js/layout.js`.
2. *Loading films.* Put `dollop.mp4`, `strokes.mp4`, `ball.mp4` and `drape.mp4` (468x1012, one phone screen of the home ground) in `assets/load`. Until then a drawn knife or ball stands in. The names must match `load` in `settings.js`: frosting starts with `dollop`, fondant with `ball`. Speed is `SPEED.load`; the film is fitted to about 2.9 s in `opening()` in `js/main.js`, then blends into the live ground over .22 s. This path has never run with a real film: look for a jump in colour or place at the handover, and that the whole opening stays under about 6 s. Wide screens and inner pages keep the drawn one.

       bash web/tools/have.sh
       LIVE=1 PLACE=site experiments/slot node web/test/look.mjs OUT.png '#/' 390x844 'made=fondant&load=ball' 0 'new Promise(r => setTimeout(r, 2800))||shot a||new Promise(r => setTimeout(r, 300))||shot b'

3. *Cake films.* `make/index.json` and `have.sh` pick them up. A way that is not baked falls back to that cake's timelapse, then to being set down.
4. *Frosting page ground.* `ground/frosting-page.json` has small red specks; a redraw under the same name was queued.
5. `ground/KIND-button.json`, if it is ever made, needs `shape()` in `js/ground.js` adjusted. Buttons are now cut from the home grounds.

Then run the checks: `PLACE=site experiments/slot node web/test/site.mjs` (150 of 150 at the last run).
