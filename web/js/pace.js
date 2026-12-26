// pace.js: how long the hands take, in seconds, in one place. docs/DESIGN.md says what each is for, and web/test/parts.mjs checks that the two agree. SPEED in settings.js makes a whole kind of movement quicker or slower.
export const PACE = {
  button: { frosting: .85, fondant: 1.15 },       // a button is spread or pressed out
  label: { frosting: .62, fondant: .95 },         // then its words are put on it
  page: { frosting: 3, fondant: 3.8 },            // all the words that come on the screen at once: more of them are laid faster, not longer
  small: 1,                                       // what changed inside a page, such as another month
  next: .13,                                      // from one cake to the next
  rest: .11,                                      // the mouse rests on a cake this long before it is turned
  board: .78,                                     // an empty board stands before the cake is built on it
  hurry: 4,                                       // times faster, after a tap on the opening
}
