// settings.js: every choice that can be swapped, in one place. Change a word here and the site changes.
// For a quick look without editing anything, add it to the address: ?made=fondant&letters=cutouts&load=drape&cake=none&turn=smooth
export const MADE = 'fondant'                      // which version opens: 'frosting' or 'fondant'
export const LOOKS = {
  frosting: { load: 'dollop', letters: 'loose', cake: 'made', turn: 'scrape' },
  fondant: { load: 'ball', letters: 'ropes', cake: 'made', turn: 'smooth' },
}
export const OPTIONS = {                           // what each of those can be set to
  frosting: { load: ['dollop', 'strokes', 'none'], letters: ['loose', 'chunky'], turn: ['scrape', 'none'] },
  fondant: { load: ['ball', 'drape', 'none'], letters: ['ropes', 'cutouts'], turn: ['smooth', 'none'] },
  cake: ['made', 'none'],                          // each cake shown being made, in its own way (makes.js), or simply there
}
export const FRONT = '036s'                        // the cake on the front page. The s is the same cake without its white board (web/tools/seat.py), sitting straight on the ledge in the icing, which was shaped for this one
export const SPEED = { load: 1, letters: 1, cake: 1, turn: 1 }     // 2 is twice as fast
export const TOUCH = true                          // the icing gives when it is rubbed
// Where orders go. Fill in one or both and the summary of an order gets a button for it, and every page a way to write to her. Empty: visitors copy or share the order themselves
export const ORDER = { email: 'douglas@pyrgos.ai', phone: '' }
