// Her cakes, from media-inbox/catalog.json. Branded and character cakes are left out until the trademark question is settled.
const ACTS = {
  birthday: { name: "Birthday", many: "Birthday cakes" },
  christening: { name: "Christening", many: "Christening cakes" },
  wedding: { name: "Wedding", many: "Wedding cakes" },
  shower: { name: "Baby shower", many: "Baby shower cakes" },
  other: { name: "Celebration", many: "Celebration cakes" }
};
const CAKES = [
  ["005", "birthday", "Ruby’s gramophone", "80th birthday", "A record player made of cake, with painted wood grain, a record and tone arm, mesh speaker grilles and a panel that lights up."],
  ["036", "birthday", "Crown on a pillow", "First birthday", "A carved, quilted pillow with gold cord and tassels, and a freestanding crown on top."],
  ["023", "birthday", "Carnival big top", "First birthday", "Two tiers under a striped tent roof, with a modelled elephant and lion and bunting on striped poles."],
  ["031", "birthday", "Flower Power daisies", "Birthday", "Two tiers with airbrushed tie-dye colour, cut daisies and a pearl border on a painted board."],
  ["003", "birthday", "Brunch hat", "Birthday", "A carved white dome with a wavy metallic gold brim, gold dots and rolled roses."],
  ["025", "birthday", "Stripes and sugar flowers", "30th birthday", "Four tiers of crisp black and white stripes, with sugar flowers falling down one side."],
  ["009", "birthday", "Masquerade ball", "Birthday", "Three tiers behind a full-size mask, with lace, pearls, draping and feathers."],
  ["022", "birthday", "Burgundy Love", "Birthday", "A square cake quilted in burgundy, with pearl studs, a matching board and a metal monogram."],
  ["014", "birthday", "Money briefcase", "Birthday", "A half-open leather briefcase with gold hardware, stacked with banknotes."],
  ["048", "birthday", "Chevron and yellow flower", "Birthday", "Precise chevron panels, tiny dots and one large yellow sugar flower."],
  ["047", "birthday", "Striped gift box", "Birthday", "A glossy striped parcel with a large looped bow and a gift tag."],
  ["044", "birthday", "Tuxedo", "30th birthday", "A sharp fondant tuxedo front with a bow tie, large numerals and a tiny top hat."],
  ["039", "birthday", "Vintage dress", "30th birthday", "A dress on its form with a patterned skirt and a sash, and a ring of cupcakes around it."],
  ["053", "birthday", "Tiara on a purple pillow", "Birthday", "A carved purple pillow with gold cord and tassels, and an openwork tiara."],
  ["026", "birthday", "Pink and gold princess", "First birthday", "Two tiers of pink with gold scrollwork, a bead border and an openwork gold crown."],
  ["010", "birthday", "White bling", "Birthday", "Three white tiers with glitter bands, gem dots and a looped bow."],
  ["043", "christening", "Christening carousel", "Christening", "A raised canopy on twisted poles, with white horses, framed photo panels and a bead border."],
  ["007", "christening", "Christening Bible", "Christening", "A carved closed book with painted page edges, a draped cloth, modelled booties and a beaded cross."],
  ["029", "christening", "Christening train", "Christening", "A pale green cake with a modelled train that carries letters, and small bears."],
  ["035", "christening", "First Communion", "First Communion", "White quilting with small flowers, a cross on top and a pink board."],
  ["032", "wedding", "Glitz and glamour", "Wedding", "Three draped tiers with edible pearls and a pair of rings on top."],
  ["016", "shower", "Pretty in pink", "Baby shower", "Three quilted tiers with a large fondant bow, pearl borders and modelled booties."],
  ["037", "shower", "Paris ruffles", "Baby shower", "Fine pink ruffles under a gold-dotted tier, with an Eiffel Tower and small gift boxes."],
  ["051", "shower", "Baby crib", "Baby shower", "A standing crib with a slatted side, painted to look like wood, with a mattress and bedding inside."],
  ["002", "shower", "Yellow ruffles", "Baby shower", "Layered yellow ruffles, a gem band, a monogram plaque and a top covered in flowers."],
  ["052", "shower", "Baby shoes", "Baby shower", "Two pink tiers with circles, bead dots and a ribbon band, and a pair of modelled shoes."],
  ["038", "shower", "Winter wonderland pram", "Baby shower", "A modelled pram over two shimmering tiers with snowflakes and bead borders."],
  ["001", "shower", "Little Gentleman", "Baby shower", "A fondant shirt front and lapels over a striped tier, with a moustache on top."],
  ["008", "shower", "Question mark", "Gender reveal", "Three tiers with quilting, rings, dots and gold bands, and a question mark on top."],
  ["024", "shower", "Pink and lavender lace", "Baby shower", "Two tiers with a lace edge, a monogram plaque and modelled baby things."],
  ["015", "other", "Christmas ornament", "Christmas", "A carved red sphere with a lustre finish, a gold cap and ring, and snowflakes."],
  ["034", "other", "Giant cupcake", "Celebration", "Piped rosettes over a chocolate shell, with butterflies and a ring of cupcakes."],
  ["046", "other", "Artist’s dream", "Celebration", "Splattered and drizzled colour all over, with a modelled paintbrush."],
  ["055", "other", "Piped basketweave", "Celebration", "Lemon cake in piped royal icing basketweave, with a shell border and piped flowers."]
].map(([id, occ, name, when, text]) => ({ id, occ, name, when, text }));


