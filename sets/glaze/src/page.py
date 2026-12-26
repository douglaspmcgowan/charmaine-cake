"""Writes ../index.html. Kept as a script so repeated markup stays in step."""
import pathlib
here = pathlib.Path(__file__).resolve().parent.parent
def L(t, tag='h2', g='cassis', plain=False, cls=None):
    return f'<{tag} class="{cls or "ck-"+tag}"><ck-letters glaze="{g}"{" plain" if plain else ""}>{t}</ck-letters></{tag}>'
hers = [('005', 'Gramophone', 'An 80th birthday cake with a painted wood grain, a record, a tone arm and a panel that lights up.'),
        ('017', 'Stiletto', 'A black birthday cake with a gold rope border and a full-size high heel standing on top.'),
        ('036', 'Crown on a pillow', 'A blue quilted pillow with gold cord and tassels, made for a first birthday.'),
        ('003', 'Brunch hat', 'A domed hat with brown dots, rolled roses and a wavy gold brim.'),
        ('015', 'Christmas ornament', 'A red sphere with white snowflakes, a gold ring and a gold cap.'),
        ('004', 'Sugar skull', 'A birthday cake carved as a face, with flowers and fine lines cut from fondant.')]
W = {"004": 184, "005": 152}
card = lambda h: f'''<article class="ck-card ck-frame"><img src="assets/hers/{h[0]}.webp" width="{W.get(h[0], 220)}" height="220" alt="{h[1]} cake by Charmaine" loading="lazy"><h3 class="ck-h3">{h[1]}</h3><p>{h[2]}</p></article>'''
show = [('point', 'Heart', 'A faceted raspberry heart standing on one thread of glaze.', 'rasp'),
        ('drift', 'Floating slices', 'Vanilla sponge, raspberry and cream under a cocoa glaze, cut into five layers that hang apart.', 'cassis'),
        ('gyre', 'Rings', 'Three rings in passionfruit, raspberry and milk glaze, with a cassis drop in the centre.', 'passion'),
        ('cairn', 'Stones', 'Pistachio, milk and passionfruit stones, balanced from the largest to the smallest.', 'cassis')]
def cake(s, tag='h3'): return f'''<figure class="ck-show ck-show--{s[3]}"><div class="ck-frame"><ck-cake name="{s[0]}"><img src="assets/{s[0]}.webp" width="720" height="900" alt="{s[2]}" loading="lazy"></ck-cake></div><figcaption><{tag} class="ck-h3">{s[1]}</{tag}><p>{s[2]}</p></figcaption></figure>'''
def nav(pre): return f'''<header class="ck-nav"><div class="ck-nav__in"><a class="ck-nav__name" href="#top">Crafty Cakes</a>
<button class="ck-pill ck-nav__toggle" type="button" aria-expanded="false" aria-controls="{pre}-menu" data-menu>Menu</button>
<nav class="ck-nav__list" id="{pre}-menu" aria-label="{'Main' if pre == 'n1' else 'Example'}"><ul><li><a href="#top" aria-current="page">Home</a></li><li><a href="#cakes">Cakes</a></li><li><a href="#flavours">Flavours</a></li><li><a href="#about">About</a></li></ul></nav>
<a class="ck-btn ck-btn--small" href="#order">Order a cake</a></div></header>'''
stills = ''.join(f'<picture{" hidden" if i else ""}><source media="(max-aspect-ratio: 3/4)" srcset="assets/hero{i+1}-tall.webp"><img src="assets/hero{i+1}.webp" width="1440" height="900" alt="{a}"{"" if not i else " loading=lazy"}></picture>' for i, a in enumerate([
    'A tall glazed cake in a dark room. A marbled cassis globe rests on a thread of milk glaze, which splashes over a raspberry base while a passionfruit ribbon climbs around it.',
    'Close view of milk glaze splashing up around the thread that holds the globe.', 'Close view of the cassis globe, with a crown of milk glaze and a gold pearl above it.']))
