// pace.js: how long the hands take, in seconds, in one place. docs/DESIGN.md says what each is for, and web/test/parts.mjs checks that the two agree. SPEED in settings.js makes a whole kind of movement quicker or slower.
export const PACE = {
  button: { frosting: 1.8, fondant: 2.8 },        // a wide button is spread in six strokes, or pressed out in fourteen; a small one takes a share of it
  label: { frosting: 1.55, fondant: 2.35 },       // then its words are put on it
  page: { frosting: 3, fondant: 3.8 },            // all the words that come on the screen at once: more of them are laid faster, not longer
  small: 1,                                       // what changed inside a page, such as another month
  next: .13,                                      // from one cake to the next
  rest: .11,                                      // the mouse rests on a cake this long before it is turned
  opening: 4,                                     // the icing is made, from the first lump to the ledge
  board: .78,                                     // an empty board stands before the cake is built on it
  hurry: 4,                                       // times faster, after a tap on the opening
  brisk: .62,                                     // share of a button's time on a page that was turned to: the hands are warm by then
}
export const share = b => Math.min(1, Math.max(.4, .25 + b.w / 300)) * (b.brisk ? PACE.brisk : 1)       // a day of the month is less work than the button on the front page
