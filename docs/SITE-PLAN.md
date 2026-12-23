# Site plan

A cake gallery for Charmaine where the whole site looks like cake.
Working title: **Charmaine Cake** (from the repository name; confirm).

## Direction (from the client)

This markets very fancy custom cakes, the kind so perfect they look fake. It must be
a custom experience built from the ground up, not a nice arrangement of pictures and
text. It launches as a gallery and later becomes a full ordering business.

## What her work actually is

Source: a screen recording of the `cee_crafty_cakes` Instagram feed, 56 cakes, September 2013
to September 2015 (`media-inbox/SUMMARY.md`). About 21 of them are objects made of cake: a
gramophone, a stiletto, a crown on a pillow, a carousel, a briefcase of cash, a hat, a crib.
Her signature is "that can't be cake". The site should be built on that, not on generic
piped or floral cakes. The captions call the business "Crafty Cakes"; confirm the name.
The recording is 220 px wide: good for planning, too small to publish. Originals are needed.

## Leading concept: a room where everything is cake

You enter a rich, lived-in dressing room at night. A gramophone is playing, a crown sits on
a pillow, a hat hangs on its stand, a heel is on the shelf, a carousel turns. Nothing looks like a
bakery. Then the knife appears, and any object you cut turns out to be cake.
The room is the immersive side. Stepping back turns it into a cabinet of labelled shelves: the
gallery, filtered by occasion. In phase 2 an empty shelf with a blank card is where a
commission starts: "What should we make out of cake?"
Open with original objects (gramophone, crown, mask, carousel, ornament, hat). Cakes using
brands and characters can sit in the gallery only after advice on trademarks.

## The signature: looks fake, so cut it

Every cake first appears as a flawless sculpture in a real 3D space. The visitor drags
a knife through it. The slice slides out and shows wet sponge, cream and filling.
That one gesture is the hook, the proof that it is cake, and the clip people share.

## The experience

1. **Arrival.** A dark, quiet room and one impossible cake, lit like a jewel. No menu, no grid. The knife is the cursor.
2. **The cut.** Dragging cuts it. The camera moves into the gap.
3. **Inside.** You travel through layers of sponge, cream and fruit. The layers are the navigation.
4. **The gallery.** You come out in a world made of cake, where each of her cakes has its own setting. You move between cakes, not down a page. Each one can be circled, inspected up close and cut.
5. **The commission.** Phase 2: you build your own cake in the same 3D world, and that cake is the order form.

A plain, fast, searchable list of all cakes is always one tap away, for accessibility,
search engines, weak phones and people in a hurry.

## Her real cakes in 3D

The 3D world is the stage; her real cakes are the stars. A slow phone video around a cake
can be turned into a 3D capture that visitors can circle. Where only photos exist, the
cake is shown as a large cut-out in the scene. A photo of the cut cake supplies the inside.
Never show a computer-made cake as if she had baked it. Capture is untested so far: try one cake first.

## Phases

| Phase | What ships |
|---|---|
| 0. Proof | The arrival and the cut, with one cake, smooth on a mid-range phone |
| 1. Gallery | The world, her cakes, close-ups, the plain list, "Ask about a cake" |
| 2. Commission | The 3D cake builder sends a request; she replies with a quote |
| 3. Business | Calendar and capacity, deposits, order status, pickup and delivery, admin for her |

Phase 1 stores each cake as data (name, occasion, style, tiers, flavours, media) so that
phases 2 and 3 build on it without a rewrite.

## The component language

The page is one tall cake. You start at the topper and scroll down through the
tiers to the cake board. Each tier is a section with its own frosting. Where two
tiers meet there is real piping, a drip, or a cut edge showing sponge and cream.
Controls are things from the bakery: cookies to press, cherries to tick.

Rules that keep it lovely and usable:

- Food is the frame; photos of the cakes are the picture. Photos stay unfiltered, on calm frosting.
- Words sit on smooth areas only, never on ridges or crumb. Contrast is at least 4.5:1.
- One loud texture per screen. The rest is smooth.
- Live text stays real text, so it can be read aloud, searched and translated.
- Light always comes from the upper left.

## Pages

| Page | Job | What is on it |
|---|---|---|
| Home | Make someone gasp, then look at cakes | Topper and name, hero cake, six favourites, how ordering works, flavours, a note from Charmaine, footer on the cake board |
| Catalog | Browse everything | Filter by occasion and style, large photo grid, cake names |
| Cake | Fall for one cake | Big photos and close-ups, its story, size and flavours, "Ask for one like this" |
| Design your cake | Turn a wish into a request | Occasion, tiers, flavour, finish, date, inspiration photo, note. A cake builds up as you choose |
| Flavours | Make them hungry | Each flavour as a cut slice with sponge, filling and frosting |
| About | Trust the hands | Her story, her kitchen, how she works |

"Design your cake" arrives in phase 2.

## Component demo home, top to bottom

1. Topper: name, navigation, one button
2. Top tier: hero cake with one line of text
3. Piped border
4. Second tier: six favourites
5. Cut edge: sponge and cream
6. Third tier: how it works in three steps, and flavours
7. Drip
8. Bottom tier: a note from Charmaine, contact
9. Cake board: footer

## Phone first

Most people will open this from a text or Instagram. One column, tiers stay full
width, piping scales down but never below about 24 px tall, and the main button is
always within thumb reach.

## Still needed from the family

- Photos of her cakes: at least 12, ideally with one close-up each
- For one cake: a slow phone video all the way around it, and a photo of it cut
- Where she takes orders, and how people should reach her
- Real flavours, and a few sentences in her own words
- Which of the four component sets feels like her
