# Round two: make every part look handmade

Four jobs, all on one machine and one branch. Read this page, `docs/INTENT.md` (all of it, the evening section above all), `web/BUILD.md`, `web/README.md`, then your own job.

| Job | Owns |
|---|---|
| `A-surfaces.md` | `kitchen/ground/`, `web/assets/ground/`, `web/assets/load/` |
| `B-letters.md` | `web/bake/{words,alphabet,films}.py`, `web/bake/words.sh`, `web/assets/words/`, new `web/assets/parts/` |
| `C-cakes.md` | `web/bake/make*`, `web/bake/film-tools/`, `web/assets/make/`, `web/makes.js` |
| `D-site.md` | everything else in `web/` |

Everyone works in the same checkout, on `claude/peaceful-cerf-1muq9w`. Change only what your job owns. Commit only your own files, by path (`git commit -m "..." -- PATHS`), never `git add -A`, never stash, reset or switch branch. Pull with a merge if a push is refused. Ask another job for something by writing it in your own `docs/round-2/NOTES-<letter>.md`.

## What Douglas said about the last version

- "some of it still looks a little computer generated, where like these random strips of frosting appear randomly"
- "smooth the frosting out a little bit more, just so it looks a little bit more finished, and make sure you make it look like it was all smeared by a knife, which you should probably just have that happen in Blender"
- on the fondant: "add a little bit more nuance to make it look handmade instead of some like weird oobleck thing that's expanding"
- "try to have the letters like hand placed or hand pressed or something ... right now the letters just come in"
- "with the press ball, you can see that it's mirrored, so you can see the sides coming out"
- "every single thing in here, every part of the site should look handmade. That's what you have to look for"
- "the molded and dress is cool, but again, make sure it looks like everything's being hand placed there, so just audit that"
- "some of the cakes maybe are better for sheets, some of them are better to be hand pressed, some of them are better for stop motion"
- "every single transition should look like in some way that either it's made of magic or like as you press something, someone's hand is like removing these and putting them in there"
- "pointless explanatory text we don't need"
- "be super detailed and be very, very, like, critical and detail oriented"
- "build this into a modular thing"; "make sure it also works like on a computer and mobile phone"

## What makes a movement look handmade

1. **One worker.** One tool or one pair of hands at a time. Between two actions there is time to lift and move to the next place.
2. **Contact first.** Nothing moves before it is touched, and it stops when it is let go. The material piles up ahead of the tool, drags behind it and springs back a little.
3. **Hand timing.** Quick approach, slow contact, a small settle. No two repeats have the same length, angle or pressure. No straight-line, constant-speed moves.
4. **It came from somewhere.** A new piece enters the way a hand would bring it: lowered from just above and in front, a little tilted, held by a sensible place. Nothing hangs from the sky, grows out of the surface, or fades in.
5. **It leaves evidence.** The final still carries the marks of how it was made: knife ridges, a lifted end, a thumb dent, a cut edge, a seam.
6. Hands and tools are **not shown** (an older request). Their effect is.

## How to check, every time

- Draw a cheap version of the whole movement first (every third frame, small). Do not draw full size until the movement passes.
- Look at a strip of **every** frame, then at single frames full size, cold. Write down the first thing that looks computer made. Fix it. Repeat until a fresh look finds nothing worth fixing.
- Get a cold opinion as well: make a folder with only your picture in it and run `agy -p "Look at NAME.png ... what looks computer made rather than handmade? Do not change files." --model gemini-4-hydrogen-medium --mode auto --output-format json` there. It is one opinion, sometimes wrong; look for yourself.
- Name what still falls short in `NOTES-<letter>.md`. Never call something finished because it runs.
- Put the last frame of a film next to the live page it goes into, at 390x844, 820x1180 and 1440x900.

## Machine

`bash kitchen/setup.sh` gets Blender for Python and the fonts and puts them where every script looks. Then `experiments/slot CMD` runs heavy steps, one core each, two minutes at most, three at a time; long jobs save as they go and are run again until done. Do not start helpers. Drawing time is shared with the other jobs, so draw small first and full size once.

## Rules

- The repository is public. No personal details, no keys, no names beyond Charmaine's. Never print environment variables or full process command lines.
- Only cakes she made. Do not open or use photos 043 and 050. Invent no prices, reviews or facts.
- Text on the site: headings name the thing, buttons are verbs, nothing that explains itself.
- Commit small. Leave the site working after every push: `node web/test/site.mjs` passes.
