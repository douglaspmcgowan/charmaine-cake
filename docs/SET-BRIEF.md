# Brief: one cake component set

Read `docs/SITE-PLAN.md` first. Build one complete component set in your own folder,
`sets/<your-set>/`. Do not touch any other folder, and do not run git: the lead commits.

The client's words: "super amazing looking cake styles... the entire site should look like
cake and frosting and dough... as detailed and realistic as possible... a custom component
system." Realism and beauty are the bar. A pink rounded rectangle is a failure. Someone
should want to lick the screen.

## Deliver

- `cake.css`: tokens and components. All tokens are custom properties on `:root`, prefixed `--ck-`.
- `cake.js`: custom elements or small behaviours. No build step, no framework (set-specific exceptions are in your prompt).
- `assets/`: WebP (or PNG/JPEG/MP4). No AVIF. All assets together under 5 MB.
- `index.html`: the showcase, with relative paths only.
- `README.md`: under 60 lines: the concept, tokens, each component's markup, how to regenerate assets.
- Any generator scripts, in `src/`.

## index.html

1. A mini Home page, built only from your components, following "Home, top to bottom" in the plan. Wrap it in `<main data-part="home">`.
2. Below it, every component with its states. Wrap each in `<section data-part="...">` using exactly these names:

`hero` (inside home), `button` (primary, secondary, small, disabled; hover, focus, pressed),
`card` (a cake catalog card, at least 4 with different cakes), `divider` (at least 3 kinds),
`heading` (display lettering that looks edible, real text), `nav`, `field` (input, select, textarea, error state),
`choice` (checkbox, radio, toggle), `slider`, `tabs` (or filter chips), `accordion`, `progress`,
`badge`, `quote`, `surface` (every material swatch), `footer`.

They must work: keyboard, visible focus, labels, 44 px targets, `prefers-reduced-motion`.

## Rules

- There are no photos yet. Make your own cakes in your technique: a hero and at least 4 clearly different catalog cakes. Never use photos from the web.
- Text contrast at least 4.5:1, on smooth areas. Body 16px or more. Live text is real text.
- Works at 390, 720 and 1280 px wide with no sideways scroll. Light comes from the upper left.
- One fixed palette in both light and dark viewer themes: set `color-scheme` and an explicit body background.
- The page is served under a strict policy: no remote images or fetches. Google Fonts stylesheets and pinned scripts from cdnjs/jsdelivr/unpkg are allowed. No alert, forms do not submit anywhere (preventDefault), no iframes.
- Give the page a two-to-four-word `<title>`.
- Copy is plain and warm. No invented reviews, awards, prices, or facts about Charmaine: label sample text as sample once. No emoji, no em dashes, no tracked all-caps labels, no 01/02/03.
- Content is visible on load, with nothing waiting for scroll to reveal it.

## Working method

Look at your own work. Screenshot with Playwright (`NODE_PATH=$(npm root -g) node script.js`,
`require('playwright')`, `chromium.launch()`), view the image, and be a harsh critic: does this read as
real frosting at first glance? Zoom into details at full size too. Expect three or more rounds.
Four people share 4 CPU cores, so keep any one command to about a minute, put scratch files in
`/tmp/claude-0/s/586347289971/scratchpad/<your-set>/`, and stop processes you start.

## The 3D kitchen (for sets that render)

`kitchen/kit.py` is a tested Blender kit: ridged star-tip `sweep`, `shell`, `kiss`, `rosette`, `rope`,
heightfield `field`, `puff` (inflates any 2D mask, such as lettering), periodic `noise` and `worley`,
materials `cream`, `glaze`, `candy`, and an orthographic `shoot` with a shadow-catching `wall`.
Copy it to your `src/` and change it freely. Run with
`/tmp/claude-0/s/586347289971/scratchpad/bl/bin/python`, and always render through the shared lock:
`flock /tmp/claude-0/s/586347289971/scratchpad/render.lock <command>`.
A 960x700 frame at 48 samples took 70 s, so test at 12 to 16 samples and small size, and finish at
24 to 40 samples (the denoiser is on). Run long final batches in the background, releasing the lock between images.
Known flaws to fix: whites clip and look plasticky (lower the light, warm the shadows, add fine
surface irregularity), cast shadows are too dark, shell ridges are too shallow, the rosette has a hole in its centre.
Strips tile because the light is directional: repeat objects past the frame and crop to whole periods.
For more colours, render in white and multiply: `out = img * colour ** (1 + (1 - luminance) * 0.6)` in linear light.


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
