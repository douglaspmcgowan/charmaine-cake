# Design

The direction, in the words it was asked for, is in [INTENT.md](INTENT.md). This is what was built from it.

## The idea

The whole screen is one piece of cake work. A sheet of icing covers everything; words are made of icing and lie on it, buttons are dabs or rolled pieces pressed into it, fields are hollows in it. The cakes stand on it and drop one shadow, from the same light, at the upper left.

## Two looks

| | Fondant, the one that opens | Frosting, `?made=frosting` |
|---|---|---|
| Ground | rolled sheet, soft folds and dents | swept with a palette knife |
| Words | cut out with a knife, laid on, pressed at the edges | piped in one stroke per line of a letter |
| Buttons | a ball pressed flat by hand | a scrape of the knife |
| Opening | a ball of fondant is pressed outwards | a dollop is spread |
| New page | the sheet is smoothed and the new words are pressed on | the knife scrapes it clean and it is repainted |

`web/settings.js` holds the picks and the other options.

## Rules

| Subject | Rule |
|---|---|
| Colour | Pink icing, chocolate words, lemon for the one thing to do next and for what is chosen, cream for the name on the home page only. The colours of the plain page are the variables at the top of `web/style.css` |
| Words | One hand-cut alphabet. Headings are nouns, buttons are verbs. Nothing explains what can be seen |
| Layout | Cakes are set down a little out of line, never in a strict grid. A phone gets one column of attention, a computer a layout of its own |
| Motion | Things move because they are being made: laid, pressed, piped, scraped, turned. Nothing fades or slides in |
| Touch | Icing gives under a finger and keeps the mark for a while |
| Pictures | Only renderings of cakes she really made, never cut or cropped, on nothing but the icing |

## Never

Outlines, borders, trims, piped edges, patterns, layers of sponge behind things, rooms, hands or tools, boxes round pictures, mirrored edges.

## Sizes

Every letter and every space on an inner page is one of these, set at the top of `web/style.css`. They grow with the window (1.2 times from 1100 px, 1.45 from 1500, 1.8 from 2000, and less in a low window). The home page is measured in the size of its scene instead.

| Letters | Size | For |
|---|---|---|
| `title` | 38px to 64px, with the width | the heading of a page |
| `name` | 31px to 54px, with the width | the name of a cake |
| `count` | 56px | the number of people |
| `press` | 25px | buttons, and headings inside a text |
| `lead` | 21px | what is typed or answered |
| `text` | 18px | text, links, days, questions |
| `small` | 16px | labels, notes, choices |

| Space | Size | Between |
|---|---|---|
| `s1` | 4px | a cake and its label, days |
| `s2` | 8px | things that belong together, such as a mistake and its field |
| `s3` | 14px | answers in a list, a question and its field |
| `s4` | 24px | one group and the next |
| `s5` | 38px | rows of cakes, parts of a text |
| `s6` | 60px | columns, and the last links |
| `hit` | 48px | the least height of a thing to press |

Under a heading there is always .26 of its own size, so that the tails of its letters stay clear.

## Movement

Everything arrives by the same steps: the ground, then the words of a heading, then buttons and cakes in reading order. Seconds, in `web/js/pace.js`:

| Pace | Takes | What is seen |
|---|---|---|
| `button` | 1.8 frosting, 2.8 fondant | frosting: a dab, then six short strokes of the knife, each running into the one before. Fondant: a lump is lowered on and pushed out by fourteen finger presses, to one side and the other, then the corners, then along the edge. Each press moves the outline where it lands and leaves a dent, and the last ones smooth the dents. A small one takes a share of the time. One no longer wanted is gathered up the same way |
| `brisk` | 0.62 of that | a button on a page that was turned to |
| `label` | 1.55 frosting, 2.35 fondant | its words go on once there is something to put them on |
| `page` | 3 frosting, 3.8 fondant at most | one letter at a time, never more than half a letter away from its own place: held just over it, lowered, one edge touches, laid down, nudged straight twice, pressed at the top, the middle and the foot |
| `next` | 0.13 | cakes are set down one after another: held over the place, lowered, aimed, let down. Taken away, they are lifted straight up. Nothing comes in or goes out over an edge of the screen |
| `opening` | 4 | the icing on the front page is made, from the first lump to the ledge |
| `board` | 0.78 | a cake that is made as you watch, on its own page and on the front page: its board is set down empty, and the cake is built on it |
| `rest` | 0.11 | a cake under the mouse is lifted a little and turned, push after push |
| `small` | 1 | a change inside a page lays only what is new. What was there stays |
| `hurry` | 4 times | a tap on the opening makes the hands quicker. Nothing is jumped over |

One thing never replaces another between two frames. A film ends on the picture it hands over to, a resting picture is a view of the turning cake, and shadows are drawn by the same rule in both.

## Parts

All in `web/js/parts.js`, shown in every state at `#/parts`. [MAP.md](MAP.md) lists which page uses which.

| Part | States |
|---|---|
| Button | resting, pressed (sinks), reached by keyboard (a groove round it) |
| Link | resting, reached by keyboard, off |
| Less and more | resting, pressed |
| Menu | resting, where you are (pressed in) |
| Kind of cake | a cake of that kind over its name; chosen: the name on lemon. All of them: three cakes together |
| Occasion, Day | resting, chosen (lemon), day past |
| Field, Long field | empty, filled, being typed in (deeper, with a mark of icing at the caret) |
| Chosen text | on a strip of lemon, one to a row |
| Words | text |
| Large words | headings, in the hand written letters |
| Name of the site | cream, on the home page only |
| Pictures and keys | asked for by a button of the site, never by the browser's own control |
| Mistake | one, or several that lead to their fields |
| Cake | standing, picked up, being turned, being made |

## Checks

`npm test` fails when a page makes its own control, when a colour, a size or a space is outside the lists above, when a rule in the style sheet belongs to nothing, when this page and the code disagree, and when any two things touch on any page at six window sizes. `npm run test:faults` breaks each of these on purpose to see that it is noticed.
