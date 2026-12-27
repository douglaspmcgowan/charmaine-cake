# Audit of the site, before the page changes

Taken from real screenshots in both looks (frosting, fondant) at 390x844, 820x1180 and 1440x900, every route, plus strips of each page change stepped frame by frame. "Whose hand" asks: could a person with a knife, a palette knife and fondant have done this? Every row ends as handmade (kept or fixed) or is taken out.

| Part | What it did | Whose hand | Verdict | Fix, and where it stands |
|---|---|---|---|---|
| Home, phone | Hill picture with loading film behind; on a tall or short window the sides were folded over (mirrored) | nobody's; icing does not reflect | taken out | no flips: the picture is cropped to fill or melts into the page icing. Check in `site.mjs` finds no `mod` or fold in the shaders |
| Home, tablet and wide | Content a narrow column with tiny type and four cakes, mirrored icing beside it | a phone page on a big screen | rebuilt | own wide layout: larger type scale, five and six cakes across, larger home |
| Cake list | Cakes sat down in rows as flat pictures | fine as still life | kept | hover lifts a cake a little on wide screens |
| Filters | Whole page re-piped, even the title and the menu | one hand does not redo the heading | fixed | the menu and a heading that is the same stay still; only the choices and cakes change |
| One cake | A paragraph about the picture, a note that it is a rendering | a label nobody would write on a cake | taken out | name, occasion, year and up to three things worth looking at |
| Previous and next | Cakes slid away by themselves | nothing pushed them | fixed | the old cake is pushed or carried off to one side while the next is set down from the other |
| Opening a cake from the list | Pictures swapped | a stage change, not a hand | fixed | the same cake is picked up, comes forward and is set down in its new place |
| Order steps 1 to 6 | A line on every step explaining what the step is, "Order, 2 of 6", empty page below | a form, not a counter | taken out | the order's questions, buttons and errors only |
| Summary | "Nothing has been sent" and an explanation | a notice, not a cake maker | taken out | a Copy button and the summary |
| Errors | Said in the same type as everything else | fine | kept | |
| Page not found | Heading and a button | fine | kept | |
| Frosting page change | The knife ran from the left edge every time whatever was pressed, all words re-piped | a knife starts where the hand is | fixed | the knife starts at the side the finger was on and leads at its height, carries the cakes off ahead of it, the new words are laid in its wake |
| Fondant page change | Smears of palms with nothing carried | the palm presses what is there | fixed | palms press out from the finger, words are pressed flat and smoothed away, cakes are lifted and carried to the edges, new ones set down |
| Rubbing, pressing | The icing gives under the finger | | kept | |
| Turning, resize | Window turned or resized left bands unpainted or crops | | fixed | the icing follows; checked at six sizes in `site.mjs` |
| Typing | The fields are dents in the icing | a bowl pressed into it | kept | |
| Loading | A film, the drawn opening as fallback | | kept | the film is only used where the home picture fills the window; a film that will not play still ends with the cake in place |

## Second pass, 24 December (night)

Played in the real preview page, both looks, phone and computer size.

- Fixed: knife-cut letters faded in and got no real press. Each is now brought in close, laid on one edge, then pushed down by two fingertips that leave a faint dent. Long headings and small text are laid a word at a time.
- Fixed: the fondant button swelled out of a dot. It is a roll brought in from the front edge, laid down and pressed flat in three places.
- Fixed: new cakes appeared in the air. They are carried in over the nearest edge, held over their place and lowered, with no rebound.
- Fixed: a phone that refuses to play films skipped them. Their pictures are stepped through instead.

## Third pass, 25 December

- Added: the two openings that were missing. Frosting laid stroke by stroke with a wide blade (`?made=frosting&load=strokes`), and a sheet of fondant laid over, its folds pressed out and the last crease rubbed away (`?load=drape`).
- Fixed: a flat pink and then grey screen before an opening chosen in the address.
- Added: cakes turn all the way round, with their real backs. Each is looked at from eight sides before it goes in.
- Fixed: turned cakes had a dark, ragged rim.
- All 54 cakes now turn.
- Fixed: the S on the head of the crib (051) was backwards, in its picture, its film and its turning views.
- Fixed: in five films (003, 017, 039, 051, 053) a large part stayed white until the last picture and then changed colour at once. Everything that shares a paint is now brushed. `web/bake/film-tools/lastjump.py` finds any film that does this.
- Fixed: typing in the order before the icing had come was lost.
- Fixed: on a very small phone without icing the name touched the edge and a button could not wrap.

## First-time visitor, 25 December

A tester with no knowledge of the site or its code tried five tasks at phone size, in fondant.

