# Intent

What this site is for and how to judge it, drawn from every request so far. Read it before designing anything, and check the result against it before showing it. Newer requests win: when one changes something here, change this file.

## The idea in one line

Charmaine was handed a board the size of the screen and made the website on it by hand, out of the things she makes cakes from.

Her work is the subject. These are showpiece cakes, so well made they look unreal. The site has to look as if the same person made it with the same skill.

## What that means

1. **One piece of work.** The whole screen, on every page, is one continuous thing. Parts grow out of it, are pressed into it, or are piped on it. Nothing is laid on top.
2. **Made by hand.** Every shape has a cause: a thumb, a rolling pin, a cutter, a piping bag, a knife. If no tool or hand would leave that shape, it goes.
3. **Text is icing.** Letters are piped and draped: they rest on whatever is under them, bend over it and sink in a little. They are also sharp and easy to read.
4. **It is an interface first.** Buttons, fields, menus and steps are designed as cake work from the start, and it is always plain what to do next. Clean beats clever.
5. **The cakes are the stars.** They are separate, solid, three-dimensional things that turn, and they look like real cakes. Everything round them is quieter than they are.
6. **Only her cakes.** Each one is a rendering checked against a photo of a cake she made. No invented cakes, prices, reviews or facts.
7. **Movement comes from making.** Spreading, cutting, piping, pressing, turning. It is smooth and it starts somewhere sensible. Loading is icing being spread across the screen, then the words being piped.
8. **Equal care everywhere.** The last page and the smallest button get the same attention as the top of the home page.
9. **Gallery and ordering.** It markets custom cakes and takes orders: what is wanted, when, for how many, with pictures to show it. Orders are kept on a page of their own and a copy is emailed.

10. **Shapes come from physics.** Icing, folds, lettering and light are worked out by code that follows how the material behaves. Edges are where the material ends, so nothing needs an outline.

## Where the cakes go

- **Home:** one of her cakes (the tall one with stripes and sugar flowers) stands on a ledge in the icing and is made there.
- **Gallery:** each cake floats clear of the icing, turns, and can be turned by hand. It takes the same light as the page and drops its shadow on it.

## Picked on 24 December

Two complete versions share one site in `web/`: **painted frosting** and **fully fondant**. `web/settings.js` swaps them and every option in them; `web/BUILD.md` says how the parts fit.

- Loading: one dollop (frosting), pressed ball (fondant). Stroke by stroke and the draped sheet stay as options.
- Letters: **cursive in both** (picked 25 December): loose piping on frosting, rolled ropes on fondant. Headings, the name and yellow buttons are written; small labels stay in capitals, which are easier to read small. Chunky piping and knife-cut capitals stay as options. Each kind is seen being made.
- The cake being made: moulded and dressed is liked. More ways are wanted, above all one that looks assembled by hand, then the same for every other cake.
- Changing page: scrape and repaint (frosting), smooth and press (fondant), adjustable.
- Touch: as it is.
- Fondant has the texture of real rolled fondant. No creases in the corners: they looked weird and unreal.
- The icing is laid once per visit. Changing page only reworks the part that changes.
- However much you rub the icing, near the cake or anywhere else, it still looks like icing.

## Asked for after the first full version, 24 December (evening)

These lead over anything older on this page.

- **Everything must look handmade.** Go through the site part by part and ask, of every still and every movement: whose hand, which tool, pushing which way? If there is no answer, it is wrong. This audit is the main job of round two (`docs/round-2/`).
- **Frosting opening:** strips of icing must not appear from nowhere. All of it is smeared by one palette knife, in one believable run of strokes, moved in the 3D scene and not faked in the browser. The finished surface is smoother and looks finished.
- **Fondant opening:** more nuance. It must not look like slime growing outward by itself. It moves only where and when something presses it.
- **Letters:** each is placed or pressed on by hand. They must not just come in.
- **No mirrored edges.** On a screen wider than the film the sides were a flipped copy, and it showed. Every shape of screen gets a real picture to its edges.
- **Cakes:** moulded and dressed is good, but every piece has to look placed by hand. Different cakes are made in different ways: sheet, moulded, stop motion, whichever suits that cake. Choose for each and check that it looks good.
- **Page changes:** smoother. When something is pressed, things look taken away and set down by someone, or moved as if by magic. Nothing just fades, pops or slides like a web page.
- **No explaining text** that nobody needs.
- **Modular:** one set of grounds, openings, letters, buttons and ways of making, in frosting and in fondant, that can be put together and swapped in `web/settings.js`.
- **Phone and computer** both work well and both look designed.

