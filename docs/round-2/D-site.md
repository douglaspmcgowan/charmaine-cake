# D. The site

Owns how it all fits together. The other three deliver pictures and films; start now with what exists and take theirs in as they land on their branches.

## 1. Audit

Go through every screen and every movement in both versions, at 390x844, 820x1180 and 1440x900: home, all cakes, filters, one cake, previous and next, each step of the order, the summary, errors, Page not found, rubbing, pressing, turning, typing. Record it in `docs/round-2/AUDIT.md`: what it does now, whose hand it could be, verdict, fix. Be harsh. Then work down the list. Every row ends as handmade or is taken out.

## 2. Page changes

Smoother, and each with a cause. Pressing something starts the change from that place:
- **frosting:** one pass of the knife from the pressed place carries the old words and pictures off with it, the icing behind is fresh, and the new ones are laid in the wake;
- **fondant:** words are peeled off or pressed flat into the surface and smoothed away; cakes are lifted and carried off; new ones are set down.
- opening one cake from the list: that same cake is picked up, comes forward and is set down in its new place. Never swap one picture for another.
- previous and next: the cake is carried off to one side while the next is set down from the other.
- what stays the same on both pages does not move.
Under about 700 ms before the new page can be used. Pressing again during a change goes straight on. With reduced motion everything is simply there.

## 3. Openings and wide screens

Take out the mirroring in the `LOAD` shader and in the ground. Until job A delivers wide pictures, crop to fill the window and never flip. Wide screens are a layout of their own: use the space, larger cakes, more in a row, pointer hover that lifts a cake slightly, keyboard focus shown as a pressed dent.

## 4. Modules

One kit, documented in `web/BUILD.md`: grounds, openings, letters, buttons, fields, page changes and ways of making, each with a frosting and a fondant form, a name, and the same small set of calls (still, arrive, leave, press). `web/settings.js` picks the forms; `web/makes.js` (job C) picks the way per cake. A new part needs one file and one line.

## 5. Text

Take out every line that explains what can be seen. What stays: names, occasions, years, the questions of the order, buttons and errors. On a cake's page, at most its name, occasion and year, and up to three things worth looking at.

## 6. It works well

- Smooth on a middling phone: measure frame times with the processor slowed four times; opening usable within 4 s on a slow connection; films stop when out of sight.
- Turning the phone, resizing, the browser bar moving, back and forward, no WebGL2, a film that will not play (low power mode on iPhones refuses video): the page still arrives, by a real picture and a short placing.
- Keep the 150 checks passing and add checks for the wide shapes and for skipping during a change.
- `web/tools/preview.sh DIR` gathers a self-contained copy. Make one that works and say in the pull request how to open it.