| Task | Result | What was in the way | Now |
|---|---|---|---|
| Find a wedding cake | done, slowly | it was under Others | every occasion she posted has its own choice |
| See a cake from behind | thought it had failed | the wedding cake looks the same from every side | measured with real touches: two swipes turned it to 253 and then 177 degrees. Nothing changed |
| Order for 40 people, change it, copy it | done | the copy button was below the first screen | it is on the first screen at 390x844 |
| Go back to the list, open another cake | done | the menu is at the top, out of reach of a thumb | left as it is: Previous, the count and Next are at the bottom of a cake |
| Leave a needed field empty | done | both messages were under the second field and the first broke over two lines | each is under its own field, and the first empty field is gone to |

It also thought a reload lost the answers. It does not (`live b`); a new private window does.

- Fixed: the shadow of a cake held high was cut off in a straight line.
- Fixed, found by a second reader of the code: for a returning visitor an older saved name won over what they had just typed, and typing in one field cleared the message under the other.
- Fixed: a page opened from a scrolled list was finished a tenth of a second late.

## What still looks computer made

- Letters soften into view over the first few hundredths of a second.
- The order pages are quiet: the chosen cake, words, dents and one button. On a small phone the cake is left out of the longer ones.
- Not tried on a real phone (Firefox is left out on purpose). Safari was tried in the iPhone simulator (last section).

## Pictures

Contact sheets, frosting and fondant at each size: `a-frosting-390.png`, `a-frosting-820.png`, `a-frosting-1440.png` and the same for `fondant` (scratch folder of this job; they predate the text cuts, so they still show the lines that were removed).

## Second visitor, 25 December: computer size, keyboard, frosting

The tester ran on a machine with no graphics chip and could not finish, which was the finding. The builder then did the rest.

| Found | Cause | Now |
|---|---|---|
| A page change stayed half drawn for more than two minutes on a machine without a graphics chip | A thing in motion asked for the next frame in the middle of a frame, which reset the clock: every frame counted as a sixtieth of a second, however long it took. The step that draws fewer pixels on a slow device never began. By the same fault, movement would have run at double speed on a screen that draws 120 times a second | The clock keeps real time. Three to eight seconds on that machine. A device that takes over a quarter of a second for each of five frames in a row is shown pages without the movement (`web/js/calm.js`) |
| Continue was below the screen on the first step of the order at 1440x900 | Cakes as large as the columns | The cakes follow the height of the screen |
| After scrolling down the first step, the next opened with its heading out of sight | A step kept the place of the one before | It keeps it only while the heading is in view |

An order from a cake, by keyboard alone at 1440x900 in frosting: a March date, 40 people, a name and an email, two fields left empty and recovered from, then Change people from the summary. Focus was in view at each stop that was looked at.

## Held-back tests, 25 December

Thirty-three tests written from the spec by a tester that had not seen the code or the checks. Each fault below now has a check in `npm test`; most were written first and seen to fail.

| Found | Now |
|---|---|
| A word longer than the page ran off the side of the summary and took the Change links with it | It is broken where the line ends, in icing and without |
| "Make one like this" ran 11 pixels off a phone 320 wide | The letters shrink to fit |
| An order begun from a second cake kept the occasion of the first | It takes the new cake's, unless the visitor chose one by hand |
| Without scripts the order form could not be used and did not say so | It says that ordering needs JavaScript |
| Undo start again stayed on the page after a new answer, and did nothing | It goes |
| The idea box cut a long text at 600 letters without a word | It holds 1500 |
| The angle of a cake turned by keys was read out before it had moved, when its pictures came late | It is told once the cake is at rest |
| A cake being turned by the arrow keys could swing back once | The look round it makes by itself stops when a key is pressed |

Seen while repairing these: without scripts the first cakes of the list were drawn twice, one far too large, the home page had no cake, and the page was cream. All three are fixed.

Not a fault: Undo after Start again ends when the page is loaded again. The answers are really gone then, and the spec now says so.

Run again on the repaired site, 30 of the 33 pass. The other three are not faults of the site: one asks for an order without scripts, which the spec now rules out; one counts the cakes of an occasion before the new page has come (counted by hand, all 32 are there); one does not expect the look in the address after a link.

The check that movement keeps real time failed on GitHub, which draws slowly. The clock was right and the check was not: it looked one frame late and lost the last frame. It now compares every frame with the time since the one before, and still fails when the old fault is put back.

## A reader of the repairs, 25 December

A reader without edit tools read the repairs above against the spec. What it found was first made to fail in `npm test`, then repaired:

| Found | Now |
|---|---|
| After a drag the angle was read out .7 s later, while the cake still coasted: 232 degrees told, 270 at rest | Told once, at rest, for keys and drags alike |
| An occasion pressed by hand was lost to the next cake when it agreed with the first one, and one that came from a cake stayed after that cake was removed | The order remembers whether the occasion was picked by hand |
| The Home key did not stop the cake's own look round | It does |
| A slow device could go to and fro between moving and still | It gets its movement back once at most |
| The length of the leap given to a crawling device was not checked | It is, with a clock of the check's own |
| Without scripts or without the icing a cake was announced as something to turn, and did not turn | It is announced as a picture there |
| A box squeezed to no width could break its words into single letters | Its words stay whole |
| When a device dropped the drawing, every press after it raised an error and the keyboard lost its place, and during the opening the opening itself failed | None of this happens |
| A cake whose pictures from round it did not come was still said to turn | It is said to be a picture |
| The planted faults did not cover the new rules, and a check that could not run at all counted as noticing one | Twelve more faults, 28 in all; a check that cannot run counts as a miss |

