# Notes from the site (job D)

## What the site now expects

- **Wide pictures (job A):** `frosting-home.json` and `fondant-home.json` made for windows wider than tall. Until then the hill melts into the repeating page ground at the sides on wide windows and tablets. Nothing is mirrored. The loading film is used only where the home picture fills the window; elsewhere the drawn opening is used.
- **Letters (job B):** arrivals are read from `assets/words/` by presence. Nothing in the site waits for new ones.
- **Cakes (job C):** `makes.js` is read as before.
- **Grounds and openings (lead):** drop files in `assets/ground` and `assets/load` and name them in `settings.js`.

## Still short

- After a page change the new words finish being laid about 1 to 1.5 s in. The page can be used at once, but it is not all there inside .7 s.
- The knife is a roll that starts at the side the finger was on and leads at the finger's height. It does not start at the press itself.
- A new cake is lowered with a rebound. There is no hand in it.
- Fondant: cakes carried by the palms slide sideways in the air.
- With the CPU slowed 4 times, the fondant page change averaged 22 ms per frame of drawing work (90th percentile 48 ms); frosting 6.5 ms. Fondant is heavier because the palms blur the whole page.