// The computer-made cake that opens each act. Pictures: x0, x1, y0, y1 in stage units, as rendered by src/.
const STARS = {
  birthday: { name: "Chocolate birthday cake", when: "Two tiers", text: "Yellow sponge with raspberry jam and vanilla buttercream. The lower tier has a chocolate glaze and apricot frills, and the top one carries cherries and four candles.", pic: ["cake-birthday", -2.05, 2.05, -.75, 3.45] },
  christening: { name: "Blue and white christening cake", when: "Two tiers", text: "Pale blue below and white above, with a curtain of fine piped threads, two rows of frills, a satin bow and white sugar roses.", pic: ["cake-christening", -2.15, 2.15, -.75, 3.65] },
  wedding: { name: "Rose garden wedding cake", when: "Four tiers", text: "Ivory icing with piped lattice, pearl borders and swags of frills. Pink and ivory sugar roses climb the front from the board to the top tier.", pic: ["cake-wedding", -1.95, 1.95, -.70, 4.15] },
  shower: { name: "Blueberry ruffle cake", when: "One tall tier", text: "Thirteen rings of icing ruffles that fade from blueberry to cream, with yellow, cream and lilac sugar roses on top.", pic: ["cake-shower", -2.1, 2.1, -.75, 3.75] }
};
const SCENES = Object.keys(ACTS).flatMap(k => [...(STARS[k] ? [{ act: k, star: true, id: "star-" + k, ...STARS[k] }] : []), ...CAKES.filter(c => c.occ === k).map(c => ({ act: k, ...c }))]);
// Biscuit scenery, left and right: picture, x0, x1, y0, y1
const FLATS = {
  birthday: [["flat-tent", -1.70, 2.0, -.4, 3.65], ["flat-balloons", -1.60, 1.90, -.4, 4.05]],
  christening: [["flat-chapel", -1.55, 1.85, -.4, 4.25], ["flat-cloud", -1.65, 1.95, -.4, 3.45]],
  wedding: [["flat-topiary", -.95, 1.3, -.4, 3.65], ["flat-topiary", -.95, 1.3, -.4, 3.65]],
  shower: [["flat-airship", -1.60, 1.90, -.4, 4.15], ["flat-stars", -1.55, 1.85, -.4, 3.65]]
};
const tip = (x, y, z) => [x, z * .9613 + y * .2756];
const FLAMES = [[-.26, .12, 0], [.02, -.16, 1], [.28, .10, 0], [0, .30, 1]].map(([x, y, i]) => tip(x, y, 2.04 + .58 + .05 * i + .14));