The spec was changed twice today to say what the site does, not the other way round: an order needs scripts (R10), and Undo ends when the page is loaded again (R13). Douglas has not yet been asked about either.

## The whole site read for faults, 25 December

A reader went through all the code for faults a visitor could meet. Each was seen to fail in a check (`live e`, `parts`) and then repaired:

| Found | Now |
|---|---|
| The home page stayed blank when the list of films did not load, or anything in the opening failed | The page is shown, plain if need be |
| Phone numbers with long dashes, slashes, an extension or a word beside them were refused | Seven digits or an email are enough, however written |
| The second tap of a double tap pressed whatever the new page had there | It does nothing |
| Loading the page again, or coming back from another site, opened the top | It opens where it was left |
| A long report of nonsense held the place problems are told for 20 seconds, and other sites could write there | It is cut first, and other sites are refused |
| A cake picture that did not come was asked for at every move of the page | It is asked for again after four seconds |
| Each new accent or sign typed stopped the page while the letters were drawn again, and a long text in another script could need a sheet too big for a phone | One drawing covers them, with a limit |
| The keyboard lost its place when there was no earlier month, and Alt with an arrow did not go back | Both work |
| Two windows of the site overwrote each other's answers; strange saved answers broke the order | Neither happens |
| `?made=constructor` stopped the site; an address with more after a cake opened that cake | The first is ignored, the second is not found |

Looking at the repaired page showed one more: letters with accents were heavier than the rest and cut off at the top. Each is now the letter made by hand with its accent laid on it.

When a browser refuses to save, an order is kept only until the page is closed, and the site does not say so.

## Safari on an iPhone, 25 December

`web/test/iphone.mjs` drives the live site in the simulator's own Safari (iPhone 16, iOS 26.2) on a Mac that GitHub lends (`.github/workflows/iphone.yml`). It touches the glass and types on the phone's keyboard, from the home page to the summary of a sample order, in both looks, and keeps pictures and a film.

- Found and repaired: when the keyboard opened, what was drawn moved twice as far as the page, so the box being typed in was hidden above the screen. Safari takes a fixed drawing along with the page then, and the code moved it as well. It is now placed by where it is. `live e` moves the drawing the same way, and `faults` breaks the repair.
- Not the site: the first tap or two after Safari starts in the simulator arrive as a touch without a click, on any version of the page. The run taps until one is heard and says how many it took.
- The simulator has no phone's graphics chip, so it says nothing of speed, sound or feel on a real phone.

The films, read frame by frame, showed three more faults in how one page becomes the next. All are repaired, and the first and last are now checks in `site` and faults in `faults`.

- Leaving a scrolled page, the new menu appeared at once on top of the old page. It now comes behind the tool like everything else.
- The knife's shadow ended in a straight line where the scraped part began.
- A page left in the very moment it was scrolled could be carried off with a dent from its top showing at its foot.

A second look at the same frames and at the order pages:

- The knife cut words and the button like scissors where a stroke began or passed beside them. It now draws the old icing out from where it is put down, and drags what lies along its edge.
- On a phone the chosen cake was missing from Idea and Contact. It now stands above both (`live d`, `faults`).
- On a laptop the first step's button was below the screen. The seven cakes stand in one row there (`live d`, `faults`).

## Orders and script lettering, 25 December

- A sample order was placed on the live site as a visitor would, with a picture, read at `/orders` with the key, and deleted (`web/test/walk.mjs`). The store was empty afterwards.
- Found and repaired on the way: the browser kept customers' pictures for ten minutes, also after an order was deleted or whoever read it had signed out. It now keeps none (`live f`, `faults`).
- Copies by email are written and tested as far as the mail service. The service has no key yet, so none have been sent.
- Safari in the iPhone simulator, on the live site, both looks: 67 of 67.
- The page after sending now gives a number and repeats the answers, and whoever reads the order sees the same number.
- Orders can be saved to a folder and put back (`web/tools/orders.mjs`). On the live store a sample with a picture was sent, saved, deleted and put back, and came back the same.
- 49 planted faults, each noticed when last run. Two had gone stale, because the lines they break had been rewritten; they were brought up to date and run again.
- `experiments/trinidad/mock.py` draws two ideas for a Trinidad theme: a chaconia in sugar on the home page, and the occasions as the notes of a steelpan. Neither is on the site.
