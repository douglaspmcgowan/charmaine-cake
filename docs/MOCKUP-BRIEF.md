# Brief: one experience mockup

Read the top half of `docs/SITE-PLAN.md`. Charmaine makes couture custom cakes so perfect they
look fake. The client rejected every reference site as "just good ways to arrange pictures and
text". They want a custom experience built from the ground up that is immersive AND a real gallery,
with memorable motion, animation and transitions. It launches as a gallery and later becomes an
ordering business. Six concepts are being mocked up so the client can choose. You build one.

## Read this first: the latest word from the client

"I care less about it being immersive and more about it looking like the entire website is like
something cake like." So the top test is: **does the website itself look made of cake?** Page
grounds, edges, navigation, buttons, frames, labels, filters, lists, scrollbars, loading and the plain
list are all frosting, sponge, fondant, icing, cookie, wafer, chocolate or sugar, with real relief, light
and thickness. No plain web boxes anywhere, not even the small stuff. Where this conflicts with
immersion below, cake-like wins. Immersion and camera work are a bonus on top.

Realism: the client called an evenly lit, clean-edged real-time render "bad". Path-traced renders pleased them.
See `docs/reference-photoreal.jpg` for the bar and `kitchen/photo.py` for how it was made (window light,
shallow focus, uneven piping, pores, torn crumb, scattering). For key visuals and interface parts prefer pre-rendered images
(strips, 9-slice frames, sprites, short scrubbed sequences) over live 3D. Render with
`flock /tmp/claude-0/s/586347289971/scratchpad/render.lock /tmp/claude-0/s/586347289971/scratchpad/bl/bin/python`;
the queue is busy, so plan about six modest renders (up to 900 px, 16 to 24 samples), test tiny, and run them
in the background while you build. `sets/*/` may hold finished parts by other designers: you may copy assets
from them into your folder, never edit there.

Use her real cakes: `docs/her-cakes.jpg` shows them, `media-inbox/crops/NNN.png` are the photos (only 220 px, so show them
at 240 px or less) and `media-inbox/catalog.json` has names, occasions and descriptions. Do not use 050. Lead
with 005, 036, 009, 015, 023, 031, 003, 025, 043. Her signature is objects made of cake: a gramophone, a crown on a pillow, a hat.
The generic cakes in the shared kitchen are for scenery only. The business name is probably "Crafty Cakes": use it.

## Deliver, in `mockups/<your-concept>/`

- `index.html` (plus your own `.js`/`.css`): a playable mockup, not a picture of one. Relative paths only.
- `poster.jpg`: 1600x1000, your best real frame. `NOTES.md`, under 30 lines: what works, what is faked, what a real build needs.
- Do not touch any other folder and do not run git: the lead commits. If you need to change the shared library, copy it into your folder.

## It must have

1. **Arrival**: an opening moment within 2 seconds of load, with one short line of text at most.
2. **The immersive side and the gallery side of your concept, and the transition between them.** This transition is the main thing being judged.
3. **Browse**: at least 9 cakes (vary style, seed, colours, scale), with a working filter by occasion (wedding, birthday, celebration) whose result is animated within the concept.
4. **Open a cake**: a continuous camera move, with no page change. Then circle it, get close, and **cut it** by dragging (`setCut`), and put it back.
5. **Ordering seed**: one believable place in the world where "make one like this" will live in phase 2. It says it is coming later.
6. **Plain list**: always one tap away, a simple accessible HTML list of all cakes that also opens them.
7. A **Skip** for anything longer than a second, Escape or Back to return, keyboard control, touch, visible focus, and gentle fades under `prefers-reduced-motion`.

## Motion

Things move like what they are made of: buttercream is thick and slow and settles; glaze pours,
stretches and drips; sponge squashes and springs; sugar snaps; flour drifts. Save spectacle for
arriving, opening and cutting. All else is under 400 ms. Write a proper spring or eased timeline, never linear.

## Shared kitchen

`mockups/shared/cakes.js` (Three.js 0.170, vendored beside it) gives six cuttable real-time cakes:
`makeCake(style, {seed, colors, scale, detail})`, `cake.setCut(0..1)`, `makeStand`, `studio(renderer, scene)`,
`sweep`, `frosting`, `glaze`, `STYLES`. See `mockups/shared/test.html`. Import it from `../shared/cakes.js`.
A high-detail cake is several hundred thousand triangles: use `detail:'low'` or images baked at load
for anything far away, and high detail only for the opened cake. Cap pixel ratio at 2, and render only when something moves.
Known flaw: a faint seam shows where the closed slice meets the cake; turn it away or hide it if it shows.
The cakes are stand-ins for her real ones: say so once, in small print.

## Rules

- The world is the design: art-direct light, colour, depth and typography as for a luxury film title. Avoid
  purple gradients, neon on black, glassmorphism, cream with serif and rust, tracked all-caps labels, 01/02/03, emoji, em dashes.
- Text is real HTML, 16px or more for reading, contrast at least 4.5:1. No invented prices, reviews or facts about Charmaine.
- One fixed look in light and dark viewer themes. Works at 390x800 and 1280x800, and in a 720 px wide frame.
- Served under a strict policy: only relative files, Google Fonts, and pinned scripts from cdnjs/jsdelivr/unpkg. No remote images, alerts, iframes or sound that starts by itself.
- If WebGL is missing, show the plain list with your poster image.

## Working method

Serve the repository root (one is already running at http://localhost:8123/) and screenshot with the installed
Playwright (`NODE_PATH=$(npm root -g) node script.js`). Look at every key state yourself, including
mid-transition frames and phone size, and be a harsh critic. Headless Chromium renders in slow
software GL on a busy 4-core machine shared with eight others: use small viewports while iterating, keep each command near a
minute, never leave a browser running, and expose a debug hook (such as `window.__go(state)`) to jump to states and freeze time.
Real speed on a phone cannot be measured here, so report triangle and draw-call counts instead. Scratch files go in
`/tmp/claude-0/s/586347289971/scratchpad/mock-<your-concept>/`.

Final report, brief: what the visitor does, what is strongest, what is weak or faked, counts, and what you did not verify.


## Site text (applies to every word a visitor reads)

Written with the harness `ghostwriter` skill, refined register, rules only. These rules override the copy guidance above.

- Say the thing plainly, in whole sentences with verbs, using contractions. Name the flavour, the size, the number of tiers, the occasion.
- Headings and labels are topic nouns ("Wedding cakes", "Flavours", "Order a cake"). No questions, slogans, counts, claims, "How it works" or "Why ...".
- Buttons are verbs that say what happens ("Cut the cake", "Send the order").
- No em dashes, no "here's", no "quietly", no "not X, but Y", no "No X. No Y. Just Z.", no selling words ("crafted", "elevate", "indulge", "seamless", "whimsical", "bespoke"), no closing line that repeats the section.
- Vary sentence length. Commas, semicolons and an occasional aside in parentheses are fine.
- Never invent facts about the business: no made-up prices, reviews, history or promises. Placeholder quotes and prices are labelled as samples.
- Before handing over, put the visible text (one heading or paragraph per line, headings marked `#`) in a file and run
  `python3 /home/user/doug-harness/.agents/skills/ghostwriter/scripts/check_rules.py --register refined <file>`; fix every FAIL.

- Stop your own background jobs by process id only, never with pkill or a name pattern: designers share one machine and script names overlap.
