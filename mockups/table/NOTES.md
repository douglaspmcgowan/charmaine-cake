# The Endless Table

One banquet table made of cake, 88 table units long, joined end to end so it never stops. Scroll, drag, swipe, the arrow keys, the round arrows and the occasion buttons all move along it.

## What works
- Four stretches of table (birthday, christening, wedding, baby shower), each with its own icing, wall and signs.
- Birthday cake: press it, then drag across it, use the cherry slider or press the button. The knife goes in, the slice comes out and turns, and it goes back the same way.
- Gallery: 34 of Charmaine's cakes on iced cookies, with occasion filters. It is the plain, readable list, one press from the table.
- Order a cake: an iced invitation that writes itself from the form.
- Escape and Go back, visible focus, reduced motion (fades and jumps only), phone and tablet layouts.

## What is faked
- The table, scenery cakes, cookies, buttons and lettering are path-traced pictures made in Blender (src/), slid past one fixed camera. They can't be walked around.
- The cut is eight pictures of the slice turning, so the angle can't be chosen.
- The scenery cakes are computer-made stand-ins. The page says so by the cut cake.
- The invitation sends and saves nothing.

## What a real build needs
- Charmaine's photographs at full size. The cookies hold renderings modelled on small copies.
- More wedding and christening photographs. There is one wedding cake to show.
- A decision on the branded and character cakes, which are left out until the trademark question is settled.
- Film or stills of one real cake being cut, from a locked camera.
- An order form that sends, with a privacy note.

## Checking it
`__go(x, "gallery" | "order" | "table")` jumps anywhere and `__cut(0..1)` holds the slice at any point.
Rebuild: set `KITCHEN_OUT`, `CK_FONT` (Pacifico) and `CK_LOCK`, run `python src/table.py job:occasion scale samples` with Blender's Python, then `python src/post.py rawdir scale`.
