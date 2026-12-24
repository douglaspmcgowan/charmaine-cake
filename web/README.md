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
