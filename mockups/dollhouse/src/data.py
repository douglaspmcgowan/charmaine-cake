"""Writes ../cakes.js from the catalogue: names without brands, occasion groups, one or two plain sentences each."""
import json, os
B = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
T = dict(l.split("|") for l in """001|A two-tier baby shower cake dressed as a small gentleman, with a fondant shirt front, lapels and a moustache on top.
002|A baby shower cake with layered yellow fondant ruffles, a band of gems and a monogram plaque.
003|A dotted hat with a wavy gold brim and three rolled roses, made for a birthday.
004|A birthday cake carved as a sugar skull, with flat fondant flowers and fine line work.
005|A gramophone for an 80th birthday. The wood grain, record, tone arm and speaker grilles are all on the cake.
006|A birthday cake with a modelled baseball and bat on top and a pinstriped board.
007|A closed Bible for a christening, with painted page edges, a draped cloth and a pair of modelled booties.
008|A three-tier cake for a gender reveal, with quilting, dots and a question mark on top.
009|A full-size mask on a tiered birthday cake, with lace, pearls and draping round the face.
010|A three-tier birthday cake in white, with glitter bands, gem dots and a looped bow.
011|A garden scene for a third birthday, with a picket fence, a small house and a cloud on top.
012|A tiered cake for a fourth birthday, with a brick wall, a skyline and a board that looks like pizza.
013|An upright shopping bag for a 60th birthday, with rope handles and tissue paper.
014|A half-open briefcase filled with stacks of banknotes, made for a birthday.
015|A Christmas ornament carved as a sphere, with a gold cap and white snowflakes.
016|A quilted baby shower cake with a large pink bow, pearl borders and modelled booties.
017|A full-size high heel on a birthday cake, with a gold medallion and a twisted rope border.
018|A makeup bag for a birthday, with a gold zip and a tiny lipstick, palettes and brush beside it.
019|A game controller for a birthday, carved to shape and finished with a gloss.
020|A birthday cake for a four-year-old, fading from blue to white, with snowflakes and figures.
021|A quilted cake with strands of pearls, ruffled flowers and a ribbon band.
022|A square burgundy birthday cake, quilted and studded with pearls. The metal monogram sits on top.
023|A big top for a first birthday, with a striped tent roof, an elephant, a lion and bunting on striped poles.
024|A pink and lavender baby shower cake with lace edges and modelled baby things.
025|A 30th birthday cake in black and white stripes, with sugar flowers running down one side.
026|A pink cake for a first birthday, with gold scrollwork and an openwork crown.
027|A film cake for a birthday, with reels, a clapperboard and a strip of film round the side.
028|A box of crayons for a first birthday, carved as a carton with each crayon made separately.
029|A christening cake with a small train carrying the letters of a name.
030|A lipstick lying on its side, with a metallic band, made for a 30th birthday.
031|A two-tier birthday cake airbrushed in tie-dye colours and covered with cut daisies.
032|A tiered wedding cake with draping and edible pearls. A pair of rings sits on top.
033|A book for a birthday, with cut page edges, a raised shoe on the cover and a wine bottle beside it.
034|A giant cupcake with piped rosettes, sitting in a ring of ordinary-sized ones.
035|A First Communion cake with quilting, small flowers and a cross on top.
036|A gold crown on a quilted blue pillow, with cord and tassels, made for a first birthday.
037|A baby shower cake with fine pink ruffles and an Eiffel Tower on top.
038|A pale baby shower cake with snowflakes, bead borders and a modelled pram on top.
039|A dress on a form for a 30th birthday, with a red sash and a ring of cupcakes at the hem.
040|A lidded red box with a belt coiled on top, made for a birthday.
041|A baby shower cake with storybook drawings and a sculpted hat.
042|A square birthday cake covered in piped texture, in red and blue halves with a crest.
043|A carousel for a christening. The canopy stands on twisted poles, with white horses under it.
044|A tuxedo for a 30th birthday, with a bow tie, large numerals and a tiny top hat.
045|A pair of matching cakes for twins, covered in piped texture with a name disc on each.
046|A cake splattered with colour, with a modelled paintbrush resting beside it.
047|A gift box for a birthday, with glossy stripes, a large looped bow and a tag.
048|A birthday cake with chevron panels and one large yellow sugar flower.
049|A clubhouse scene for a first birthday, with piped grass and figures.
051|A baby's crib with slatted sides, bedding and small bears, made for a baby shower.
052|A two-tier baby shower cake with raised circles, a ribbon band and green baby shoes on top.
053|A gold tiara on a quilted purple pillow, with cord and tassels, made for a birthday.
054|A folded polo shirt with a collar and buttons.
055|A round cake covered in piped basketweave, with a shell border and piped flowers.
056|Charmaine's first cake, covered in fondant with a looped bow and cut circles.""".splitlines())
R = {"001": "Little gentleman", "002": "Yellow ruffles", "003": "Brunch hat", "006": "Baseball", "007": "Christening Bible", "008": "Gender reveal", "011": "Garden party", "012": "Pizza party", "013": "Shopping bag", "014": "Money briefcase", "017": "High heel", "018": "Makeup bag", "019": "Game controller", "020": "Snowflakes", "021": "Quilting and pearls", "022": "Burgundy and pearls", "028": "Box of crayons", "030": "Lipstick", "032": "Glitz and glamour", "033": "Birthday book", "040": "Belt box", "041": "Storybook", "042": "Football club", "044": "Tuxedo", "045": "Cakes for twins", "049": "Clubhouse", "056": "First cake"}
out = []
for c in json.load(open(B + "/../../media-inbox/catalog.json")):
    if c.get("kind") != "cake" or c["file"][6:9] == "050": continue
    n = c["file"][6:9]; o = c["likely_occasion"].lower(); occ = "wedding" if "wedding" in o else "birthday" if "birthday" in o else "other" if "not stated" in o else "celebration"
    lab = "" if occ == "other" else o.split("(")[0].split("/")[0].strip(); lab = lab[:1].upper() + lab[1:]
    out.append(dict(id=n, name=R.get(n, c["name"]), occ=occ, label=lab.replace("First communion", "First Communion"), text=T[n]))
lead = "005 036 009 015 023 031 003 025 043".split(); out.sort(key=lambda c: (lead.index(c["id"]) if c["id"] in lead else 99, c["id"]))
open(B + "/cakes.js", "w").write("// written by src/data.py from media-inbox/catalog.json\nexport default " + json.dumps(out, ensure_ascii=False, indent=0) + ";\n")
print(len(out), [(c["id"], c["name"], c["label"]) for c in out])
