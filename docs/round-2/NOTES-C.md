# Notes from C (the cakes being made)

## Done

- `web/makes.js`: a way and one line of why for each of the 54 cakes (043 and 050 are `null`: not filmed). `way` is the main way; `then` is what is done after on the finished body. Chosen from contact sheets of the stills, not from the photographs.
- Crown, `moulded` (the home page one): the ball is lowered a hand's height and squashed as it lands, not dropped from above the page. The cord is laid from one corner, side by side, the hand stopping at each corner to press on an ornament; its loose end lies on the cake. The ring is lowered on, then each strap is brought in and stood at its foot, and later bent over and pressed at the top, one after another. The frame is wider and shorter (`box` in `index.json` changed; see below). `home-moulded.mp4` is drawn again: 62 pictures, 12 fps, 5.2 s.
- Crown, `covered`: stiffer, heavier cloth (few broad folds, drawn once as `fall-6.npz`), a thicker sheet, smoothed from the top down, then the hem left lying on the board is cut off along the foot with a knife and the strip is lifted and taken away. Four extra pictures. Seen in rough strips only; the full film is not drawn yet.
- Crown, `timelapse`: only the frame is bigger. Not drawn again.
- General recipe (`make_recipe.py`), now with `way=` (`make.py ID covered|moulded|piped|timelapse|auto`; `auto` reads `web/makes.js`):
  - `covered`: any lump that is not shared becomes a body under a sheet. Sheets have 3 to 4 broad folds, are smoothed from the top down, and the hem is cut off at the foot with a strip lifted away (`strip_for`, `trim`).
  - `moulded`: bodies are made from a ball, a different handled shape in each picture.
  - `piped`: small things are squeezed out wide and low, then pulled up. Not drawn yet on any cake.
  - New pieces arrive from just above and in front, a little tilted, not sideways.
  - Ruffles and other large groups go on in rows from the bottom up, over many pictures; rows of little flowers are one run.
- `make.sh` copies every `film-tools/inputs/fall-*.npz` it finds. `fall-6.npz` is not committed; it is worked out again on first use (about two minutes of cloth, inside the first two `slot` runs).

## For the site (D)

- `home-moulded.mp4` is 5.2 s long and the page plays films at `seconds / 2.6` speed, so it plays twice as fast as drawn. Either let the home film take longer or tell me to cut it.
- The new `box_css` of the home films is wider than the page: `left` is -40 and `width` 470 (page 390). The film's edges are shadow only, so the page may clip it.

## Still wrong

- Crown `moulded`: the faint grey smudge to the upper left of the ball in the first pictures (the hill of frosting losing a little light) is still there. The straps still stand open like a tulip before they are bent, which looks odd for a moment.
- Crown `covered`: the plate left by the cut hem is a little too flat and square when it is lifted. A dark thin line remains along the foot where the sheet's cut edge is. Not yet drawn full size.
- 030 still crashes: the scene has no body that the recipe can use (only an outline and loose tubes). Not looked into further.
- 004: a dark slit in the skull while it is a lump (picture 4). A mix-in of the finished surface was moved later in the shaping to remove it; not looked at since.

## Not checked

- Nothing has been played on the live site, at any size.
- No cold second opinion was asked for.
