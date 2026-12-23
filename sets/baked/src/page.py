"""Writes index.html. Plain string templates, so repeated markup stays in one place."""
import json, sys, os
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
try: frames = json.load(open(f"{D}/assets/cut/frames.json"))
except Exception: frames = [0]
_n = [0]
def uid(p="u"): _n[0] += 1; return f"{p}{_n[0]}"
H = lambda t, cls="", tag="h2", id="": f'<{tag} class="ck-heading {cls}"{f" id={chr(34)}{id}{chr(34)}" if id else ""}>{t}</{tag}>'
B = lambda t, cls="", at="": f'<button type="button" class="ck-btn {cls}" {at}>{t}</button>'
DIV = lambda k: f'<ck-divider kind="{k}"></ck-divider>'

def slider(label, v, lo, hi, step=1, extra="", vh=True):
    i = uid("s")
    return f'<label class="{"ck-vh" if vh else ""}" for="{i}">{label}</label><span class="ck-slider"><span class="ck-slider__track"></span><span class="ck-slider__jam"></span><input type="range" autocomplete="off" id="{i}" min="{lo}" max="{hi}" step="{step}" value="{v}" {extra}></span>'

def cutter():
    return f'''<ck-cutter src="assets/cut" frames="{' '.join(map(str, frames))}">
  <div class="ck-pie ck-stage"><div class="ck-pie__in"><canvas width="760" height="760" role="img" aria-label="A two-tier cake: white fluted icing below, raspberry mirror glaze above, with sugar flowers. The cut slice shows strawberries, raspberries, sponge and cream."></canvas></div><p class="ck-hint">Drag the knife down.</p></div>
  <div class="ck-cutter__tools"><div>{slider("Cut the cake", 0, 0, 100)}</div>{B("Cut the cake", "ck-btn--yolk")}</div>
</ck-cutter>'''

CAKES = {"ruby": ("Red velvet and cream cheese", "Red velvet sponge with cream cheese filling, under dark chocolate cut like a gemstone.", "Two layers of chocolate leaf"),
         "silk": ("Chocolate and vanilla", "Chocolate and vanilla sponge set in a chequerboard, with buttercream between the layers and yellow ruffles outside.", ""),
         "quilt": ("Pistachio and raspberry", "Pistachio sponge with raspberry jam and whole raspberries in cream. The icing is quilted, with a gold bead at each corner.", ""),
         "petal": ("Confetti sponge", "Vanilla sponge baked with sprinkles, filled with pink buttercream and covered in sugar petals.", "")}
def cake(k, cls="", tag="h3", out=0):
    n, d, _ = CAKES[k]
    return f'''<ck-slice><article class="ck-skin ck-card {cls}"><div class="ck-card__pic"><i style="--ck-cake:url(assets/cake-{k}.webp)" role="img" aria-label="{n} cake"></i></div><{tag} class="ck-title">{n}</{tag}><p>{d}</p><div class="ck-card__tools">{slider(f"Slide the slice out of the {n.lower()} cake", out, 0, 5)}</div></article></ck-slice>'''

HERS = [("005", "Ruby’s gramophone", "80th birthday, 2015", "birthday object"), ("036", "Crown on a pillow", "First birthday, 2014", "birthday object"), ("031", "Flower Power daisies", "Birthday, two tiers, 2014", "birthday tiers"),
        ("003", "Brunch hat", "Birthday, 2015", "birthday object"), ("004", "Sugar skull", "Birthday, 2015", "birthday object"), ("025", "Stripes and flowers", "30th birthday, four tiers, 2014", "birthday tiers")]
def photo(h):
    f, n, d, k = h
    return f'<li class="ck-skin ck-photo" data-kind="{k}"><img src="assets/hers/{f}.webp" width="300" height="300" alt="{n} cake"><h3 class="ck-title">{n}</h3><p>{d}</p></li>'

def field(label, kind="text", note="", req="", ph="", wrong=False, opts=()):
    i = uid("f"); r = f'required data-wrong="{req}"' if req else ""; at = f'id="{i}" aria-describedby="{i}n" {r}'
    ok = {"text": lambda: f'<input {at} type="text" placeholder="{ph}">', "email": lambda: f'<input {at} type="email" autocomplete="email" placeholder="{ph}">', "date": lambda: f'<input {at} type="date">',
          "select": lambda: f'<select {at}>' + "".join(f"<option>{o}</option>" for o in opts) + "</select>", "area": lambda: f'<textarea {at} rows="4" placeholder="{ph}"></textarea>'}[kind]()
    if wrong: ok = ok.replace("<input ", '<input aria-invalid="true" ')
    return f'<div class="ck-field{" is-wrong" if wrong else ""}"><label for="{i}">{label}</label><span class="ck-skin ck-field__box">{ok}</span><p class="ck-field__note" id="{i}n" {f"data-tip={chr(34)}{note}{chr(34)}" if wrong else ""}>{req if wrong else note}</p></div>'