sw = [('cassis', 'Cassis glaze'), ('rasp', 'Raspberry glaze'), ('passion', 'Passionfruit glaze'), ('milk', 'Milk glaze'), ('pist', 'Pistachio glaze'), ('cocoa', 'Cocoa glaze'), ('mousse', 'Mousse'), ('velvet', 'Velvet spray'), ('sponge', 'Sponge'), ('crunch', 'Praline crunch'), ('gelee', 'Raspberry jelly'), ('gold', 'Gold leaf')]
swatch = lambda n, t: f'<div><div class="ck-frame"><span class="ck-swatch" style="background-image:url(assets/sw-{n}.webp)"></span></div><p>{t}</p></div>'
def field(id, label, ctl, note='', err=False, sel=False):
    return f'<div class="ck-field{" ck-field--error" if err else ""}"><label for="{id}">{label}</label><span class="ck-frame{" ck-select" if sel else ""}">{ctl}</span>{f"<p class=ck-field__note id={id}-note>{note}</p>" if note else ""}</div>'
form = lambda p: ('<form novalidate><div class="ck-grid">' + field(p+'name', 'Your name', f'<input id="{p}name" type="text" autocomplete="name">')
  + field(p+'occasion', 'Occasion', f'<select id="{p}occasion"><option>Birthday</option><option>Wedding</option><option>Baby shower</option><option>Christening</option></select>', sel=True) + '</div>'
  + field(p+'note', 'The cake you want', f'<textarea id="{p}note" placeholder="Two tiers with a bow, for forty people"></textarea>'))
part = lambda n, t, body, wrap=True: f'<section class="ck-tier ck-part" data-part="{n}" aria-label="{t}"><div class="ck-wrap">{L(t, "h2", {"button":"rasp","card":"cassis","divider":"passion"}.get(n, "cassis"), True, "ck-h2")}{body}</div></section>'
html = f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Crafty Cakes Glaze</title>
<meta name="description" content="Cakes by Charmaine, shown on a page made of mousse and mirror glaze."><meta name="theme-color" content="#f2dabd">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Albert+Sans:wght@400;600;700&amp;family=Shrikhand&amp;display=swap">
<link rel="stylesheet" href="cake.css"><script src="cake.js" defer></script></head>
<body><a class="ck-skip" href="#cakes">Skip to the cakes</a><div class="ck-page" id="top">
<main class="ck-home" data-part="home">
{nav('n1')}
<section class="ck-room" data-part="hero" data-track aria-label="Glazed cake"><div class="ck-room__pin">
<ck-stage id="stage">{stills}</ck-stage>
<div class="ck-room__words">{L("Crafty Cakes", 'h1', 'passion')}<p>She makes fondant cakes in the shape of hats, high heels, record players and crowns.</p><a class="ck-btn" href="#cakes">See the cakes</a></div>
<div class="ck-room__tools"><div class="ck-dots" role="group" aria-label="Camera position"><button class="ck-dot" type="button" aria-label="Show the whole cake" aria-pressed="true" data-view="0"></button><button class="ck-dot" type="button" aria-label="Show the splash" aria-pressed="false" data-view="1"></button><button class="ck-dot" type="button" aria-label="Show the globe" aria-pressed="false" data-view="2"></button></div>
<div class="ck-row" data-live hidden><button class="ck-btn ck-btn--milk ck-btn--small" type="button" data-turn>Turn the cake</button><button class="ck-btn ck-btn--milk ck-btn--small" type="button" data-pour>Pour the glaze</button></div></div>
</div></section>
<div class="ck-divider ck-divider--piped"></div>
<section class="ck-tier" id="cakes"><div class="ck-wrap">{L('Cakes')}<p>These six are Charmaine's own, taken from her Instagram page. The pictures are small because they come from a phone recording; full-size photos will replace them.</p>
<div class="ck-grid">{''.join(map(card, hers))}</div></div></section>
<div class="ck-divider ck-divider--cut"></div>
<section class="ck-tier ck-tier--cassis"><div class="ck-wrap">{L('Showpieces', g='passion')}<p>Charmaine didn't bake these four. They're computer drawings that show how a finished cake could be presented; the light on the glaze moves as you scroll.</p>
<div class="ck-grid ck-grid--pair">{''.join(map(cake, show))}</div></div></section>
<div class="ck-divider ck-divider--drip"></div>
<section class="ck-tier ck-after-drip" id="flavours"><div class="ck-wrap">{L('Flavours')}<p>This is a sample list until Charmaine confirms her own flavours.</p><div class="ck-swatches">{''.join(swatch(*s) for s in sw[:6])}</div></div></section>
<section class="ck-tier" id="order"><div class="ck-wrap">{L('Ordering', g='rasp')}<p>These steps are a sample too, and the form doesn't send anything yet.</p>
<ol class="ck-grid ck-steps"><li class="ck-frame"><h3 class="ck-h3">Request</h3><p>You send the date, the occasion and the number of guests.</p></li><li class="ck-frame"><h3 class="ck-h3">Design</h3><p>Charmaine replies with a drawing, the flavours and a price.</p></li><li class="ck-frame"><h3 class="ck-h3">Collection</h3><p>You pay the balance and pick up the cake in its box.</p></li></ol></div></section>
<div class="ck-divider ck-divider--drip ck-divider--milk" style="z-index:5"></div>
<section class="ck-tier ck-tier--cassis ck-after-drip" id="about"><div class="ck-wrap">{L('About Charmaine', g='milk')}<p>Charmaine posts her work on Instagram as cee_crafty_cakes. Between September 2013 and September 2015 she shared 56 cakes there, most of them for birthdays, baby showers and christenings.</p><p>Her own words will go here, along with the way she'd like people to reach her.</p><a class="ck-btn ck-btn--milk" href="#cakes">See the cakes</a></div></section>
</main>

