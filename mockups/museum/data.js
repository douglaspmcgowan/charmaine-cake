// Her cakes, from media-inbox/catalog.json. Branded and character cakes are left out until the trademark question is settled.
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


// The rooms, in walking order. Each is a box 11.6 wide, 11 deep and 6.5 high, rendered by src/museum.py.
const OCC = { birthday: "Birthday", christening: "Christening", wedding: "Wedding", shower: "Baby shower" };
const ROOMS = [
  { key: "foyer", name: "Crafty Cakes", text: "Custom cakes, shown in rooms made of cake.", side: 0, shows: [[-3.6, 6.6], [3.6, 6.6]], hang: [] },
  { key: "birthday", top: 4.2, name: "Birthday cakes", text: "Yellow fondant over vanilla sponge and raspberry jam. The vase can be cut open.", side: -1, hang: ["005", "036", "023", "031"],
    piece: ["Vase", "Vanilla sponge with raspberry jam and buttercream, under fondant and piped icing. It has candles on top and it cuts like any other cake."] },
  { key: "christening", top: 3.95, name: "Christening cakes", text: "Blue fondant and white piping, over lemon sponge with blackcurrant jam.", side: 1, hang: ["043", "007", "029", "035"],
    piece: ["Blue and white tiers", "Three tiers with white piping over pale blue fondant, with a fringe of fine icing strings and sugar roses on top."] },
  { key: "wedding", top: 4.36, name: "Wedding cakes", text: "Pistachio fondant over red velvet and vanilla cream.", side: -1, hang: ["032", ""],
    piece: ["Ivory tiers", "Four tiers of ivory fondant with swags, lattice and icing strings. Sugar roses wind up the front."] },
  { key: "shower", top: 3.72, name: "Baby shower cakes", text: "Lilac fondant over strawberry sponge and lemon curd.", side: 1, hang: ["016", "051", "037", "002"],
    piece: ["Lilac ruffles", "Fifteen rings of piped ruffle that fade from violet to ivory, with yellow and cream sugar roses."] },
  { key: "order", name: "Order a cake", text: "", side: 0, shows: [[0, 7.2]], hang: [] }
];