def choice(label, kind="check", on=False, name=""):
    t = "radio" if kind == "radio" else "checkbox"; c = {"radio": " ck-choice--radio", "toggle": " ck-choice--toggle"}.get(kind, "")
    return f'<label class="ck-choice{c}"><input type="{t}" {f"name={name}" if name else ""} {"checked" if on else ""} {"role=switch" if kind == "toggle" else ""}><b aria-hidden="true"></b><span>{label}</span></label>'

def acc(items):
    o = '<div class="ck-acc">'
    for k, (q, a) in enumerate(items):
        i = uid("a"); op = k == 0
        o += f'<div class="ck-acc__item"><h3><button type="button" class="ck-acc__head" aria-expanded="{"true" if op else "false"}" aria-controls="{i}"><span>{q}</span></button></h3><div class="ck-acc__panel{" is-open" if op else ""}" id="{i}"><div><p>{a}</p></div></div></div>'
    return o + "</div>"

def nav(home=False):
    i = uid("n"); T = "p" if not home else "p"
    return f'''<div class="ck-nav"><div class="ck-wrap ck-nav__bar"><a class="ck-nav__name" href="#home" aria-label="Crafty Cakes, home"><span class="ck-heading">Crafty Cakes</span></a>
<button type="button" class="ck-btn ck-btn--second ck-btn--small ck-menu" aria-expanded="false" aria-controls="{i}">Open menu</button>
<nav class="ck-nav__links" id="{i}" aria-label="{"Main" if home else "Component example"}"><a href="#cakes" {"" if home else 'aria-current="page"'}>Cakes</a><a href="#flavours">Flavours</a><a href="#order">Order a cake</a><a href="#contact">Contact</a></nav>
<a class="ck-btn ck-btn--yolk ck-btn--small ck-nav__cta" href="#order">Ask about a cake</a></div></div>'''

def footer():
    return f'''<div class="ck-footer__grid"><div class="ck-stack" style="gap:10px"><p class="ck-heading ck-heading--sm ck-heading--milk">Crafty Cakes</p><p>Birthday, wedding, christening and baby shower cakes.</p></div>
<ul aria-label="Pages"><li><a href="#cakes">Cakes</a></li><li><a href="#flavours">Flavours</a></li><li><a href="#order">Order a cake</a></li></ul>
<ul aria-label="Elsewhere"><li><a href="#contact">Contact</a></li><li><a href="#components">Components</a></li></ul></div>'''

part = lambda name, title, body, cls="": f'<section class="ck-part {cls}" data-part="{name}" aria-label="{title}">{H(title)}{body}</section>'
frost = lambda c, body, extra="", id="": f'<div class="ck-frost ck-frost--{c} {extra}"{f" id={chr(34)}{id}{chr(34)}" if id else ""}><div class="ck-wrap">{body}</div></div>'

home = f'''<main data-part="home" id="home">
<div class="ck-frost ck-frost--rasp" style="padding-block:0">{nav(True)}
<section class="ck-hero" data-part="hero" aria-label="Crafty Cakes"><div class="ck-wrap ck-hero__grid"><div class="ck-hero__text">{H("Crafty Cakes", "ck-heading--xl ck-heading--milk", "h1")}<p class="ck-lede">Charmaine makes custom cakes for birthdays, weddings, christenings and baby showers. </p><p>The cake shown here is a sample drawn on a computer. It’s strawberry and vanilla below, with chocolate and raspberry on top.</p><a class="ck-btn ck-btn--second" href="#cakes">See her cakes</a></div>{cutter()}</div></section></div>
{DIV("piped")}
<section id="cakes">{frost("milk", f"""<div class="ck-split"><div class="ck-stack">{H("Birthday cakes")}<p class="ck-lede">Charmaine baked all of these. The photos come from her Instagram page, and they’re small until we have the originals.</p><div class="ck-tabs" role="group" aria-label="Filter by style" data-for="hers">{"".join(f'<button type="button" class="ck-tab" data-filter="{k}" aria-pressed="{"true" if k == "all" else "false"}">{t}</button>' for k, t in (("all", "All styles"), ("object", "Sculpted"), ("tiers", "Tiered")))}</div></div><ul class="ck-photos" id="hers">{"".join(map(photo, HERS))}</ul></div>""")}</section>
{DIV("cut")}
<section id="flavours">{frost("yolk", f"""<div class="ck-stack">{H("Flavours", "ck-heading--choc")}<p class="ck-lede">These are computer drawings of sample cakes, and Charmaine hasn’t baked them. You can slide a slice out of each one to see the sponge and the filling.</p><div class="ck-grid">{"".join(cake(k, out=5 if k in ("ruby", "petal") else 0) for k in CAKES)}</div></div>""")}</section>
{DIV("cutchoc")}
<section id="order">{frost("yolk", f"""<div class="ck-stack">{H("Order a cake", "ck-heading--choc")}<ol class="ck-steps" style="list-style:none;margin:30px 0 0;padding:0">{"".join(f'<li class="ck-skin ck-step"><img src="assets/{i}.webp" alt="" width="62" height="62"><h3 class="ck-title">{t}</h3><p>{d}</p></li>' for i, t, d in (("macrasp", "The occasion", "Tell Charmaine the date, the occasion and how many people will eat."), ("raspberry", "The flavour", "Choose a sponge and a filling, then send a photo if you’ve seen a style you like."), ("macyolk", "The design", "Talk about the design with Charmaine, then settle the size and the finish together.")))}</ol></div>""", "", "")}</section>
{DIV("drip")}
<section id="contact">{frost("dough", f"""<div class="ck-stack" style="gap:44px"><blockquote class="ck-skin ck-quote" style="max-width:820px"><h2 class="ck-title">A note from Charmaine</h2><p>This is sample text. Charmaine’s own words will go here, in a few sentences about how she started baking and what she likes to make.</p></blockquote><p><a class="ck-btn" href="#field">Write to Charmaine</a></p></div>""", "ck-after-drip")}</section>
</main>'''

