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

## Parts

All in `web/js/parts.js`, shown in every state at `#/parts`. [MAP.md](MAP.md) lists which page uses which.

| Part | States |
|---|---|
| Button | resting, pressed (sinks), reached by keyboard (a groove round it) |
| Link | resting, reached by keyboard, off |
| Menu | resting, where you are (pressed in) |
| Choice, occasion, day | resting, chosen (lemon), day past |
| Field, long field | empty, filled, being typed in (deeper, with a mark of icing at the caret) |
| Mistake | one, or several that lead to their fields |
| Cake | standing, picked up, being turned, being made |
