# Charmaine's Cakes, the site

    npm install              once, for the checks
    npm start                the site while working on it: http://localhost:8124/web/index.html
    npm run live             the built site, the way the host serves it: http://localhost:8125
    npm test                 every check

It needs Node 20 or later and nothing else. There are no secrets and no environment variables to set.

What it is for: [PRODUCT](../docs/PRODUCT.md). What it must do: [SPEC](../docs/SPEC.md). How it should look: [INTENT](../docs/INTENT.md) and [DESIGN](../docs/DESIGN.md). Pages and parts: [MAP](../docs/MAP.md). How it meets the app standard: [STANDARD](../docs/STANDARD.md).

## Changing things

`settings.js` holds every choice: which look opens, how each look opens, its letters, how a cake is made, how pages change, the speeds, and where orders go. To try them without editing, add to the address: `?made=frosting`, `?letters=cutouts`, `?load=none`, or `?try` for a small panel. `?plain` shows the page without icing.

| To change | Go to |
|---|---|
| where orders are sent | `ORDER` in `settings.js` |
| the cakes, their names and details | `js/cakes.js` |
| the questions of the order | `js/order.js` and `ASK` in `js/pages.js` |
| a button, link or field | `js/parts.js`; `#/parts` shows them all |
| a clean edge on the cake shown on the front page | `python3 web/tools/edge.py 025`, once for a newly picked cake |
| a ledge for another cake on the front page | `s.cake`, `s.ledge` in `kitchen/ground/knife.py`, the sizes in `kitchen/ground/ledge.py`, then the opening films ([how](assets/ground/README.md)) and `.front` in `style.css` |
| sizes and spaces | the lists at the top of `style.css`, and `docs/DESIGN.md` |
| how long each movement takes | `js/pace.js`, and `docs/DESIGN.md` |
| the words on a page | `js/pages.js` |
| where things stand | `style.css` |

## How it works

The HTML is real: links, headings, fields. One canvas behind it draws all of it in icing. `layout.js` reads the places of the elements and `stage.js` draws there, only while something moves. Icing, letters and cakes were made ahead in 3D (`../kitchen`, `bake/`); how they are laid, lit and touched is worked out live.

| Element says | Canvas draws |
|---|---|
| `data-words="brown"` or `"cream"` | the text in icing, a capital .78 of the font size high |
| `data-button` | the yellow button, as wide as the element |
| `data-hollow`, `data-field` | a hollow, and what is typed in it |
| `data-cake="036"` | that cake and its shadow |

| File | What |
|---|---|
| `js/main.js`, `js/address.js` | the opening, page changes, the finger, faults; addresses and going back |
| `js/get.js` | fetching a file, asked for again when a connection drops |
| `js/ground.js`, `js/words.js`, `js/cakeart.js` | the baked icing, letters and cakes |
| `js/shaders.js`, `js/gl.js`, `js/turns/` | the drawing itself, and how one page becomes the next |

After adding a file to `assets/ground`, `load`, `make` or `words`, run `tools/have.sh`. `tools/first.py NAME` adds the board around the first picture of a new opening. `tools/turns.py DIR` packs the pictures of a cake seen from all round.

## Going live

The live site is https://charmaines-cakes.vercel.app (fondant; `?made=frosting` shows the other look).

    npm run release

It builds every page as its own file, sends them to Vercel, waits until they are live and checks them. It needs everything in `web/` committed, and `VERCEL_TOKEN` and `VERCEL_TEAM` set (see `web/tools/deploy.mjs`). For another address: `bash web/tools/release.sh https://ADDRESS`. The Vercel project is not joined to this repository, so a push changes nothing that visitors see. To go back, promote the earlier deployment in Vercel. Faults on the live site are lines with `page-problem` in its log.

### Orders

Orders are kept in a private Vercel Blob store and read at `/orders` with a key. The settings are in the Vercel project, under Settings, Environment Variables; a change counts from the next deployment.

| Setting | What it is |
|---|---|
| `ORDERS_KEY` | the key to `/orders`, 12 characters or more. Changing it signs everyone out |
| `BLOB_READ_WRITE_TOKEN` | set by Vercel when the store is connected |
| `RESEND_API_KEY` | sends the copies by email. Without it orders are kept and nothing is sent |
| `ORDER_TO` | the address the copies go to |
| `ORDER_FROM` | optional, the address they come from |

`ORDERS_KEY=… node web/test/walk.mjs` places a sample order on the live site as a visitor would, reads it with the key and deletes it.

A copy of every order, with its pictures, and the way back (orders already on the site are left alone):

```
ORDERS_KEY=… node web/tools/orders.mjs save FOLDER
ORDERS_KEY=… node web/tools/orders.mjs restore FOLDER
```

The folder holds names, phone numbers and emails, so it has to be outside this repository.
