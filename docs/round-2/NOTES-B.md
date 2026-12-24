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
