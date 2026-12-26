# The Giant Cake

The website is one four-tier cake. The visitor starts with the whole cake, dives into a tier, scrolls down the
frosting past her cakes, passes through a cut that opens behind a knife, and ends on the cake board.

## Works
- Whole cake as a map: tap a tier, scroll or swipe to dive in. The dive lines up the same piped rim in both pictures.
- 24 of her cakes in piped, beaded and rope frames on four tiers; the plain list holds 55.
- Occasions: a palette knife spreads frosting over the cakes that do not match.
- Scroll cut: the frosting opens as you scroll down and closes as you scroll up.
- Open a cake: its frame moves in, then a drawn cake can be turned, brought closer, cut by dragging and closed.
- "Order one like this" carries the chosen cake down to the order plaque, which says ordering comes later.
- Keyboard, Escape, browser Back, touch, visible focus, reduced motion. No WebGL and no libraries.

## Faked or limited
- Every tier, frame, plaque, biscuit and knife is a path-traced picture; the tier walls between them are painted tiles.
- The cake that turns and cuts is one drawn stand-in for all of her cakes. Her photographs are only 220 px.
- Turning is ten pictures that repeat every 40 degrees; the cut is ten pictures, cross-faded.
- Flavours in the cut are samples. Tier contents are my own grouping of her catalogue.

## A real build needs
- Her original photographs, and a real cut or turntable video for a few cakes.
- Renders at twice this size for large and sharp screens (`src/giant.py`, `src/parts.py`, then `src/bake.py`).
- Real flavours, contact details and ordering rules. Advice on cakes that show brands or characters.
