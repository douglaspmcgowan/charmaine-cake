"""Writes index.html. Repeated markup lives here so the page stays consistent: python src/build.py"""
import os
HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
S = lambda k: f'<div class="ck-strip ck-strip--{k}" aria-hidden="true"></div>'
H = lambda t, tag="h2": f'<{tag} class="ck-{tag}"><ck-lettering>{t}</ck-lettering></{tag}>'
HER = [("055", "Piped basketweave", "One tier in lemon, with royal icing flowers.", "other", "peach basketweave cake with piped yellow flowers"),
       ("037", "Paris ruffles", "Two tiers for a baby shower.", "baby", "pink ruffled cake with an Eiffel Tower on top"),
       ("036", "Prince’s crown", "A quilted pillow for a first birthday.", "birthday", "blue pillow cake with a gold crown"),
       ("031", "Flower Power", "Two airbrushed tiers for a birthday.", "birthday", "orange and pink cake with white daisies"),
       ("034", "Giant cupcake", "Piped roses over a chocolate shell.", "other", "giant cupcake with lilac roses and small cupcakes round it"),
       ("015", "Christmas ornament", "A red and gold ball with snowflakes.", "christmas", "round red ornament cake with white snowflakes")]
SHOW = [("lambeth", "Cherry Lambeth", "Six tiers with bows, ruffles and cherries.", 880, 1120), ("cake-gown", "Butter gown", "Twenty-seven rings of ruffles with sugar roses.", 880, 1120), ("cake-garden", "Pistachio garden", "Three tiers with basketweave and roses.", 880, 1120), ("cake-heart", "Sweet heart", "Two stacked hearts with a red bow.", 880, 960)]
STILL = "assets/hero.webp" if os.path.exists(f"{HERE}/assets/hero.webp") else "assets/spin_00.webp"
SHOW = [s for s in SHOW if os.path.exists(f"{HERE}/assets/{s[0]}.webp")]
her = "\n".join(f'<article class="ck-card" data-kind="{k}"><img src="assets/her/{n}.webp" width="220" height="220" alt="{alt[0].upper() + alt[1:]}"><h3>{t}</h3><p>{d}</p></article>' for n, t, d, k, alt in HER)
show = "\n".join(f'<article class="ck-card ck-card--show"><img src="assets/{n}.webp" width="{w}" height="{h}" loading="lazy" alt="Computer drawing of the {t} cake"><h3>{t}</h3><p>{d}</p></article>' for n, t, d, w, h in SHOW)
FL = [("lemon", "Lemon", "An 8 inch lemon cake with homemade royal icing."), ("velvet", "Red velvet", "Red velvet layers with a cream cheese filling."), ("carrot", "Carrot", "A carrot cake, made for a birthday."), ("pound", "Vanilla pound", "A vanilla pound cake.")]
def tabs(p):
    return ('<div class="ck-chips" role="tablist" aria-label="Flavours">' + "".join(f'<button class="ck-chip" role="tab" id="{p}t-{k}" aria-controls="{p}p-{k}" aria-selected="{"true" if i == 0 else "false"}">{n}</button>' for i, (k, n, _) in enumerate(FL)) + '</div>'
            + "".join(f'<div role="tabpanel" id="{p}p-{k}" aria-labelledby="{p}t-{k}"{"" if i == 0 else " hidden"}><div class="ck-slice" style="background-image:url(assets/cut-{k}.webp)"></div><p>{d}</p></div>' for i, (k, n, d) in enumerate(FL)))
def nav(cur, i, btn=True):
    li = "".join(f'<li><a class="ck-chip" href="#{h}"{" aria-current=page" if n == cur else ""}>{n}</a></li>' for n, h in (("Cakes", "cakes"), ("Styles", "styles"), ("Flavours", "flavours"), ("Orders", "orders")))
    return f'<nav class="ck-nav" aria-label="{i}"><a class="ck-nav__name" href="#top"><ck-lettering>Crafty Cakes</ck-lettering></a><button class="ck-btn ck-btn--small ck-nav__menu" type="button" aria-expanded="false">Open menu</button><ul>{li}</ul><a class="ck-btn ck-btn--small" href="#order">Order a cake</a></nav>'
