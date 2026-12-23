/* data.js: everything Charmaine would change. Lists marked sample are placeholders until she sends hers. */
window.CC = window.CC || {};
CC.NAME = 'Crafty Cakes';
CC.OCCASIONS = ['Birthday', 'Wedding', 'Baby shower', 'Christening', 'Communion', 'Christmas', 'Another occasion'];
CC.COLOURS = { chalk: ['Chalk white', '#f8f1e2'], butter: ['Butter yellow', '#f6cc5e'], blush: ['Blush', '#f5b9a0'], persimmon: ['Persimmon', '#ee6334'], sky: ['Sky blue', '#a4baf2'], cornflower: ['Cornflower', '#5b7fe0'], mint: ['Mint', '#a9d8bd'], lilac: ['Lilac', '#c3a6de'], cherry: ['Cherry red', '#b52a20'], chocolate: ['Chocolate', '#62351c'] };
CC.SPONGES = { vanilla: ['Vanilla', '#efd084'], chocolate: ['Chocolate', '#5d311b'], lemon: ['Lemon', '#f4da62'], velvet: ['Red velvet', '#a42b22'], carrot: ['Carrot', '#c98a48'] };                                    // sample
CC.FILLINGS = { raspberry: ['Raspberry jam', '#b31a3c'], buttercream: ['Buttercream', '#f8efd9'], ganache: ['Ganache', '#43220f'], curd: ['Lemon curd', '#f3c22b'], caramel: ['Salted caramel', '#c67b2e'] };   // sample
CC.FINISHES = { strokes: 'Knife-spread', smooth: 'Smooth, with pearls', petals: 'Petals' };
CC.FLOWERS = { none: 'No flowers', persimmon: 'Orange and gold', butter: 'Butter and white', cornflower: 'Blue and white' };
CC.TIERS = { 1: 'One', 2: 'Two', 3: 'Three', 4: 'Four' };
CC.tiersFor = g => g <= 25 ? 1 : g <= 60 ? 2 : g <= 110 ? 3 : 4;      // sample rule of thumb
CC.CARE = [                                                            // sample answers
  ['Storage', 'Keep a buttercream cake in the fridge and a fondant cake in a cool, dry room. Take a chilled cake out about two hours before serving.'],
  ['Transport', 'Put the box flat on the floor of the car, with the air conditioning on. A car seat tilts, and the tiers slide.'],
  ['Cutting', 'Lift off the flowers and the figures first. Take the tiers apart, then cut each one with a long knife. Dip the knife in hot water and wipe it between slices.'],
  ['Leftovers', 'Wrap the slices closely. Sponge keeps in the freezer for about a month.'],
  ['Allergies', 'Put every allergy in the notes on the order form. Charmaine confirms what she can make.'],
  ['Sugar flowers', 'Most sugar flowers are held on wire. Take them off before anyone eats the cake.']
];
CC.SCULPTS = [
  ['bloom', 'Persimmon peony', 'One flower covers the whole cake. It has 66 petals.', 'A cake shaped as one giant orange and gold flower on a white stand'],
  ['swell', 'Breaking wave', 'Blue buttercream curls over, with foam along the crest.', 'A blue buttercream cake shaped as a breaking wave with white foam'],
  ['drape', 'Tilted drapery', 'Three tiers of folded fondant lean over a ring of flowers.', 'Three tilted tiers of yellow and white draped fondant over flowers'],
  ['moon', 'Flower ring', 'A ring of cake stands on its edge, planted along one side.', 'An upright cake ring covered in flowers on its left side'],
  ['sail', 'Wafer staircase', 'Torn wafer paper winds round a tall blue tier.', 'A tall blue column cake wrapped in torn white wafer paper']
];