## Asked for on 25 December

- **Buttons a little squarer.** The yellow is patted square, with soft corners. No ovals.
- **Things must look placed by hand.** They looked put there by magic. Nothing arrives finished: a strand is held by its far end and laid down along its length, a strip is laid and pressed flat in places, and every press follows the last at an uneven pace.
- **Ordering** on the site, with example pictures and a time frame, and a copy by email.
- **Trinidad:** being explored. Only things that can be made in sugar, checked to be right, and never a claim about Charmaine that nobody has made.

## Asked for on 26 December

- **The whole sheet is made, for everyone.** The opening starts with the first lump and ends with the ledge, on every phone, tablet and window. A visitor who only sees the ledge being made has missed the point of it.
- **All of it moves, none of it clicks into place.** The opening, the cakes and the buttons are made from start to finish. A tap makes the hands quicker and never jumps to the end. Nothing flashes, and nothing moves once it has been put down.
- **A cake is never shown before it is made.** Press a cake that is new to the visitor and its empty board comes first.
- **Letters go down one at a time, on their own place.** A hand holds the letter just over where it belongs, lowers it, nudges it straight and presses it. Nothing ever flies in from the side or from off the screen, letters or cakes. This has been asked for more than once.
- **Many small movements shape a thing.** A button is a lump pushed out by a dozen presses, each one seen. It never goes from a blob to a finished shape in one step.
- **The kinds of cake are shown by cakes**, not by a row of words.
- **A cake on the front page stands on a ledge made for it.** The tall cake with sugar flowers has its own now: a half-round shelf in the same icing, as deep as its stand, with its shadow on it. Another cake there needs another ledge. No steelpan for now.
- **The mouse gets a hand's answer.** Resting on a cake lifts it and turns it at once. Resting on a button presses it a little.
- **More small movements** in how a button is spread and a cake is built.
- **A small change stays small.** Choosing a day changes that day. The rest of the page is not made again.
- **Nothing touches anything it should not**, at any size, and chosen text looks like part of the cake.
- **One design system** ([DESIGN.md](DESIGN.md)), checked by the tests.

## Questions to ask of every part

- What would she have done here, with her hands and her tools?
- Does she do this in her own photos?
- Take it away. Is anything lost? If not, leave it out.
- Is this a website habit (a card, a frame, a banner, a border) dressed up as cake? Then rethink it.
- Does it compete with the cake next to it?
- Look at it full size, cold. What is the first thing that looks fake? Fix that before showing it.

## Tried and turned down

| What | Why it failed |
|---|---|
| Pictures and text neatly arranged | Any site can do that. It has to be built from the ground up |
| A room, a dollhouse | Scenery round the site. The site itself is the cake work |
| Every page as a tall tiered cake | Too literal. "Made like a cake" is about how it is put together, not its outline |
| Decorative borders, trims, edge patterns | Random, and they look fake |
| Components sitting on a sheet of frosting | Reads as pasted on digitally |
| Text over the surface | Has to be piped into it |
| A knife the visitor has to work out | Nobody knew when to use it |
| Icing appearing in strips, dough that spreads by itself | Looks computer made. Something has to push it |
| Mirroring a picture to fill a wide screen | People see it at once |
| Outlines round things | Icing has no outline. It makes parts look like stickers |
| A mark in the middle of her cakes | Hides whose work it is |
| Sponge cut-outs behind each cake | Busy, looks less handmade, and she never shows cakes that way |

## How she shows her cakes

From the 56 photos: what matters is under the cake, never behind it. About 20 stand on boards decorated to match, with the same colour or pattern carried on. About nine are on stands, five of them white with a ribbon in the cake's colour threaded through the rim. Some sit on plain white scalloped boards. The rooms behind are incidental. No photo has sponge behind a cake.

## How to work

- Decide, build it, look hard at it, and fix it. Bring finished choices with reasons rather than questions.
- Try real alternatives side by side on the real page before settling.
- Say plainly what still falls short.
- Keep going past "it works" to "it looks real".
