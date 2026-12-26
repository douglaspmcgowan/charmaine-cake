# The surfaces and the opening films

Each surface is one `.json` (the page by `kitchen/ground/page.py`, the yellow of the home page by `home.py`, the home page itself with its ledge and the shadow on it by `ledge.py tall KIND draw`, then `pack`. Run `ledge.py` last: `home.py pack` writes the same file with an older shadow; layout in `kitchen/ground/bins.py`). One unit is 100 css px at scale 1.

| file | size in units | where the cake stands | the yellow |
|---|---|---|---|
| `KIND-home.json` | 3.9 x 8.44 | (0, -1.40) | middle (0, -3.15) |
| `KIND-home-wide.json` | 13.4 x 5.6 | (2.0, -1.20) | middle (-2.0, -1.55), about 2.7 x .72 |
| `KIND-page.json` | a tile that repeats | none | none |

Places are measured from the middle of the picture, up is plus. The wide picture is shown so that its height fills the window; a window narrower than 2.4 to 1 sees the middle of it.

| film | picture | frames | what happens |
|---|---|---|---|
| `load/dollop.mp4` | 468 x 1012 | 12 a second | icing piped, spread and smoothed by one palette knife, then the ledge |
| `load/dollop-wide.mp4` | 1284 x 536 | 12 a second | the same on the wide board |
| `load/ball.mp4` | 468 x 1012 | 12 a second | a lump of fondant heeled out and rolled, and the ledge for the cake pressed on |
| `load/ball-wide.mp4` | 1284 x 536 | 12 a second | the same on the wide board |

The last frame of a film is the empty surface itself, so the page can take over without a jump. The number of frames differs between films: read the length from the film.
