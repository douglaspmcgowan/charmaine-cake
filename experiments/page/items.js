// What the comparison page shows. Dropped tries are left out: pressed-in letters, neat script, the cake rising out of the icing, parts dropping in.
const EXPERIMENTS=[
{id:'a',name:'Fondant loading',ask:'How should the fondant page arrive while the site loads?',items:[
 {file:'a2-drape',name:'Draped sheet',pick:1,note:'A rolled sheet swings in, folds, settles over the cake and smooths out.'},
 {file:'a3-pressed-ball',name:'Pressed ball',note:'A ball of pink is pressed flat until it covers the page. Calmer.'}]},
{id:'b',name:'Frosting loading',ask:'How should the frosting page arrive?',items:[
 {file:'b2-dollop',name:'One dollop',pick:1,note:'A knife drags one heap of buttercream out into curves.'},
 {file:'b1-strokes',name:'Stroke by stroke',note:'Wide knife strokes, one after another. Calmer.'}]},
{id:'c',name:'Letters',ask:'Which letters look made by hand? No font is used in any of these.',items:[
 {file:'c1-loose',still:1,name:'Loose piping',pick:1,note:'For frosting. Blobs where the piping bag stops.'},
 {file:'c5-cutouts',still:1,name:'Knife-cut capitals',pick:1,note:'For fondant. Closest to the letters on her own cakes.'},
 {file:'c3-chunky',still:1,name:'Chunky piping',note:'For frosting. The easiest to read when small.'},
 {file:'c4-ropes',still:1,name:'Rolled ropes',note:'For fondant. Thin rolls laid over one another.'}]},
{id:'d',name:'The cake being made',ask:'Instead of dropping in, can the cake be made in front of you?',items:[
 {file:'d1-moulded',name:'Moulded and dressed',pick:1,note:'Blue sugar is thumbed into a pillow, gold rope goes round it, and the crown is built on top.'}]},
{id:'e',name:'Touch',ask:'Does it still look good when you mess with it? Rub near the cake, nudge the cake, rub the name, press the button. These still have the old letters.',items:[
 {touch:'frosting',img:'page/touch-frosting.webp',name:'Frosting',note:'Soft grooves that settle. Letters bend, then come back.'},
 {touch:'fondant',img:'page/touch-fondant.webp',name:'Fondant',note:'Dents that slowly fill back in.'}]},
{id:'f',name:'Changing page',ask:'How do you get from the first page to a cake without starting over? These still have the old letters.',items:[
 {file:'f1-scrape-repaint',name:'Scrape and repaint',pick:1,note:'For frosting. A knife takes the name away and lays icing for the new words. The rest stays put.'},
 {file:'f2-smooth-press',name:'Smooth and press',note:'For fondant. The cake lifts off, leaves its dent, and the old words are smoothed away.'}]}];
