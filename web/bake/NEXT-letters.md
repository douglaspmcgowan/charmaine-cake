# Letters: where this stands

The file format and the way to set text are in `web/assets/words/README.md`.

## Done

- Drawings of A to Z, 0 to 9 and `' " , . - & ? ! + / : @ ( ) #` for chunky piping and knife-cut letters: `web/bake/alphabet.py`. `experiments/c/hands.py` picks them up, and any text can be written. The lines set by hand are unchanged (`check/same.py`).
- Pictures of the alphabet: chunky brown, chunky cream, cutouts brown.
- The three home page lines in all four styles.
- Cream headings in chunky and cutouts: Cakes, All cakes, Order a cake, Thank you.
- Four spare chunky brown lines: All, All cakes, Birthday, Cakes. The alphabet does the same job.
- Four clips with their last frames: `web/assets/preview/letters-{chunky,loose,cutouts,ropes}.mp4` and `.webp`.
- All of `web/assets/words` is about 1 MB.

**Update, same day:** items 1 and 2 below are done and in the site.

## Left

1. **Cutouts cream alphabet.** Without it, a cake name can't be a large cream heading in fondant. Eleven rows; the last rows of the brown one took about a minute each on a busy machine. Every run keeps the rows it finished, so run it until it prints the file name:

       web/bake/words.sh cutouts --kind alphabet --ink cream

2. The heading "Page not found" in both styles:

       web/bake/words.sh chunky "Page not found" --ink cream
       web/bake/words.sh cutouts "Page not found" --ink cream

3. Look at them, then check the cream alphabet as set lines:

       $CAKE_TOOLS/bl/bin/python web/bake/check/setline.py out.png cutouts cream 80 "Mickey Mouse" "Clubhouse 2014"

`web/bake/check/loop.sh 0/1` does 1 and 2 without watching; run `web/bake/words.sh index` after it. Cake names as whole lines were dropped on purpose: set them from the alphabet.

Not started: lower case and alphabets for loose and ropes. They only write the home page lines.

## What it needs

- `CAKE_TOOLS`: a folder with a Python environment at `bl/` (Python 3.13; bpy 5.3.1, numpy 2.5.5, scipy 1.18.1, pillow 13.0.0). It defaults to the scratch folder of the first machine, which does not outlive it. `playpen.ttf` and `pacifico.ttf` were in that folder too, for `kitchen/renders/kit.py`; whether the letters need them was not checked.
- `ffmpeg` for the clips.
- `$CAKE_TOOLS/exp-letters` holds caches only (icing grounds, alphabet rows, film frames). All of it is made again when missing.
- `web/bake/records/` holds one small file for each picture. `index.json` and `alphabet.json` are gathered from it, so keep it. Delete a record to have `all` bake that picture again.

## Other commands

    web/bake/words.sh chunky "Any text"                   a new small brown line
    web/bake/words.sh cutouts "Any text" --ink cream      a new cream heading
    SCRIPT=films.py web/bake/words.sh ropes               a clip, run until DONE
    web/bake/check/films.sh chunky cutouts ropes loose    all the clips

In `web/bake/check/`, run with the same Python: `comp.py OUT FILE...` lays baked pictures on icing, `flat.py` draws letters without baking, `same.py web/bake/check/hands_before.py` checks the hand-set lines. `sheet.py STYLE 2,12,35` shows film frames; it needs `EXP_WORK` set to `$CAKE_TOOLS/exp-letters` and the frames still there.

## Learned

- The slot stops a command after two minutes, so every long bake has to keep its parts and carry on.
- 24 samples with the denoiser are enough for the alphabets and 16 for lines; 64 were many times slower.
- Brown can't be tinted from cream: dark icing shows its gloss, cream shows soft shading. One brown bake serves pink and yellow.
- Small cutouts looked too widely spaced, so their spacing was tightened (`loose=1.0` in `alphabet.py`).
- Strong wobble makes short strokes blobby, as in the arms of E. It is limited for lines not set by hand.
- `:`, `+` and `#` mean something in the line notation, so inside `alphabet.py` they are `|`, `^` and `$`.

## Still looks fake

- In the clips piping goes about a stroke a frame, so the bead and the pulled tail are hardly seen. More frames or a longer clip would show them.
- Letters are baked on flat icing: in the browser they don't bend over ridges.
- Letters set from the alphabet don't melt into or shade each other where they touch.
- Where piped strokes cross, the melted join is there from the first stroke.
- Small cutouts look slightly puffy for something cut with a knife.