def field(id, label, ctl, extra=""): return f'<div class="ck-field"><label for="{id}">{label}</label>{ctl}{extra}</div>'
def pick(kind, name, items, on=0): return "".join(f'<label class="ck-choice"><input type="{kind}" name="{name}" value="{v}"{" checked" if i == on else ""}><i></i>{t}</label>' for i, (v, t) in enumerate(items))
footer = f'<footer class="ck-footer">{S("shells")}<div class="ck-footer__in"><ck-lettering class="ck-h3">Crafty Cakes</ck-lettering><a href="https://www.instagram.com/cee_crafty_cakes/" style="min-height:44px;display:inline-flex;align-items:center;font-weight:700">See @cee_crafty_cakes on Instagram</a></div>{S("board")}</footer>'
SELECT = '<span class="ck-select"><select id="{0}"><option>Birthday</option><option>Baby shower</option><option>Christening</option><option>Wedding</option></select></span>'

def spec(part, title, body): return f'<section class="ck-spec" data-part="{part}">{H(title)}{body}</section>'

page = f'''<!DOCTYPE html>
<html lang="en" data-flavour="strawberry" id="top">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Piped Cake Set</title>
<link rel="stylesheet" href="cake.css">
<script src="assets/letters.js"></script>
<script src="cake.js" defer></script>
</head>
<body>
{nav("Cakes", "Main")}
<main data-part="home">
  <section class="ck-hero" data-part="hero" aria-label="A cake to turn and cut">
    <h1 class="ck-h1"><ck-lettering>Crafty</ck-lettering> <ck-lettering>Cakes</ck-lettering></h1>
    <ck-turntable class="ck-stage" spin="@SPIN@" cut="@CUT@" still="@STILL@"><img src="@STILL@" width="1040" height="1240" alt="Computer drawing of a six tier pink and cream cake with ruffles, bows and cherries"></ck-turntable>
    <div class="ck-hero__say"><p>Charmaine makes birthday, baby shower and wedding cakes.</p><button class="ck-btn" type="button" data-cut>Cut the cake</button></div>
    <div class="ck-hero__turn"><label for="turn">Turn the cake</label><input class="ck-range" id="turn" type="range" min="0" max="359" step="10" value="0" data-turn><p class="ck-hint" style="margin-left:0">You can drag the cake too. It’s a computer drawing.</p></div>
  </section>

  <section class="ck-tier ck-tier--1" id="cakes" data-flavour="vanilla">{S("shells")}
    <div style="padding-top:70px">{H("Her cakes")}
    <p>Charmaine posted these six between 2013 and 2014. Several of them are shaped like something other than a cake.</p>
    <div class="ck-chips" role="group" aria-label="Occasion" data-filter="shelf"><button class="ck-chip" value="all" aria-pressed="true">All six</button><button class="ck-chip" value="birthday" aria-pressed="false">Birthdays</button><button class="ck-chip" value="baby" aria-pressed="false">Baby showers</button><button class="ck-chip" value="christmas" aria-pressed="false">Christmas</button></div>
    <div class="ck-shelf" id="shelf">{her}</div></div>
  </section>

  <section class="ck-tier ck-tier--2" id="flavours" data-flavour="strawberry">{S("cut")}{S("swag")}
    <div class="ck-panel">{H("Flavours")}
      <p>These four come from her captions.</p>{tabs("h")}</div>
  </section>

  <section class="ck-tier ck-tier--3" id="order" data-flavour="pistachio">{S("drip")}
    <div class="ck-grid" style="align-items:start"><div><div id="orders">{H("Orders")}
      <p>This is sample text until Charmaine confirms how she takes orders.</p>
      <details class="ck-fold" open><summary>Send the date and the occasion</summary><div><p>Add the number of guests, and a photo if you have one in mind.</p></div></details>
      <details class="ck-fold"><summary>Agree on the design</summary><div><p>Charmaine replies with a drawing, the flavours and a quote.</p></div></details>
      <details class="ck-fold"><summary>Collect the cake</summary><div><p>Collect it on the day, or ask about delivery when you order.</p></div></details></div><div style="padding-top:76px"><blockquote class="ck-panel ck-quote"><p>This space is for a few sentences from Charmaine, in her own words.</p><footer>Sample note</footer></blockquote></div></div>
    <form class="ck-panel" novalidate>{H("Order a cake")}
      {field("o-name", "Your name", '<input id="o-name" autocomplete="name" data-need aria-describedby="o-name-e">', '<p class="ck-error" id="o-name-e" hidden>Enter your name.</p>')}
      {field("o-occ", "Occasion", SELECT.format("o-occ"))}
      <div class="ck-field"><label for="o-tiers">Tiers: <output id="o-tiers-v" for="o-tiers">3</output></label><input class="ck-range" id="o-tiers" type="range" min="1" max="6" value="3" data-output="o-tiers-v"></div>
      {field("o-note", "Description of the cake", '<textarea id="o-note" placeholder="Pink ruffles and a gold crown"></textarea>')}
      <button class="ck-btn" type="submit">Send the order</button><p role="status" style="margin:10px 0 0;font-weight:700"></p>
    </form></div>
  </section>
</main>

<div class="ck-tier ck-tier--3" id="styles" data-flavour="vanilla">{S("shells")}<div style="padding-top:70px">
{spec("card", "Styles", f'<p>These four are computer drawings of piped styles. Charmaine hasn’t baked them.</p><div class="ck-shelf ck-shelf--wide">{show}</div>')}
{spec("button", "Buttons", '<div class="ck-row"><button class="ck-btn" type="button">Order a cake</button><button class="ck-btn ck-btn--second" type="button">See the cakes</button><button class="ck-btn ck-btn--small" type="button">Add a tier</button><button class="ck-btn ck-btn--small ck-btn--second" type="button">Remove a tier</button><button class="ck-btn" type="button" disabled>Send the order</button></div><p>The same button at rest, hovered, focused and pressed:</p><div class="ck-row"><button class="ck-btn" type="button">Cut the cake</button><button class="ck-btn is-hover" type="button">Cut the cake</button><button class="ck-btn is-focus" type="button">Cut the cake</button><button class="ck-btn is-pressed" type="button">Cut the cake</button></div>')}
{spec("divider", "Borders", "".join(f"<h3>{n}</h3>{S(k)}<br>" for n, k in (("Shells", "shells"), ("Ruffled swags", "swag"), ("String work", "curtain"), ("Rope", "rope"), ("Cherry glaze", "drip"), ("Cut edge", "cut"))))}
{spec("heading", "Piped lettering", '<p>Each letter is a separate piece of icing, so a heading can say anything.</p><p class="ck-h1" style="max-width:none"><ck-lettering>Happy Birthday</ck-lettering></p><p class="ck-h2"><ck-lettering>Baby showers &amp; weddings</ck-lettering></p><p class="ck-h3"><ck-lettering>December 2026</ck-lettering></p>')}
{spec("nav", "Menu", f'<div class="ck-demo">{nav("Flavours", "Sample")}</div>')}
{spec("field", "Form fields", '<div class="ck-grid">' + field("f-1", "Phone number", '<input id="f-1" type="tel" placeholder="555 0100">') + field("f-2", "Occasion", SELECT.format("f-2")) + field("f-3", "Date", '<input id="f-3" value="Next Tuesdya" aria-invalid="true" aria-describedby="f-3e">', '<p class="ck-error" id="f-3e">Enter a date, such as March 14.</p>') + field("f-4", "Message on the cake", '<textarea id="f-4" placeholder="Happy Birthday, Ruby"></textarea>') + "</div>")}
{spec("choice", "Choices", '<div class="ck-grid"><fieldset><legend>Toppings</legend>' + "".join(f'<label class="ck-choice"><input type="checkbox"{c}><i></i>{t}</label>' for t, c in (("Cherries", " checked"), ("Sugar roses", ""), ("Pearls", " checked"))) + '</fieldset><fieldset><legend>Shape</legend>' + pick("radio", "shape", [("round", "Round"), ("heart", "Heart"), ("square", "Square")], 1) + '</fieldset><fieldset><legend>Extras</legend><label class="ck-choice ck-choice--switch"><input type="checkbox" role="switch" checked><i></i>Bow on the front</label><label class="ck-choice ck-choice--switch"><input type="checkbox" role="switch"><i></i>Candles</label></fieldset></div>')}
{spec("slider", "Slider", '<label class="ck-label" for="s-1">Guests: <output id="s-1v" for="s-1">40</output></label><input class="ck-range" id="s-1" type="range" min="10" max="150" step="5" value="40" data-output="s-1v">')}
{spec("tabs", "Tabs", tabs("c"))}
{spec("accordion", "Folding panels", '<details class="ck-fold" open><summary>Storage</summary><div><p>Sample text: keep a buttercream cake somewhere cool, and take it out an hour before you cut it.</p></div></details><details class="ck-fold"><summary>Allergies</summary><div><p>Sample text: list every allergy in the order form.</p></div></details>')}
{spec("progress", "Progress", '<div class="ck-progress" id="pg" role="progressbar" aria-label="Border piped" aria-valuemin="0" aria-valuemax="100" aria-valuenow="60" style="--v:.6"><i></i></div><button class="ck-btn ck-btn--small" type="button" data-pipe="pg">Pipe more shells</button>')}
{spec("badge", "Badges", '<div class="ck-row"><span class="ck-badge">Baby shower</span><span class="ck-badge ck-badge--cherry">Wedding</span><span class="ck-badge ck-badge--topped">Birthday</span></div>')}
{spec("quote", "Quote", '<div style="padding-top:44px;max-width:560px"><blockquote class="ck-panel ck-quote"><p>A customer’s words will go here, with their permission.</p><footer>Sample quote</footer></blockquote></div>')}
{spec("surface", "Icings", '<fieldset><legend>Page icing</legend>' + pick("radio", "flavour", [("strawberry", "Strawberry"), ("vanilla", "Vanilla"), ("butter", "Butter"), ("pistachio", "Pistachio")]) + '</fieldset><ul class="ck-swatches">' + "".join(f'<li><div style="{st}">{inner}</div><span>{n}</span></li>' for n, st, inner in (
  ("Strawberry buttercream", "--c:#f9c3cc", ""), ("Vanilla buttercream", "--c:#fff0db", ""), ("Lemon butter icing", "--c:#fce6a8", ""), ("Pistachio icing", "--c:#d3e0b9", ""),
  ("Piped shells", "background-blend-mode:normal;background:url(assets/row.webp) 0 0/auto 44px round", ""), ("Pink shells", "background-blend-mode:normal;background:url(assets/row-pink.webp) 0 0/auto 44px round", ""), ("Rope", "background-blend-mode:normal;background:url(assets/rope.webp) 0 0/170px 32px round", ""), ("Cherry glaze", "--c:#fff0db;align-items:start", S("drip")),
  ("Lemon sponge", "background-blend-mode:normal;background:url(assets/cut-lemon.webp) center/auto 100%", ""), ("Red velvet", "background-blend-mode:normal;background:url(assets/cut-velvet.webp) center/auto 100%", ""), ("Ruffles", "--c:#f9c3cc", S("swag")), ("String work", "--c:#f9c3cc", S("curtain")))) + "</ul>")}
{spec("footer", "Cake board", f'<div class="ck-demo">{footer}</div>')}
</div></div>
{footer}
</body>
</html>
'''
import glob
sp = len(glob.glob(f"{HERE}/assets/spin_*.webp")); ct = ",".join(str(int(f[-7:-5])) for f in sorted(glob.glob(f"{HERE}/assets/cut_*.webp")))
open(f"{HERE}/index.html", "w").write(page.replace("@STILL@", STILL).replace("@SPIN@", str(sp or 1)).replace("@CUT@", ct))
print("spin", sp, "cut", ct)
