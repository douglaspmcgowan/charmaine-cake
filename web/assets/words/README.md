# Words

Each picture is one line of text in icing, taken apart so the browser can lay it on any icing. Made by `web/bake/words.py`.

One unit is 100 css pixels. Styles: `chunky` (piped capitals), `cutouts` (knife-cut capitals), `loose` (piped script), `ropes` (rolled script). The last two write the home page lines and every word a heading or yellow button can say (`w-` files, `word: 1` in the index; `web/bake/said.mjs` lists them); other text beside them uses the capitals of `chunky` and `cutouts`. After changing a heading, run `web/bake/words.sh all`, then `web/bake/words.sh index`.

## The picture

One opaque webp, `w` wide and `2.5 h` tall, plain colour (not premultiplied).

| Rows | What | Read it as |
|---|---|---|
| 0 to h | colour | the icing of the letters, carried on past their edges so no pink shows |
| h to 2h | cover, grey | 0 nothing, 1 letter |
| 2h to 2.5h, left half | shade, grey, half size | `s = value * 1.25`; what the letters do to the light on the icing |
| 2h to 2.5h, right half | time, grey, half size | 0 to 1 over the whole line: when that spot is laid |

    page  = icing * vec3(pow(s, tint[0]), s, pow(s, tint[1]))
    final = mix(page, colour, cover)

- The time map is filled in everywhere, so the shade arrives with its own letter: use `on = smoothstep(t, t + .02, now)` on both the cover and `1 - s`.
- Piped lines and ropes: time follows the nozzle, with a pause at every lift. Where strokes cross, the earlier time counts, so no hole opens. Each rope has its own stretch of time (`strokes` on the home lines), so a rope can be set down whole or from one end.
- Cutouts: one time for each letter, in an uneven rhythm. `pieces` gives each one's box, to bring it down and press it on.
- Keep half a pixel away from the seams between the panels when sampling.

## index.json

`STYLE -> text -> KEY -> entry`. KEY is `brown` (small, .20 high), `cream` (heading, .34 high) or `big` (the name on the home page).

| Field | Meaning |
|---|---|
| `file`, `px`, `u` | the picture, its `[w, h]`, and pixels per unit |
| `size` | `[w, h]` in units |
| `baseline` | one for each row of text, units down from the top |
| `ink` | left and right end of the letters, in units |
| `cap` | height of a capital, in units |
| `tint` | the two powers for red and blue |
| `at` | home page lines only: where the top left corner goes on the 3.9 x 8.44 page |
| `pieces` | cutouts: `[time, x0, y0, x1, y1]` for each letter, in pixels |
| `long` | piped lines: length of the icing in units, for an even speed between lines |
| `strokes`, `path` | home page lines: when each stroke starts and stops; the nozzle as `[time, x, y, radius]` in units from the top left |

## Any other text: alphabet.json

`STYLE -> brown | cream` is a picture of every drawing (same four panels; `px` is the size of the top panel) and `glyphs`: character -> list of `[x, y, w, h, ox, oy, long]`, the box in pixels and the pen's origin inside it, on the baseline. Take the drawings of a letter in turn so repeats differ. `STYLE -> pairs -> A -> B` is the step from A's origin to B's in 120ths of the cap height, and `A -> " "` the step from A's origin to the first letter of the next word. Turn text to capitals first. Time runs 0 to 1 inside each piped letter, and is 0 for cutouts.

Every letter and figure has two to five drawings; some signs (`! " # ( ) / @ + :`) have one. To keep repeats from showing, step through them (never the same one twice running; start each line at a different one), and turn and move each letter a hair about the middle of its foot, by the amounts she varies in the big lines:

| | chunky | cutouts |
|---|---|---|
| tilt | about 0.8 degrees, 1.6 at most | about 1.2 degrees, 2.4 at most |
| up or down | about .012 of the cap height, .025 at most | about .015, .03 at most |
| size | about 1.5%, 3% at most | about 2%, 4% at most |

Pick them at random from the text itself, so a line looks the same each time it is drawn. Leave full stops and commas unturned.

Boxes overlap their neighbours when set, so draw a line in two passes: multiply all the shades, then lay all the letters.

## Colour

The brown is a bake of its own, not a tint of the cream: chocolate-dark icing shows its gloss as bright streaks and the cream shows soft shading, and one can't be turned into the other. One brown bake serves both icings. On yellow, use the `tint` of "See the cakes" for the shade.

## Adding a line

    web/bake/words.sh chunky "Any text"                  small, brown
    web/bake/words.sh cutouts "Any text" --ink cream     heading, cream

It bakes the picture and updates index.json. New letters go in `web/bake/alphabet.py`.

## Arrivals: arrivals.json

How one letter is put on, so the same baked picture can be laid by hand for any word. 17 KB. Made by `web/bake/arrivals.py`; the same numbers draw the close films in `web/bake/arrive.py`. `web/bake/check/play.py` is a short reference player for the knife-cut one.

All lengths are in **cap heights** (multiply by `cap * u` pixels of the picture, or by the font's cap in css px); y is down the screen. Curves are sampled at `hz` (30) per second, starting when the hand first shows (`t = 0`); read between samples by linear interpolation, hold the last value after the end. Letter `n` uses variant `n % variants.length`, then the next, so neighbours differ.

`cutouts.variants[]` (5): `dur`, `touch` (seconds until the first edge touches), `edge` (degrees: which side touches first, as seen on the page with y up), `twist`, and curves `dx dy` (where the piece is, from its place; it comes from in front, so it starts below), `lift` (height above the icing), `tilt` (slope, rise per run, along `edge`), `squeeze` (cos of the tilt: scale the piece by this along `edge`, about the touching edge), `sink` (0 to 1 over .22 s after the touch: the surface takes the piece; fade in that letter's shade and cover rim at this rate), `shadow` (`dx dy` offset, `blur`, `alpha`: draw the cover blurred and offset beneath the piece, in the dark of the icing, then it shrinks to the contact shadow as `lift` goes to 0), and `presses[]`: `at` (0..1 across, 0..1 up the letter's box), `r`, `k` (curve, 0 to 1; it ends at the share that stays, about .3). A press darkens the shade in a soft dish of radius `r` by `k * .2` and the piece spreads by a hair; the baked shade already has the final faint dent.

`chunky.variants[]` (5): the letter's own time (0..1 inside the letter, from the time map) is turned into seconds by `warp` (25 points, 0..1 → 0..1 of the letter's duration, which is its piped length divided by `speed` in cap heights per second, plus `lift` seconds between strokes). Bead at the nozzle: `head` (`d` distance behind the nozzle in stroke radii, `r` width multiplier, `z` extra height). `first`: the start blob. `tail`: after the last touch of a stroke, `t` seconds, `len` of the pulled-off tail in stroke radii (it sinks back), `lean` along the stroke direction.
