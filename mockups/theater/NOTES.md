# The Cake Theater

Mood: matinee in a pastry-shop theater. Pistachio fondant, ivory buttercream, gilded biscuit, chocolate glaze and cherries.

## What works
- A buttercream curtain (20 rendered frames) parts on arrival and shuts, drops a title plaque and reopens between occasions.
- Four sets with their own backcloth, biscuit flats and light: birthday, christening, wedding, baby shower. Celebration cakes play in front of the shut curtain.
- 38 scenes: 34 photographs of Charmaine's cakes in gilded frames on sugar ropes, and 4 computer-made cakes. Arrow keys, wheel, swipe, discs and occasion tickets change scene. Fast presses skip ahead.
- The birthday cake can be cut by dragging, by the cherry slider or by button, and put back.
- Gallery: a quilted cloth drops in, with frames on balconies and animated occasion filters. A frame opens on its own set.
- Order: a wafer invitation that fills in as you type.
- Escape goes back. Reduced motion uses short fades. Layouts for phone, tablet, short frames and wide screens.

## What is faked
- The four unframed cakes are computer-made and labelled as such. Her photographs are 220 px crops, so they stay small.
- The order form sends and saves nothing, and says so.
- The slice turns through 8 rendered frames. Everything else is still pictures moved by the page.
- Cake descriptions come from media-inbox/crops/catalog.json. Descriptions of the computer-made cakes describe the pictures.

## What a real build needs
- Larger photographs from Charmaine, ideally cut out so her own cakes can stand on the stage, and film of one being cut.
- Her wording, prices, area and lead times, and a place for orders to go.
- Real links and browser history for each cake.

## Rebuilding pictures
`src/theater.py JOBS SCALE SAMPLES` renders with Blender's Python module, then `src/post.py RAWDIR` writes `assets/`.
Test hooks: `__go(scene number, "star-wedding", "005", "gallery" or "order")`, `__cut(0..1)`, `__open(0..1)`.
