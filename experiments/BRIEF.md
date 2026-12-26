# Round one: six experiments

Two complete versions of the site are planned, **painted frosting** and **fully fondant**. Each experiment below answers one question for both, as a short clip or a small touch page that Douglas will judge on a phone. Read `docs/INTENT.md` first: it says what counts as good and what has already been turned down.

## What Douglas said about the last trial

- "How can we make the fondant loading or showing more realistic or hand made?" Then: "let's also try the fully fondant we just need better loading."
- "the cake going in could look better. Like maybe components being molded or appearing?"
- "we don't have to repaint the scene every new loading. So how can we make this more continuous and seamless."
- "make the interactions better. Bc if you mess with it too much by the cake it looks weird."
- "the hand painting looks better for sure, that should be the emphasis for everything. Can we have the letters look hand drawn too?"

## The six

| | Question | Files to make |
|---|---|---|
| A | How does fondant arrive? | `a1-rolling-pin`, `a2-drape`, `a3-pressed-ball` |
| B | How does frosting arrive? | `b1-strokes`, `b2-dollop` |
| C | What are the letters? | frosting: `c1-loose`, `c2-neat`, `c3-chunky`; fondant: `c4-ropes`, `c5-cutouts`, `c6-pressed` |
| D | How is the cake made? | `d1-moulded`, `d2-rises`, `d3-placed` |
| E | What happens when you touch it? | `out/touch/index.html`, frosting and fondant |
| F | How does one page become the next? | `f1-scrape-repaint`, `f2-smooth-press`, `f3-fold-over` |

## Rules

- Motion and shape come from how the material behaves: weight, stiffness, stickiness, a hand or tool pushing. Work it out in numpy (or on the graphics chip for E). A picture being uncovered by a moving edge is what failed last time.
- Everything is one surface. No outlines, borders, trims, sponge, cards or patterns. No visible hands, and no tool except where the experiment is named for one.
- Hand made means uneven: speed, pressure and angle change, nothing repeats exactly, there are small pauses. It does not mean messy.
- Lettering says `Charmaine's` over `Cakes`; the button says `See the cakes`; the gallery says `Crown on a pillow` and `Back home`. No other words.
- Colours, lamps, camera and the crown cake (036) are the ones in `scene.py`. Keep them so the pieces fit together.
- Clips are 312 wide, 24 to 36 frames, 10 to 12 a second, starting and ending on a held picture that looks finished. Stills are 624 wide.