mats = [("frost-rasp", "Raspberry icing"), ("frost-milk", "Vanilla buttercream"), ("frost-yolk", "Egg-yolk custard"), ("frost-choc", "Chocolate ganache"), ("crumb-gold", "Vanilla sponge"), ("crumb-choc", "Chocolate sponge"), ("dough", "Floured dough")]
comps = f'''<div id="components">
{DIV("cut")}
{frost("milk", part("button", "Buttons", f"""<div class="ck-row">{B("Cut the cake")}{B("See her cakes", "ck-btn--second")}{B("Save this cake", "ck-btn--yolk")}{B("Close", "ck-btn--small")}{B("Go back", "ck-btn--second ck-btn--small")}{B("Send the order", "", "disabled")}</div><div class="ck-row">{B("Hovered", "is-hover")}{B("Focused", "is-focus")}{B("Pressed", "is-active")}</div><p>The disabled button is raw dough. Sprinkles land on a button when you hover over it, and it sinks when you press it.</p>""")
 + part("heading", "Headings", f"""{H("Lemon and royal icing", "ck-heading--xl", "h3")}{H("Wedding cakes", "ck-heading--choc", "h3")}{H("Christening cakes", "ck-heading--milk ck-heading--sm", "h3")}<p>Every heading is live text, so it can be selected, searched and read aloud. The biscuit is drawn around it.</p>""")
 + part("badge", "Badges", f"""<div class="ck-row"><span class="ck-skin ck-badge">New flavour</span><span class="ck-skin ck-badge ck-badge--choc">Three tiers</span><span class="ck-skin ck-badge ck-badge--rasp">Contains nuts</span></div>"""))}
{DIV("piped")}
{frost("rasp", part("card", "Cake cards", f"""<div class="ck-grid">{cake("quilt", out=5)}{cake("ruby", "ck-card--choc")}{cake("petal", "ck-card--rasp")}{cake("silk", out=5)}</div>""").replace('class="ck-heading "', 'class="ck-heading ck-heading--milk"'))}
{DIV("drip-rasp")}
{frost("dough", f"""<div class="ck-skin ck-card" style="padding:clamp(34px,6vw,64px)"><form novalidate class="ck-stack" style="gap:30px">{part("field", "Form fields", f'<div class="ck-grid">{field("Your name", ph="Sample name", req="Please enter your name.", note="This name goes on the order.")}{field("Email", "email", "Charmaine uses this address to reply.", "Please enter your email address.", "name@example.com")}{field("Occasion", "select", "Pick the closest one.", opts=("Birthday", "Wedding", "Christening", "Baby shower"))}{field("Date", "date", "Pick the day of the party.")}</div>{field("Notes", "area", "You can describe the design here.", ph="Two tiers, lemon sponge, yellow flowers")}{field("Number of guests", note="A rough number is fine.", req="Please enter a number, such as 24.", wrong=True)}').replace('id="u', 'id="u')}
{part("choice", "Choices", f'<fieldset style="border:0;padding:0;margin:0"><legend class="ck-legend">Extras</legend><div class="ck-row">{choice("Fresh raspberries", on=True)}{choice("Sugar flowers")}{choice("Candles")}</div></fieldset><fieldset style="border:0;padding:0;margin:0"><legend class="ck-legend">Filling</legend><div class="ck-row">{choice("Raspberry jam", "radio", True, "fill")}{choice("Lemon curd", "radio", False, "fill")}{choice("Buttercream", "radio", False, "fill")}</div></fieldset><div class="ck-row">{choice("Cake topper", "toggle", True)}{choice("Gift box", "toggle")}</div>')}
{part("slider", "Slider", f'<div style="max-width:560px">{slider("Servings", 24, 8, 80, 4, "data-out=servings data-unit=servings", False)}<p><output id="servings">24 servings</output></p></div>')}
<div class="ck-row"><button class="ck-btn">Send the order</button><p role="status" style="font-weight:700"></p></div></form></div>""", "ck-after-drip", "field")}
{DIV("cut")}
{frost("milk", part("tabs", "Tabs", f"""<div><div class="ck-tabs" role="tablist" aria-label="Sponges">{"".join(f'<button type="button" class="ck-tab" role="tab" id="t{k}" aria-controls="p{k}" aria-selected="{"true" if k == 0 else "false"}" tabindex="{0 if k == 0 else -1}">{t}</button>' for k, t in enumerate(("Vanilla", "Chocolate", "Lemon")))}</div>{"".join(f'<div class="ck-skin ck-tabpanel" role="tabpanel" id="p{k}" aria-labelledby="t{k}" tabindex="0" {"" if k == 0 else "hidden"}><p>{t}</p></div>' for k, t in enumerate(("Vanilla sponge is plain and buttery, so it goes with any filling.", "Chocolate sponge is made with cocoa and suits raspberry or orange.", "Lemon sponge has zest in the batter, and royal icing works well on top.")))}</div>""")
 + part("accordion", "Accordion", acc([("Cake sizes", "This is sample text. Charmaine’s cake sizes will go here, with the number of people each one serves."), ("Storage", "This is sample text. Charmaine’s advice on keeping a cake will go here."), ("Allergies", "This is sample text. Charmaine’s list of allergens will go here.")]))
 + part("progress", "Progress", f"""<div class="ck-progress" id="prog" data-v="2" style="--ck-v:.5;max-width:640px"><span class="ck-title">2 of 4 layers baked</span><div class="ck-progress__bar" role="progressbar" aria-label="Layers baked" aria-valuemin="0" aria-valuemax="4" aria-valuenow="2" aria-valuetext="2 of 4 layers baked"><div class="ck-progress__track"></div><div class="ck-progress__jam"></div></div></div><div>{B("Bake a layer", "ck-btn--second ck-btn--small", 'data-more="prog"')}</div>""")
 + part("quote", "Quote", """<blockquote class="ck-skin ck-quote"><p>This is a sample quote. A few words from a customer will go here, once Charmaine has some to share.</p><footer>Sample customer</footer></blockquote>"""))}
{DIV("cutchoc")}
{frost("yolk", part("surface", "Surfaces", f"""<div class="ck-swatches">{"".join(f'<div class="ck-swatch"><i style="background-image:url(assets/{k}.webp)"></i>{t}</div>' for k, t in mats)}</div>""").replace('class="ck-heading "', 'class="ck-heading ck-heading--choc"')
 + f"""<section class="ck-part" data-part="divider" aria-label="Dividers">{H("Dividers", "ck-heading--choc")}<div class="ck-stack">""" + "".join(f'<h3 class="ck-title">{t}</h3><div class="ck-frost--{bg}" style="position:relative;border-radius:22px;overflow:clip;min-height:{h}px;padding-top:{pt}px;background-size:420px">{DIV(k)}</div>' for k, t, bg, h, pt in (("cut", "Cut sponge", "milk", 214, 30), ("drip", "Chocolate drip", "milk", 180, 0), ("piped", "Piped shells", "rasp", 150, 74), ("cutchoc", "Chocolate sponge", "yolk", 214, 30))) + "</div></section>")}
{DIV("drip-rasp")}
<div class="ck-frost ck-frost--choc ck-after-drip"><div class="ck-wrap"><section class="ck-part" data-part="nav" aria-label="Menu">{H("Menu", "ck-heading--milk")}<div class="ck-frost--rasp" style="border-radius:26px;padding:8px 6px;color:#fff"><div class="ck-navdemo">{nav()}</div></div></section>
<footer class="ck-footer" data-part="footer">{H("Footer", "ck-heading--milk ck-heading--sm")}<div style="height:26px"></div>{footer()}</footer></div></div>
</div>'''

html = f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="color-scheme" content="only light">
<title>Crafty Cakes: Baked</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="stylesheet" href="cake.css">
</head>
<body>
{home}
{comps}
<script src="cake.js"></script>
</body>
</html>
'''
open(f"{D}/index.html", "w").write(html)
