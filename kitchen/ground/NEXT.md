# Grounds and loading films: where this stands

All four openings are drawn, in both sizes, and in `web/assets/load/`: `dollop`, `ball`, `strokes`, `drape` (each also as `-wide`, with a `.webp` of the home ground). Phone 468x1012, wide 1284x536, 12 fps, h264 yuv420p, 45 to 62 frames, under 500 KB. The last frame of each is the bare home ground with its ledge and no button, `ledge-NAME-KIND-ground.png` from `ledge.py pack`: end `film.sh` on that picture, never on the `home-*-ground.png` of `home.py`, which has the button in it; `web/tools/have.sh` lists them in `web/js/have.js`.

The frosting page (`web/assets/ground/frosting-page.json`) was judged again and kept: a calm tile (luminance spread about 2.8/255), thin low ridges that repeat about every 844 css px. Not worth replacing.

## How the films are made

Every heavy step goes through `experiments/slot` (`run.sh` does that); results go to `$EXP_WORK` (`$S/exp-grounds` unless set). `until.sh WORDS cmd...` repeats a step (two minutes each) until it prints WORDS. `film.sh DIR GROUND.png NAME [CRF]` encodes drawn frames; export `S`, `EXP_WORK` and `CAKE_ROOT` first. The scratch folder needs the saved inputs from `work/` (`cp work/*.png work/*.npz "$EXP_WORK"/`), including `knife-{tall,wide}-end.npz` and `knife-{tall,wide}-fondant-end.npz`.

- **dollop, ball**: `spread.py`, `ball.py` (earlier work; frames are surfaces for `knife.py ... draw`).
- **strokes** (`strokes.py`): `strokes.py NAME trace` runs the knife solver once with `knife.TRACE` set and records where each blade touched, when, and its load. `strokes.py NAME film 56` writes the surfaces `knife-NAME-strokes-*/NNN.npz`: the final icing is shown behind the blade, a low-passed copy where a later stroke covers it again, the hill by one sweeping knife, the yellow by the gold blade. The end equals the home ground exactly. Then `until.sh 'ALL DRAWN' knife.py NAME-... draw WIDTH SAMPLES DIR` and `film.sh`. `knife.py` has small `TRACE` hooks in `work()` that do nothing unless `TRACE` is set.
- **drape** (`drape.py`): `drape.py NAME film 56` writes `knife-NAME-drape-fondant/NNN.npz` (fondant grid, D=.013): bare board, sheet laid from one side with a thick rounded front and a few broad folds, ten or fourteen palm presses that flatten it (the cake's slope rises only under them), then `rub()`, a last smoothing pass between 3.34 s and 4.15 s: a hand in three strokes (two overlapping along the creases, one along the ridge) sets the height to the finished home height behind a feathered front, with a press of at most .02 just ahead. The yellow piece follows. Draw with `until.sh 'ALL DRAWN' knife.py tall-drape-fondant draw 468 10 DIR` (wide: `wide-drape-fondant draw 1284 5`), then `film.sh DIR $E/ledge-tall-fondant-ground.png drape 20` (`ledge-wide-fondant-ground.png`, `drape-wide`). Edit drape.py and delete the npz and png of frames that change; the draw skips frames that exist.

## Still open

- Whether `work/` (about 35 MB) belongs in git.
- Drape is soft at small size: folds are low contrast, and the palms are only seen by their effect.
