# Everything Is Cake

Open `index.html` from any web server (it uses JavaScript modules). It has no WebGL: every object is a Blender picture, shown on a canvas.

## What works
- Room: the lamp comes on and the knife goes to the gramophone. Click an object to open it, or drag the knife across it to cut it.
- Drag across bare wall, or open a drawer, and the whole room splits like a cake. The cabinet stands behind it.
- Cabinet: 55 cakes in edible frames, an occasion filter, and one empty shelf for a future order.
- Six cut-open cakes: gramophone 005, crown 036, mask 009, ornament 015, hat 003, carousel 043. The other 49 open as a photo cake that also cuts.
- Cake list, Back, Escape, arrow keys, C (cut), Z (closer), Skip, touch, and short fades for reduced motion.

## What is faked
- Models are stand-ins built by eye from her photos. All sponge and fillings are invented.
- Turning covers about 28 degrees each way, with cross-fades between still pictures. It isn't a full circle.
- The cut follows one fixed line. The knife can go anywhere, but the slice always comes from the same place.
- Slices of the mask and carousel are missing in the room view because a neighbour stands there. The closeup hides that neighbour.
- Ordering is a "later" card only. Occasions come from the captions, and only one cake is marked as a wedding.

## What a real build needs
- Her approval of names, photos and occasions; brand and character cakes need a rights check.
- Photos of the real objects from all sides, then finer models, more turn frames (24 or more) and a cleaner denoise.
- AVIF pictures in two sizes, and tests on real phones. Speed on a real phone hasn't been measured.

## Files
`room.js`, `room.css`, `cakes.js`, `data.js` (picture positions), `img/`, `parts/`, `photos/`, and `src/` (Blender scripts, not needed by the site).
Debug: `__go('cake/005')`, `__go('', {p:.5})` for the cut, `__go('', {a:.5})` for the turn, `__hold=.4` to freeze a move.
