# Charmaine's Cakes

A gallery and order page in which everything is made of icing. Live at https://charmaines-cakes.vercel.app (fondant), and with `?made=frosting` the other look.

Start with [docs/INTENT.md](docs/INTENT.md) for how it should look, [docs/SPEC.md](docs/SPEC.md) for what must hold, and [web/README.md](web/README.md) to run, change and release it.

| Folder | What |
|---|---|
| `web/` | the site, its checks (`web/test`) and its tools (`web/tools`) |
| `kitchen/` | the Blender scenes that make the icing, the ledge, the openings and the cakes. `kitchen/stills`: the 54 cakes as they were drawn |
| `web/bake/` | the letters, and the films of the cakes being made |
| `experiments/` | the trials the openings grew from. `slot`, `common.py` and `a/` are still used by `kitchen` |
| `media-inbox/` | her photos, and what is known of each cake |
| `docs/` | intent, spec, design system, page map, app standard. `docs/round-2` is history |

## What is a system, and what is made by hand

| | A system: change one place | Partly | By hand each time |
|---|---|---|---|
| Look | the two looks and every choice in them (`web/settings.js`); sizes, spaces, colours, paces; buttons, links and fields (`web/js/parts.js`, shown at `#/parts`) | colours of the icing itself are baked: another colour means drawing the surfaces again | |
| Words | any text is laid in icing from the alphabet; the letters bend, land and are lit by the same code | a line can have its own baked picture | |
| Pages and orders | pages, addresses, titles and the sitemap come from `web/js/cakes.js` and `web/js/pages.js`; saving, reading and restoring orders | emailing orders waits for a key | her phone, area, notice and prices |
| Cakes | once drawn, one command each for the film, the turning and the clean edge | the way of making is chosen per cake (`web/makes.js`) | the 3D cake itself, from a photo: a new cake is a new scene in `kitchen/renders` |
| Openings | the page plays any film at any window size | | the films: each is its own simulation, and another front cake needs a new ledge and eight films |
| Quality | `npm test`, faults planted on purpose, and the iPhone simulator on every push | release is one build and one deploy command, run by hand | whether it looks right: a person has to look |
