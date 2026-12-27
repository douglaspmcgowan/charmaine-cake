# Spec

What the site has to do. The last column is the check that covers it: `site` is `web/test/site.mjs`, `live a` to `live f` are the parts of `web/test/live.mjs`, `parts` is `web/test/parts.mjs`. `npm test` runs them all.

## Flows

| | A visitor can | Check |
|---|---|---|
| F1 | open the site, see the cake put together, and go to the cakes; one tap makes the hands four times as quick, and nothing is jumped over | site |
| F2 | see all the cakes or those for one occasion, with how many there are | site, live b |
| F3 | open a cake, turn it round by hand or with the arrow keys, and go to the next one without returning to the list | site, live b |
| F4 | start an order from a cake, which fills in the occasion; one already chosen by hand is kept | live b |
| F5 | answer the order one question at a time, by touch or keyboard alone | site |
| F6 | see every answer on one page, change any of them and come back to it | live b |
| F7 | send the order with up to four example pictures, and see its number and answers once it is sent; or copy or share it | site, live b, live f |

| | Whoever has the key can | Check |
|---|---|---|
| F8 | open `/orders`, read every order with its pictures, newest first | live f |
| F9 | mark an order answered or new again, email it again, delete it after a second yes, and sign out | live f |

## Rules

| | Always true | Check |
|---|---|---|
| R1 | Every page has its own address and title, opens directly, and going back returns to the same place on the page | live a, live b |
| R2 | A wrong address answers 404 with a way on | live a |
| R3 | What was typed is still there after a reload | live b |
| R4 | A missing answer is named next to the form in one sentence; with several, each leads to its field | live b |
| R5 | Everything works with the keyboard, and the icing shows where it is | site |
| R6 | No accessibility faults under WCAG 2.2 AA, iced and plain | live c |
| R7 | Nothing is cut off from 320 to 1440 pixels wide, when a phone is turned, or with wider letter and line spacing | site, live c |
| R8 | Nothing to press is smaller than 44 pixels | site |
| R9 | With reduced motion everything is there at once | site |
| R10 | Without WebGL2, without scripts or when something breaks, the same pages are readable and usable. An order needs scripts, and says so | site, live d |
| R11 | A fault is reported with the page and the release, never with what the visitor typed | live d |
| R12 | Answers are not in any address and leave the browser only by the visitor's own hand | live b |
| R13 | Start again can be undone until something new is answered or the page is closed or loaded again | live b |
| R15 | An order is kept before it is emailed, so a failed email never loses one. Sent twice, it is there once | live f, parts |
| R16 | No order or picture is given to anyone without the key, and pictures lose the place and time inside them | live f |
| R17 | A flood of orders is stopped | live f |
| R14 | Every control comes from `web/js/parts.js`, and every part is shown at `#/parts` of the working copy, which is not in the built site | parts |
| R15 | Both looks, fondant and frosting, do all of the above | site |
| R18 | A cake that is new to the visitor is built on its empty board, and no picture of it finished shows before that | site |
| R19 | A change inside a page, such as another day, lays only what changed | site |
| R20 | No two things touch on any page, at six window sizes, and every step shows its button without scrolling from 1280 by 800 up | site, live |
| R21 | Sizes, spaces and paces come from the lists in `docs/DESIGN.md`, which match the code | parts |
| R22 | The icing keeps its colour wherever the page is scrolled | site |
| R23 | On the front page the whole sheet of icing is made from the first lump, in a window of any size, and nothing of it happens before it can be seen. A phone that plays no film gets the finished page within seconds, and so does one turned while the sheet is being made | site, iphone |
| R24 | A release has a new name when anything that goes out has changed, so a release is never taken for live while the old one still is | site |