<div class="ck-divider ck-divider--drip"></div>
<div class="ck-after-drip"></div>
{part('surface', 'Wet glaze', '<p>Drag across the glaze to smear it, or hold still to pour more. With a keyboard, use the arrow keys to move the knife and the space bar to pour.</p><div class="ck-frame" style="padding:16px;--rim:url(assets/frame-passion.webp)"><ck-smear id="smear" tabindex="0" role="application" aria-label="Wet glaze surface"></ck-smear></div><fieldset class="ck-row" style="border:0;padding:16px 0;margin:0"><legend class="ck-legend">Glaze on the knife</legend>' + ''.join(f'<label class="ck-choice"><input type="radio" name="pot" value="{v}"{" checked" if v=="passion" else ""}>{t}</label>' for v, t in [('passion','Passionfruit'),('rasp','Raspberry'),('cassis','Cassis'),('milk','Milk')]) + '</fieldset><button class="ck-btn ck-btn--small" type="button" data-smooth>Smooth the glaze</button><h3 class="ck-h3">Materials</h3><div class="ck-swatches">' + ''.join(swatch(*s) for s in sw) + '</div>')}
{part('button', 'Buttons', '<div class="ck-row"><button class="ck-btn" type="button">Order a cake</button><button class="ck-btn ck-btn--milk" type="button">See the cakes</button><button class="ck-btn ck-btn--small" type="button">Save the cake</button><button class="ck-btn ck-btn--milk ck-btn--small" type="button">Close the box</button></div><p>The next four show a pointer over the button, a press, keyboard focus and a button that is switched off. A button stays bare mousse until it can be used.</p><div class="ck-row"><button class="ck-btn is-hover" type="button">Light the glaze</button><button class="ck-btn is-down" type="button">Press the glaze</button><button class="ck-btn" type="button" style="outline:3px solid var(--ck-ink);outline-offset:5px;border-radius:30px">Focus the button</button><button class="ck-btn" type="button" disabled>Send the order</button></div>')}
{part('card', 'Catalog cards', '<div class="ck-grid ck-grid--four">' + ''.join(map(cake, show)) + '</div>')}
{part('divider', 'Borders between tiers', '<h3 class="ck-h3">Cassis drip</h3><div class="ck-divider ck-divider--drip" style="margin-bottom:24px"></div><h3 class="ck-h3">Passionfruit drip</h3><div class="ck-divider ck-divider--drip ck-divider--passion" style="margin-bottom:24px"></div><h3 class="ck-h3">Piped mousse</h3><div class="ck-divider ck-divider--piped" style="margin:0 0 28px"></div><h3 class="ck-h3">Cut edge</h3><div class="ck-divider ck-divider--cut" style="margin-bottom:28px"></div><h3 class="ck-h3">Cake board</h3><div class="ck-divider ck-divider--board"></div>')}
{part('heading', 'Headings', '<p>' + '</p><p>'.join(f'<ck-letters glaze="{g}" class="ck-h2">{t}</ck-letters>' for g, t in [('cassis','Wedding cakes'),('rasp','Birthday cakes'),('passion','Baby showers'),('pist','Christenings'),('cocoa','Cupcakes')]) + '</p><p>The glaze is drawn behind live text, so a heading can still be selected, searched, translated and read aloud.</p>')}
<section class="ck-part" data-part="nav" aria-label="Menu bar" style="padding-bottom:130px"><div class="ck-tier" style="padding-block:0 10px"><div class="ck-wrap">{L('Menu', plain=True)}</div></div>{nav('n2')}</section>
{part('field', 'Form fields', form('f') + '<div class="ck-grid">' + field('fmail','Email','<input id="fmail" type="email" value="charmaine.example" aria-invalid="true" aria-describedby="fmail-note">','Add the part after the @ sign.',True) + field('fdate','Date','<input id="fdate" type="date">') + '</div><button class="ck-btn" type="submit">Send the order</button></form>')}
{part('choice', 'Choices', '<div class="ck-grid"><fieldset style="border:0;margin:0;padding:0"><legend class="ck-legend">Extras</legend><label class="ck-choice"><input type="checkbox" checked>Gold leaf</label><label class="ck-choice"><input type="checkbox">Sugar flowers</label><label class="ck-choice"><input type="checkbox" disabled>Sparklers, unavailable</label></fieldset><fieldset style="border:0;margin:0;padding:0"><legend class="ck-legend">Tiers</legend><label class="ck-choice"><input type="radio" name="tiers">One tier</label><label class="ck-choice"><input type="radio" name="tiers" checked>Two tiers</label><label class="ck-choice"><input type="radio" name="tiers">Three tiers</label></fieldset><fieldset style="border:0;margin:0;padding:0"><legend class="ck-legend">Delivery</legend><label class="ck-choice"><input type="checkbox" role="switch" checked>Deliver the cake</label><label class="ck-choice"><input type="checkbox" role="switch">Add cupcakes</label></fieldset></div>')}
{part('slider', 'Sliders', '<div class="ck-grid"><div><label class="ck-legend" for="guests">Guests</label><input class="ck-slider" id="guests" type="range" min="10" max="150" step="5" value="60" data-unit="guests"><output for="guests">60 guests</output></div><div><label class="ck-legend" for="height">Cake height</label><input class="ck-slider" id="height" type="range" min="4" max="30" value="10" data-unit="inches"><output for="height">10 inches</output></div></div>')}
{part('tabs', 'Tabs', '<ck-tabs><div class="ck-tablist" role="tablist" aria-label="Occasions">' + ''.join(f'<button class="ck-pill ck-tab" type="button" role="tab" id="t{i}" aria-controls="p{i}" aria-selected="{"true" if i==0 else "false"}" tabindex="{0 if i==0 else -1}">{t}</button>' for i,t in enumerate(['Birthdays','Baby showers','Christenings','Holidays'])) + '</div>' + ''.join(f'<div role="tabpanel" id="p{i}" aria-labelledby="t{i}" tabindex="0"{" hidden" if i else ""}><p>{t}</p></div>' for i,t in enumerate(['Charmaine has posted a gramophone, a handbag, a game controller and a briefcase full of money.','These include a ruffled yellow cake, a two-tier gentleman with a moustache and a crib with a blanket.','The christening cakes include a closed Bible with booties and a blue carousel with white horses.','A red Christmas ornament with snowflakes is the only holiday cake so far.'])) + '</ck-tabs>')}
{part('accordion', 'Accordion', '<p>The answers are samples until Charmaine writes her own.</p><div class="ck-accordion">' + ''.join(f'<details{" open" if i==0 else ""}><summary class="ck-pill">{a}</summary><div class="ck-accordion__in"><p>{b}</p></div></details>' for i,(a,b) in enumerate([('Storage','Keep the cake in its box in the fridge, and take it out two hours before you serve it.'),('Allergies','Tell us about nuts, dairy, eggs and gluten when you send the order.'),('Cutting','Warm a long knife in hot water and wipe it after every slice.')])) + '</div>')}
{part('progress', 'Progress', '<p id="prlabel">Order form, step <span id="prn">2</span> of 4</p><div class="ck-progress" id="pr" role="progressbar" aria-labelledby="prlabel" aria-valuemin="0" aria-valuemax="4" aria-valuenow="2" style="--v:.5"></div><p></p><button class="ck-btn ck-btn--milk ck-btn--small" type="button" data-step>Pour the next step</button>')}
{part('badge', 'Badges', '<div class="ck-row" style="gap:22px 26px"><span class="ck-pill ck-badge ck-badge--rasp">Birthday</span><span class="ck-pill ck-badge ck-badge--passion">Two tiers</span><span class="ck-pill ck-badge ck-badge--cassis">Wedding</span><span class="ck-pill ck-badge ck-badge--milk">Vanilla</span><span class="ck-pill ck-badge">Draft</span><span class="ck-seal">Gold leaf</span></div>')}
{part('quote', 'Quotes', '<blockquote class="ck-quote"><p>A customer’s own words about their cake will go here.</p><footer>Sample quote, to be replaced by a customer</footer></blockquote>')}
<footer data-part="footer"><div class="ck-divider ck-divider--board"></div><div class="ck-footer"><div class="ck-footer__in"><div><p class="ck-h3">Crafty Cakes</p><p>Sample contact details will go here.</p></div><ul><li><a href="#cakes">Cakes</a></li><li><a href="#flavours">Flavours</a></li><li><a href="#order">Ordering</a></li><li><a href="#about">About</a></li></ul></div></div></footer>
</div>
<script>
document.addEventListener('DOMContentLoaded', () => {{
  const $ = (s) => document.querySelector(s), all = (s) => document.querySelectorAll(s), stage = $('#stage'), live = $('[data-live]');
  stage.addEventListener('view', (e) => all('[data-view]').forEach((b) => b.setAttribute('aria-pressed', b.dataset.view == e.detail)));
  all('[data-view]').forEach((b) => b.addEventListener('click', () => stage.go(+b.dataset.view)));
  new MutationObserver(() => {{ live.hidden = !stage.classList.contains('is-live'); }}).observe(stage, {{ attributes: true }});
  const pours = ['passion', 'pist', 'milk']; let n = 0;
  $('[data-pour]').addEventListener('click', () => stage.again(pours[n++ % 3]));
  $('[data-turn]').addEventListener('click', () => stage.turnBy(Math.PI / 3));
  $('[data-smooth]').addEventListener('click', () => $('#smear').reset());
  all('[name=pot]').forEach((r) => r.addEventListener('change', () => {{ $('#smear').glaze = r.value; }}));
  addEventListener('keydown', (e) => {{ if (e.key !== 'Escape') return; all('[data-menu][aria-expanded=true]').forEach((b) => {{ b.click(); b.focus(); }}); }});
  all('[data-menu]').forEach((b) => b.addEventListener('click', () => {{ const m = document.getElementById(b.getAttribute('aria-controls')); b.setAttribute('aria-expanded', m.classList.toggle('is-open')); }}));
  $('[data-step]').addEventListener('click', () => {{ const p = $('#pr'), v = +p.getAttribute('aria-valuenow') % 4 + 1; p.setAttribute('aria-valuenow', v); p.style.setProperty('--v', v / 4); $('#prn').textContent = v; }});
}});
</script></body></html>'''
(here / 'index.html').write_text(html)
