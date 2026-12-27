# Notes from job B (letters and small parts)

## For job D, now

- **Arrivals format is settled:** `web/assets/words/arrivals.json`, described at the end of `web/assets/words/README.md` ("Arrivals"). It works with the existing word pictures and `index.json` (`pieces` for knife-cut, the time map for piped lines). Nothing in the word pictures changes.
- A knife-cut letter is brought from in front (it starts below its place and above the icing), touches with one edge, is laid, and a fingertip presses it once or twice. Draw it as a quad of its `pieces` box **with margin** (the hand-over offset is about one cap height); cast its shadow from its own cover, offset and blurred by the `shadow` curve. `web/bake/check/play.py` does it in numpy (its clipping to the box is its own shortcoming, not the format's).
- Headings: lay letters one at a time with uneven gaps (.15 to .35 s apart, a longer gap after a space); small words: whole strip at once, or three letters at a time.
- Pieces for other words come from `alphabet.json`; pieces there have time 0, so start each from its own place in the line.
- Films of one letter being put on (for judging, and usable as opening footage): `web/assets/preview/arrive-cutouts.mp4`, `arrive-chunky.mp4` once they exist.
- Parts (`web/assets/parts/index.json`) are not made yet; see below.

## Honest state

See the bottom of this file, updated at each push.

## State at the first push (end of this session)

Made: one-letter arrival films in both chosen styles (`web/assets/preview/arrive-cutouts.mp4`, `arrive-chunky.mp4`; 300x336, 20 fps), `arrivals.json` (5 variants each), `web/bake/arrive.py` (draws the films), `web/bake/check/play.py` (reference player), `web/bake/check/strip.py`.

Not made: the large home name re-timed with the new arrival, small parts (`web/assets/parts/`), ropes and loose, letters bending over ridges, neighbours shading each other, flatter crisper small knife-cut letters. The drawing machine was shared and each frame waited for a free core, so these were not reached.

Still looks computer made:
- Knife-cut: the fingertip press is a soft dish; at page size it is barely seen, and mid-press it can read as a grey smudge. The piece is a rigid plane with no flex, and it is the same letter shape throughout (the film is of an R).
- The arrival curves (shadow offset, blur, alpha) come from the lamp positions, not fitted to renders; the reference player shows the idea but its shadow is plain.
- Piping: the tail is a small cone that shrinks; it does not flop over. The start blob appears at once.
- Both films are a single letter on plain icing, filmed straight down; tilt is only seen in shading and shadow.
