# Films of cakes being made: where it stands (24 December 2026, after round two began)

Round two (see `docs/round-2/NOTES-C.md`): `web/makes.js` gives a way for every cake. `python make.py ID auto` draws it; `ID covered|moulded|piped|timelapse` forces one. The crown has three ways (`make_crown.py`), every other cake goes through `make_recipe.py`. The table below is from before round two and is kept for the numbers.

## Done, in `web/assets/make/` (listed in `index.json`)

| File | Cake | Pictures | Speed |
|---|---|---|---|
| `home-timelapse.mp4` | 036 crown, home page pose | 35 | 8 fps |
| `home-covered.mp4` | 036, home page pose | 44 | 11 fps |
| `home-moulded.mp4` | 036, home page pose, the first way | 46 | 12 fps |
| `005`, `009`, `021`, `025`, `048` `-timelapse.mp4` | gallery pose | 31 | 8 fps |

All are 170 to 290 KB. Stills from every one were looked at on flat pink; none has been played on the site.

## Left

- `012-timelapse`: not started. A small rough strip looked good.
- `036-timelapse` in the gallery pose: stopped part way; start it again. `036-covered` in the gallery pose: not started.
- The other cakes: not started, as asked. 043 and 050 were to be left alone.

## Commands

    export S=/folder/with/bl/bin/python     # Python 3.13 with bpy 5.3.1, numpy, scipy, pillow
    export EXP_WORK=/a/work/folder          # pictures are kept here, so a stopped film carries on
    web/bake/make.sh 012 timelapse
    web/bake/make.sh 036 timelapse
    web/bake/make.sh 036 covered
    web/bake/make.sh 036 covered --home     # home page pose; 036 only
    web/bake/make.sh 003 auto               # the way web/makes.js gives it
    web/bake/make.sh 012 timelapse --size 200 --samples 3 --only 1,4,8,16,24     # quick look; use another EXP_WORK

`make.sh` goes through `experiments/slot` (one core, two minutes at a time) and repeats until the film is finished.
ffmpeg is needed. Delete a picture `EXP_WORK/NAME/NNN.png` to have it drawn again.

Tools in `web/bake/film-tools/`. All but `flat.py` need `EXP_WORK`; `repack.py` and `plans.py` also need `CAKE_FONTS=web/bake/film-tools/inputs` and `$S/bl/bin/python`:

- `flat.py OUT.png 0,10,30 FILM ...` stills from the finished film on flat pink, and below them the difference from pink times six. Shows stray shadow.
- `strip.py FILM 7 300 [0,4,8]` sheet of the drawn pictures.
- `repack.py FILM ...` makes the film again from pictures already drawn, in seconds.
- `plans.py 012 030 ...` what the recipe thinks each cake is made of. Draws nothing; use it to find cakes that crash.

`inputs/` holds the two fonts and the fallen fondant sheet. The home page surface is worked out again when missing.
`web/assets/ground/frosting-*.bin` were changed by other work today; the home films were drawn over the earlier surface.

## Time

One gallery cake: about 10 minutes on one core (570 to 650 s) with all three slots busy. 54 cakes is about 9 hours on one core, about 3 on three.
Home page films: timelapse 13 min, covered 15, moulded 21.

## Format

Colour in the left half, cover in the right, not premultiplied, shadow in the cover, h264, yuv420p, bt709.
Gallery halves are 480 x 480 and framed as `site/assets/cakes/NNN.webp`; the last picture is that still.
Home halves are 480 wide and as tall as their box needs. Each has its own box: use `box_css` in `index.json`.

## What was learned

- Brown smudge beside the cake: the frosting hill loses a little sky light, up to 17 percent cover, so a cut at 4 percent was not enough. `clean()` in `make_film.py` fades low cover, on the home films only.
- Light dotted rim: `spread()` was painting cake colour over shadow. Fixed, and all films packed again or drawn since.
- White fondant painted gold late, and cord half laid, do most of the work of looking handmade.
- The order comes from the order of the model, so whatever a piece rests on is there first.

## Still looks wrong

- `home-covered`: a small pinched bead on the front fold, pictures 7 to 18. Smoothing the sheet (`ironed()`) did not remove it. The sheet still reads a little like cloth. The weakest of the three.
- `home-moulded`: the shadow of the falling ball is lumpy and cut straight at the right of the box, and the cord is cut there too for a moment. A wider box in `make_crown.py` would fix both.
- 048: the yellow flower comes late and all at once. 021: white on white pearls are hard to see arriving.
- 025: some leaves show for a few pictures before the flower that covers them.

## Cakes the recipe handles badly

- 030 crashes: no part counts as a body, so an outline curve is picked, and `world()` in `make_recipe.py` needs a mesh. In `sort()`, turn that curve solid as is done for `thick` ones. 054 had the same crash and now plans, but has not been drawn.
- 002: about half the film goes on tiny ruffles on the topper. Give many small things in one place less time (the weights `w` in `Cake`).
- 007: the cover arrives after the pages.
- 004: a dark slit in the skull while it is a lump. A fix is in `relaxed()` (seams joined) but 004 has not been looked at since. The same goes for the board under 003.
- 001 to 005, 007, 009, 012, 021, 025 and 048 were seen in rough strips. Nothing else has been seen or successfully planned.
