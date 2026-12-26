# The Dollhouse Cake

A frosted house swings open on its hinge, and the cut cake inside is the website. Each room is a collection or a page.

## What works
- Tap, drag or scroll to open the house. Tap a room to move in, then a picture to take it off the wall.
- An opened cake can be turned, leaned into, cut with the knife and put back.
- Occasion buttons on the wafer tray pour icing over the pictures that don't match and dim rooms with none left.
- Room to room, Escape or Back, arrow keys, touch, reduced motion, and a plain list with search that opens all 55 cakes.
- Without WebGL the plain list appears by itself.

## What is faked
- The house and rooms are path-traced pictures draped over their own depth. The camera moves for real, but only within the angles that were drawn, so you can't walk round the back.
- Charmaine's cakes are small Instagram photos on a picture-shaped cake. Circling one turns that cake, not the real one.
- Every slice is the same drawing of sponge, cream and jam. The flavours on the shelf are samples.
- "Order one like this" only moves to the empty room, which says ordering isn't open.
- Weddings share the attic with two celebration cakes, because there is only one wedding cake in her photos.

## What a real build needs
- The original photos, several angles of a few cakes, and one real cake photographed cut open.
- Final renders at twice this size, with phone and desktop versions.
- Charmaine's flavours, sizes, prices and contact details, then an order form for the empty room.

## Files
`index.html`, `style.css`, `app.js`, `cakes.js`, `img/`, `photos/`. `src/` holds the Blender and baking scripts, which the page doesn't load.
