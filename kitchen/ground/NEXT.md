# Grounds and loading films: where this stands

Stopped 24 December 2026, part way. No film exists yet.

**Update, same day:** the red specks are out of all three frosting and home files (steps 3's stopgap and 4 were run and looked at). The dollop and ball films are drawn, checked and in the site (steps 1 and 2 are done; palm marks can no longer go through to the board). The calmer frosting page is still to be drawn, then strokes and drape. `work/page-v1/` is left out of git.

## Finished files

All in `web/assets/ground/`. Format: `bins.py` (u32 header length, JSON, webps end to end).

| File | State |
|---|---|
| `fondant-page.json` | In the site. Good. Tiles without a seam. |
| `fondant-home.json` | In the site. Good. No lettering, no corner folds. |
| `frosting-page.json` | In the site, but to be replaced: ridges too strong behind small words, the same diagonal strokes show when it repeats, small red specks. |
| `frosting-home.json` | Usable. One red patch under the button's lower edge; the fix is written but the file has not been packed again. |

`web/assets/load/` is empty.

## Before starting

Every step goes through `experiments/slot`; `run.sh` does that. Results go to `$EXP_WORK` (`$S/exp-grounds` unless set). In a new container, put the saved inputs back first:

    mkdir -p "$EXP_WORK" && cp kitchen/ground/work/*.png kitchen/ground/work/*.npz "$EXP_WORK"/

`work/` (about 35 MB) holds what took long to draw: every home piece, the first version of both page grounds (`page-v1/`), and the worked-out ball. Whether it belongs in git is an open choice. The rest is worked out again by the scripts. `$S/exp-grounds` still has the dollop film worked out for all 48 frames (`dollop-sim`) and strokes for 40 (`strokes-sim`), if that scratch folder survives.

`until.sh WORDS ...` repeats a step until it prints WORDS; each go is at most two minutes.

## Left to do, in this order

**1. Dollop.** `spread.py`, new timing, never looked at.

    ./until.sh 'ALL WORKED' spread.py dollop sim
    ./until.sh 'ALL DRAWN' spread.py dollop look 4,10,16,22,26,28,31,34,37,40,43,46 OUT.png 208
    ./until.sh 'ALL DRAWN' spread.py dollop draw
    ./run.sh spread.py dollop encode

Look for (seen with the old timing, `work/dollop-look-first.png`): several strokes moving at once in frames 28 to 40, so no single hand; dark holes near frame 31; board showing in the bottom corners until about frame 40.

**2. Ball.** `ball.py` and `smoother.py`. The first look is `work/ball-look-first.png`. Since then: slower first push, bigger and deeper palm marks, longer tracks, and no empty button outline before the yellow lands. The dough is worked out for this version (`work/ballsim.npz`); no picture of it has been seen.

    ./until.sh 'ALL DRAWN' ball.py ball look 8,11,12,14,18,22,26,30,33,35,37,39,41,43,45 OUT.png 208
    ./until.sh 'ALL DRAWN' ball.py ball draw
    ./run.sh ball.py ball encode

After changing the pushes, delete `$EXP_WORK/ballsim.npz` and run `ball.py ball sim`.

**3. Calmer frosting page.** `page.py`, function `frosting`, now has lower ridges, closer pinks and wider strokes whose direction drifts. That last setting has not been looked at. Tried and rejected: strokes crossing at random angles (looks like a heap of sticks).

    rm -f "$EXP_WORK"/page-frosting*
    ./run.sh page.py frosting look OUT.png
    ./until.sh 'ALL DRAWN' page.py frosting draw
    ./run.sh page.py frosting pack

Stopgap that only takes out the red specks: copy `work/page-v1/page-frosting*` to `$EXP_WORK` and run the pack line alone. Not tried. `page-v1/page-frosting.npz` is taken to be the surface those pieces were drawn from, by its time stamp.

**4. Pack both homes again** (red patch), before encoding any film, because films end on `home-KIND-ground.png`, which this step writes.

    ./run.sh home.py frosting pack
    ./run.sh home.py fondant pack

**5. Strokes.** As dollop, with `strokes` for `dollop`.

**6. Drape.** Not started. Begin from `experiments/a/a2.py`. End on the corrected surface; let the palms bring the texture; close the corners gradually (the jump is the `grow` and `flat` steps at 2.24 to 2.415 s in `a2.draw`).

**7. Yellow button material for the site.** Promised to the site's builder, not started: a long bare yellow strip per kind, normal and pressed, with places to cut it.

Films: 468 x 1012, 12 a second, 48 frames, h264 yuv420p, bt709 limited range, under 500 KB, plus a `.webp` of the last frame. `reel.py encode` does this. Put the last drawn frame next to the ground before calling one finished.

## Learned

- Red specks are creases where light bounces from pink to pink. `bins.heal` lifts them without drawing again. Tried on the frosting home picture: the patch under the button reads as shade. It is now in both packs and in every film frame, but no pack has been run with it.
- Average colours in float64. In float32 the page came out about 6 levels off.
- The page uses far lamps and a flat camera, so its light is even and it tiles. Home keeps the near lamps.
- For fondant before the button lands, use `home.ice('fondant', 'bare')`. `no_pad` in `experiments/a/dough.py` leaves the outline of the button.
- `bare-*.npz` files in `exp-a` come from the old folded surface. Do not use them.
- A film frame takes 20 to 35 s on one core, so a film is about 20 to 30 minutes of one core.
- Places in `slot` are won by chance. With about nine jobs waiting, one of mine waited over 15 minutes.

## Home on a wide screen (idea only)

Home is drawn 3.9 x 8.44 units. A 16:9 desktop at the same height needs about 15 x 8.44. Stretching or mirroring would show. It needs its own ground: the same hill, cake and button in the middle, with new strokes laid out to both sides, drawn in about four times as many pieces, and its own last film frame.
