# The Cake Museum

Six rooms made of cake, walked front to back: foyer, birthday, christening, wedding, baby shower, order.

## What works
- Scroll, swipe, arrow keys, arrow buttons, doorways and room buttons all walk. Each stop puts the spotlight on one piece.
- The vase in the birthday room is cut by dragging, by the slider or by the button, and the slice goes back.
- The gallery has 34 of Charmaine's cakes with animated occasion filters. A cake opens, can be found again in its room, and can start an order.
- The order room swaps the cake on the plinth as the occasion changes and writes the invitation line.
- Reduced motion replaces the walks with short fades. Without WebGL2 the gallery opens first and the rooms are still pictures.

## How it's made
- `src/museum.py` models and renders everything in Blender (Cycles). `src/post.py` turns the renders into WebP.
- Each room is rendered from two cameras. `museum.js` throws both pictures back onto a plain box of the same size, so walls, floor and doorways move with true depth. Cakes, frames and ropes are cut-out pictures standing at their real distance.
- Debug: `__go(stop, view)`, `__cut(0..1)`, `__stops`.

## What's faked
- The room cakes, the vase and its slice are computer-made, and the page says so. The slice is eight pictures.
- Charmaine's photos are 220 px wide, so they never show larger than about 230 px.
- Ordering sends and saves nothing.

## What a real build needs
- Larger photos, a second wedding cake at least, and Charmaine's own wording for each cake.
- A decision on branded and character cakes, which are left out here.
- A place for orders to go, and testing on real phones (the pictures use roughly 200 MB of graphics memory).
