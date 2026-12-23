// Her cakes, from media-inbox/catalog.json. Branded and character cakes are left out until the trademark question is settled.
const OCC = {
  birthday: { name: "Birthday", many: "Birthday cakes", x: 0, w: 32 },
  christening: { name: "Christening", many: "Christening cakes", x: 32, w: 16 },
  wedding: { name: "Wedding", many: "Wedding cakes", x: 48, w: 16 },
  shower: { name: "Baby shower", many: "Baby shower cakes", x: 64, w: 24 }
};
const CAKES = [
  ["005", "birthday", "Ruby’s gramophone", "80th birthday", "A record player made of cake, with painted wood grain, a record and tone arm, mesh speaker grilles and a panel that lights up."],
  ["036", "birthday", "Crown on a pillow", "First birthday", "A carved, quilted pillow with gold cord and tassels, and a freestanding crown on top."],
  ["023", "birthday", "Carnival big top", "First birthday", "Two tiers under a striped tent roof, with a modelled elephant and lion and bunting on striped poles."],
  ["031", "birthday", "Flower Power daisies", "Birthday", "Two tiers with airbrushed tie-dye colour, cut daisies and a pearl border on a painted board."],
  ["003", "birthday", "Brunch hat", "Birthday", "A carved white dome with a wavy metallic gold brim, gold dots and rolled roses."],
  ["025", "birthday", "Stripes and sugar flowers", "30th birthday", "Three tiers of crisp black and white stripes, with sugar flowers falling down one side."],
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

// The table. x runs along it and y goes back from the front edge, both in table units; the loop is 88 units long.
const LOOP = 88, SIN = Math.sin(16 * Math.PI / 180), COS = Math.cos(16 * Math.PI / 180);
// pictures: x0, x1, y0, y1 in table units, as rendered by src/extras.py
const PICS = {
  striped: ["cake-striped", -2.15, 2.15, -.58, 3.83], birthday: ["cake-birthday", -2.05, 2.05, -.75, 3.45], christening: ["cake-christening", -2.15, 2.15, -.75, 3.65], wedding: ["cake-wedding", -1.95, 1.95, -.70, 4.15], shower: ["cake-shower", -2.1, 2.1, -.75, 3.75],
  heart: ["cake-heart", -1.9, 1.9, -.70, 2.35], cups: ["treats-cups", -1.45, 1.45, -.70, 3.05], tower: ["treats-tower", -1.25, 1.25, -.70, 3.05], sticks: ["treats-sticks", -1.0, 1.25, -.70, 3.05], almonds: ["treats-almonds", -1.2, 1.15, -.70, 3.05],
  empty: ["empty", -1.85, 1.85, -.70, 1.75], card: ["card", -1.55, 1.55, -.45, 3.45], sign: ["sign", -2.35, 2.35, -.45, 1.85], joint: ["joint", -.5, .5, -1.75, 1.75]
};
const tip = (x, y, z) => [x, z * COS + y * SIN];
const FLAMES = {
  birthday: [[-.26, .12, 0], [.02, -.16, 1], [.28, .10, 0], [0, .30, 1]].map(([x, y, i]) => tip(x, y, 2.04 + .58 + .05 * i + .14)),
  heart: [[-.22, .1, 0], [0, .15, 1], [.22, .1, 0]].map(([x, y, i]) => tip(x, y, 1.01 + .6 + .06 * i + .14)),
  sticks: [[-.42, .2, 1.75], [.10, -.1, 1.25], [.55, .25, 2.1]].map(([x, y, h]) => tip(x, y, h - .02 + .66 + .14))
};
const TABLE = [
  ["sign", 3.2, 1.0, "birthday"], ["striped", 7.8, 2.2], ["card", 11.5, 0.9, "036"], ["card", 14.6, 1.3, "031"], ["card", 17.6, 0.9, "023"], ["card", 20.7, 1.3, "048"], ["card", 23.8, 0.9, "003"], ["card", 26.8, 1.3, "047"], ["card", 29.9, 0.9, "005"],
  ["sign", 35.2, 1.0, "christening"], ["card", 39.6, 0.9, "043"], ["card", 42.8, 1.3, "007"], ["card", 46.0, 0.9, "029"],
  ["sign", 51.2, 1.0, "wedding"], ["card", 55.6, 1.1, "032"], ["empty", 60.0, 1.3],
  ["sign", 67.2, 1.0, "shower"], ["card", 71.5, 0.9, "037"], ["card", 74.3, 1.3, "016"], ["card", 77.2, 0.9, "051"], ["card", 80.2, 1.3, "002"], ["card", 83.0, 0.9, "038"], ["card", 86.0, 1.3, "024"]
];
// Things standing further back, out of focus, moving a little slower than the front
const REAR = [["sticks", 1.0], ["sticks", 5.9], ["sticks", 10.8], ["sticks", 14.2], ["sticks", 19.1], ["sticks", 24.0], ["sticks", 27.4], ["sticks", 32.3], ["sticks", 37.2], ["sticks", 40.6], ["sticks", 45.5], ["sticks", 50.4], ["sticks", 53.8], ["sticks", 58.7], ["sticks", 63.6], ["sticks", 67.0], ["sticks", 71.9], ["sticks", 76.8], ["sticks", 80.2], ["sticks", 85.1]];
