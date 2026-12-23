/* pages.js: one function per route. Each returns { title, cream, html, after(root) }. */
window.CC = window.CC || {};
(() => {
  const { h, btn, tier, lip, pic, card, sculpt } = CC, chain = (...parts) => parts.map(([c, body, cls], i) => tier(c, body, { cls, next: parts[i + 1] || i === parts.length - 1 })).join('');
  const LEAD = ['gramophone', 'crown-on-a-pillow', 'airbrushed-daisies', 'stripes-and-sugar-flowers', 'masquerade-mask', 'carnival-big-top'];
  let hero;
  const LOADS = [['Chalk', '#f7f2e6,#f3c95c', 'chalk'], ['Butter', '#f6cc5e,#ee9a3a', 'butter'], ['Persimmon', '#ee5a2c,#f7a23f', 'persimmon'], ['Cornflower', '#7f9cec,#f7f2e6', 'cornflower']];
  const heroHTML = () => `<ck-relief id="top" label="A computer-made sample cake with three tilted tiers, buttercream flowers and torn wafer paper sails, on a blue buttercream wall">
    <picture><source media="(max-width: 619px)" srcset="kit/assets/hero_tall.webp"><img src="kit/assets/hero.webp" alt="" width="2400" height="1500" fetchpriority="high"></picture>
    <div class="ck-blade" aria-hidden="true">${document.getElementById('blade').innerHTML}</div><div class="ck-relief__in"><div class="ck-relief__text">${h('Cakes by Charmaine', 'xl', 1)}
    <div><div class="ck-relief__plate ck-stroke ck-stroke--b ck-tint-butter"><p>Tiered and sculpted cakes, decorated in fondant and sugar flowers.</p></div></div>${btn('See the cakes', { href: '#/cakes' })}</div>
    <div class="ck-relief__tools ck-stroke ck-stroke--long ck-tint-chalk"><p class="ck-vh" data-help>Your pointer carries the lamp. Drag to spread buttercream. On a keyboard, the arrow keys move the lamp; Space puts the knife down, and Space again lifts it.</p><p class="ck-relief__cue">Drag on the picture to spread buttercream.</p><fieldset class="ck-loads"><legend class="ck-vh">Buttercream colour</legend>${LOADS.map(([t, c, k], i) => `<label class="ck-load"><input type="radio" name="ck-load" data-cream="${c}"${i ? '' : ' checked'}><span class="ck-stroke ck-tint-${k}"><i></i></span><span class="ck-vh" style="transform:none">${t}</span></label>`).join('')}</fieldset>${btn('Scrape it clean', { tint: 'butter', small: 1, shape: 'ck-stroke--b', attr: 'data-wipe' })}</div></div></ck-relief>`;

  CC.PAGES = {
    '': () => ({
      title: 'Crafty Cakes', cream: ['#f8f0de', '#f3cf78'],
      html: `<div id="hero-slot"></div>${lip('indigo')}` + chain(
        ['chalk', `${h('Her cakes', 'l', 2, 'cherry')}<ul class="cards cards--lead">${LEAD.map(s => card(CC.bySlug(s))).join('')}</ul><p class="more">${btn('See all the cakes', { href: '#/cakes', tint: 'butter' })}</p>`],
        ['blush', `${h('Sculpted designs', 'l', 2, 'cherry')}<p class="lead">Computer-made samples of what a cake can be shaped into.</p><div class="ck-gallery ck-gallery--home">${['bloom', 'swell', 'drape', 'moon', 'sail'].map(k => sculpt(k)).join('')}</div>`],
        ['butter', `<div class="split"><div>${h('Flavours', 'l', 2, 'cherry')}<p class="lead">Choose a sponge, a filling and an icing, and look at the slice.</p>${btn('Build a slice', { href: '#/flavours' })}</div><div class="split__pic" data-slice></div></div>`],
        ['chalk', `<div class="split split--flip"><div>${h('Orders', 'l', 2, 'cherry')}<p class="lead">The order form draws your cake while you choose the size, the colours and the message.</p>${btn('Order a cake', { href: '#/order' })}</div><div class="split__pic" data-cake></div></div>`]),
      after(root) {
        const slot = root.querySelector('#hero-slot'); if (!hero) { const t = document.createElement('template'); t.innerHTML = heroHTML(); hero = t.content.firstElementChild; } slot.replaceWith(hero);
        root.querySelector('[data-slice]').innerHTML = CC.slice({ sponge: 'vanilla', filling: 'raspberry', icing: 'chalk' });
        root.querySelector('[data-cake]').innerHTML = CC.cake({ tiers: 3, finish: 'strokes', colour: 'sky', second: 'chalk', flowers: 'persimmon', message: 'Happy birthday' });
      }
    }),
    cakes: () => {
      const count = (k, v) => CC.CAKES.filter(c => c[k] === v).length, chips = (k, all, vals) => `<fieldset class="chips"><legend class="ck-vh">${k}</legend>${[['', all], ...vals.map(v => [v, v])].map(([v, t], i) => `<label class="chip ck-stroke ${i % 2 ? 'ck-stroke--b' : ''}"><input type="radio" name="${k}" value="${v}"${v ? '' : ' checked'}><span class="t">${t}${v ? ` <small>${count(k, v)}</small>` : ''}</span></label>`).join('')}</fieldset>`;
      return {
        title: 'Cakes', cream: ['#f7c3a2', '#f8efdc'],
        html: chain(['chalk', `${h('Cakes', 'xl', 1, 'cherry')}<p class="lead">Fifty-four cakes Charmaine made between 2013 and 2015. Each photograph is redrawn here in frosting.</p><form class="filters" data-filters>${chips('occasion', 'Every occasion', ['Birthday', 'Baby shower', 'Christening', 'Wedding'])}${chips('shape', 'Every shape', ['Sculpted', 'Tiered', 'Single tier'])}</form><p class="count" role="status"></p><ul class="cards cards--all">${CC.CAKES.map(c => card(c, 2)).join('')}</ul>`, 'first']),
        after(root) {
          const f = root.querySelector('[data-filters]'), cards = [...root.querySelectorAll('.card')], n = root.querySelector('.count');
          const go = () => { const d = new FormData(f), a = d.get('occasion'), b = d.get('shape'); let k = 0; cards.forEach(c => { const on = (!a || c.dataset.occasion === a) && (!b || c.dataset.shape === b); c.hidden = !on; k += on; }); n.textContent = k ? `${k} ${k === 1 ? 'cake' : 'cakes'}` : 'No cakes match. Choose another occasion or shape.'; };
          f.addEventListener('change', go); go();
        }
      };
    },
    cake: slug => {
      const i = CC.CAKES.findIndex(c => c.slug === slug), c = CC.CAKES[i]; if (!c) return CC.PAGES.lost();
      const p = CC.CAKES[(i + CC.CAKES.length - 1) % CC.CAKES.length], x = CC.CAKES[(i + 1) % CC.CAKES.length], same = CC.CAKES.filter(o => o !== c && (o.shape === c.shape) && (o.occasion === c.occasion)).slice(0, 3);
      const month = new Date(c.date + 'T12:00').toLocaleDateString('en-GB', { month: 'long', year: 'numeric' });
      return {
        title: c.name, cream: ['#a4baf2', '#f8f2e4'],
        html: chain(['chalk', `<div class="detail"><div class="detail__pic"><div class="ck-frame">${pic(`assets/cakes/${c.id}.webp`, CC.alt(c), c.w, c.h, { lazy: false })}</div></div><div class="detail__text">${h(c.name, 'l', 1, 'cherry')}<dl class="facts">${[['Occasion', c.occasion], ['Shape', c.shape], ['Tiers', c.tiers > 1 ? c.tiers : ''], ['Colours', c.colours.join(', ')], ['Posted', month]].filter(r => r[1]).map(([a, b]) => `<div><dt>${a}</dt><dd>${b}</dd></div>`).join('')}</dl><h2 class="ck-title">Details</h2><ul class="dabs">${c.details.map(d => `<li>${d}</li>`).join('')}</ul><p>${btn('Order one like this', { attr: `data-like="${c.slug}"` })}</p><figure class="photo"><div class="ck-frame"><img src="assets/photos/${c.id}.jpg" alt="Charmaine's photograph of the ${CC.esc(c.name.toLowerCase())} cake" width="220" height="220"></div><figcaption>Her photograph. The large picture is drawn from it.</figcaption></figure></div></div><nav class="pager" aria-label="More cakes">${btn(p.name, { href: '#/cakes/' + p.slug, tint: 'chalk', attr: `aria-label="Previous cake: ${CC.esc(p.name)}"` })}${btn('All cakes', { href: '#/cakes', tint: 'butter', shape: 'ck-stroke--b' })}${btn(x.name, { href: '#/cakes/' + x.slug, tint: 'chalk', attr: `aria-label="Next cake: ${CC.esc(x.name)}"` })}</nav>`, 'first'],
          ...(same.length ? [['butter', `${h('Similar cakes', 'l', 2, 'cherry')}<ul class="cards cards--three">${same.map(s => card(s)).join('')}</ul>`]] : [])),
        after(root) { root.querySelector('[data-like]').addEventListener('click', () => { CC.order.set({ like: c.slug, occasion: CC.OCCASIONS.includes(c.occasion) ? c.occasion : CC.order.get().occasion, tiers: c.tiers, step: 0 }); location.hash = '#/order'; }); }
      };
    },
    flavours: () => ({
      title: 'Flavours', cream: ['#62351c', '#8a5230'], cut: true,
      html: chain(['butter', `${h('Flavours', 'xl', 1, 'cherry')}<p class="lead">Build a slice. It goes into your order as you choose it.</p><div class="builder"><div class="builder__pic" data-pic></div><form class="ck-slab builder__form" data-slice-form>${CC.swatches('sponge', CC.SPONGES, CC.order.get().sponge, 'Sponge')}${CC.swatches('filling', CC.FILLINGS, CC.order.get().filling, 'Filling')}${CC.swatches('icing', CC.COLOURS, CC.order.get().icing, 'Icing')}</form></div><p class="center">${btn('Use this slice in an order', { href: '#/order' })}</p><p class="ck-hint center">Sample flavours, until Charmaine sends her list.</p>`, 'first'],
        ['chalk', `${h('Ways to finish a cake', 'l', 2, 'cherry')}<div class="finishes">${[['strokes', 'persimmon', 'Buttercream laid on with a palette knife, so every pull of the blade shows.'], ['smooth', 'mint', 'A smooth coat with a string of pearls round the foot.'], ['petals', 'lilac', 'Rows of buttercream petals, pressed and pulled one at a time.']].map(([k, c, d]) => `<article><div data-finish="${k},${c}"></div><h3 class="ck-title">${CC.FINISHES[k]}</h3><p>${d}</p></article>`).join('')}</div>`]),
      after(root) {
        const f = root.querySelector('[data-slice-form]'), p = root.querySelector('[data-pic]'), draw = () => { p.innerHTML = CC.slice(CC.order.get()); }; draw(); f.addEventListener('change', e => { CC.order.set({ [e.target.name]: e.target.value }); draw(); });
        root.querySelectorAll('[data-finish]').forEach(d => { const [finish, colour] = d.dataset.finish.split(','); d.innerHTML = CC.cake({ tiers: 1, finish, colour, flowers: 'none' }); });
      }
    }),
    order: () => ({
      title: 'Order a cake', cream: ['#f4764a', '#f79a66'],
      html: chain(['blush', `${h('Order a cake', 'xl', 1, 'cherry')}<div class="order"><div class="order__pic"><div data-pic></div><div class="cutter" data-cut hidden></div></div><form class="order__form" novalidate><div class="shells" role="progressbar" aria-label="Order progress" aria-valuemin="1" aria-valuemax="6"><i></i><b></b></div><p class="order__at" role="status"></p><div class="ck-slab"><h2 class="ck-title ck-title--big" tabindex="-1"></h2><div data-step></div></div><div class="order__nav"></div></form></div>`, 'first']),
      after(root) {
        const O = CC.order, form = root.querySelector('form'), step = root.querySelector('[data-step]'), pic = root.querySelector('[data-pic]'), bar = root.querySelector('.shells'), title = root.querySelector('.ck-title--big'), nav = root.querySelector('.order__nav'), cut = root.querySelector('[data-cut]');
        const draw = () => { pic.innerHTML = CC.cake(O.get()); const m = step.querySelector('[data-mini]'); if (m) m.innerHTML = pic.innerHTML.replaceAll('arc"', 'arc2"'); };
        const show = (i, focus) => {
          O.set({ step: i }); title.textContent = CC.STEPS[i]; step.innerHTML = CC.stepBody(i); bar.setAttribute('aria-valuenow', i + 1); bar.style.setProperty('--v', (i + 1) / 6); root.querySelector('.order__at').textContent = `Step ${i + 1} of 6`;
          nav.innerHTML = (i ? btn('Back', { tint: 'chalk', attr: 'data-back' }) : '') + (i < 5 ? btn('Continue', { attr: 'data-next' }) : btn('Cut the cake', { attr: 'data-done' })); const g = step.querySelector('#o-guests'); if (g) { const out = step.querySelector('output'), f = () => { g.parentElement.style.setProperty('--v', (g.value - g.min) / (g.max - g.min)); out.textContent = g.value; }; g.addEventListener('input', f); f(); }
          draw(); if (focus) { title.focus({ preventScroll: true }); if (form.getBoundingClientRect().top < 0 || innerWidth < 900) form.scrollIntoView({ block: 'start', behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' }); }
        };
        form.addEventListener('input', e => { const { name, value } = e.target; if (!name) return; O.set({ [name]: name === 'guests' || name === 'tiers' ? +value : value }); if (name === 'guests') { const t = CC.tiersFor(+value); O.set({ tiers: t }); const r = form.querySelector(`[name=tiers][value="${t}"]`); if (r) r.checked = true; } if (['sponge', 'filling'].includes(name)) step.querySelector('.mini').innerHTML = CC.slice(O.get()); if (e.target.getAttribute('aria-invalid') === 'true') { e.target.setAttribute('aria-invalid', false); form.querySelector(`#${e.target.id}-error`).hidden = true; } if (name === 'occasion') form.querySelector('#occasion-error').hidden = true; if (['guests', 'tiers', 'finish', 'colour', 'second', 'flowers', 'message'].includes(name)) draw(); });
        form.addEventListener('submit', e => { e.preventDefault(); nav.querySelector('[data-next],[data-done]')?.click(); });
        form.addEventListener('click', async e => {
          const i = O.get().step; if (e.target.closest('[data-unlike]')) { O.set({ like: '' }); show(0); } if (e.target.closest('[data-back]')) show(i - 1, true); if (e.target.closest('[data-next]') && CC.stepOk(i, form)) show(i + 1, true);
          if (e.target.closest('[data-done]')) {
            const bad = [0, 4].find(s => { const d = document.createElement('div'); d.innerHTML = CC.stepBody(s); return !CC.stepOk(s, d); }); if (bad !== undefined) { show(bad, true); CC.stepOk(bad, form); return; }
            nav.innerHTML = ''; if (innerWidth < 900) root.querySelector('.order__pic').scrollIntoView({ block: 'center' }); pic.hidden = true; cut.hidden = false; await CC.cut(cut, O.get()); title.textContent = 'Order ready'; bar.style.setProperty('--v', 1); root.querySelector('.order__at').textContent = 'All six steps are done'; nav.innerHTML = btn('Save the summary', { attr: 'data-save' }) + btn('Start another order', { tint: 'chalk', attr: 'data-new' }); title.focus({ preventScroll: true });
          }
          if (e.target.closest('[data-save]')) { const a = document.createElement('a'); a.href = URL.createObjectURL(new Blob([`${CC.NAME}: order summary\n\n` + O.lines().map(l => l.join(': ')).join('\n') + '\n'], { type: 'text/plain' })); a.download = 'cake-order.txt'; a.click(); setTimeout(() => URL.revokeObjectURL(a.href), 4000); }
          if (e.target.closest('[data-new]')) { O.reset(); cut.hidden = true; pic.hidden = false; show(0, true); }
        });
        show(Math.min(5, O.get().step || 0));
      }
    }),
    about: () => ({
      title: 'About', cream: ['#f8f0de', '#f7c3a2'],
      html: chain(['blush', `<div class="split"><div>${h('About Charmaine', 'xl', 1, 'cherry')}<p class="lead">Charmaine started posting her cakes in September 2013. Two years later there were more than fifty.</p></div><div class="split__pic"><div class="ck-frame">${pic('assets/cakes/056.webp', CC.alt(CC.CAKES.find(c => c.id === '056')), ...(c => [c.w, c.h])(CC.CAKES.find(c => c.id === '056')), { lazy: false })}</div></div></div>`, 'first'],
        ['chalk', `${h('Two years of cakes', 'l', 2, 'cherry')}<ol class="years">${[['056', 'September 2013', 'The first cake she posted: white fondant, a loop bow and cut scrolls.'], ['025', '2014', 'Four striped tiers with a run of sugar flowers down one side.'], ['036', 'March 2014', 'A crown that stands on its own, on a pillow of blue fondant.'], ['009', 'April 2015', 'A full-size mask on three tiers, with lace, pearls and feathers.'], ['005', 'June 2015', 'A gramophone with a painted wood case, a record and a light-up panel.']].map(([id, t, d]) => { const c = CC.CAKES.find(x => x.id === id); return `<li class="card"><a href="#/cakes/${c.slug}"><div class="ck-frame">${pic(`assets/cakes/${id}.webp`, CC.alt(c), c.w, c.h)}</div><h3 class="ck-title">${t}</h3><p>${d}</p></a></li>`; }).join('')}</ol>`],
        ['butter', `${h('Her story', 'l', 2, 'cherry')}<div class="ck-slab"><p>This space is for Charmaine: how she learned, where she bakes, and a photograph of her at work.</p></div>`])
    }),
    care: () => ({
      title: 'Cake care', cream: ['#cfe6d2', '#f8f0de'],
      html: chain(['sky', `${h('Cake care', 'xl', 1, 'cherry')}<p class="lead">Sample answers. Charmaine will replace them with her own.</p><div class="ck-slab ck-acc">${CC.CARE.map(([q, a], i) => `<details${i ? '' : ' open'}><summary><span>${q}</span></summary><p>${a}</p></details>`).join('')}</div>`, 'first'])
    }),
    contact: () => ({
      title: 'Contact', cream: ['#f6cc5e', '#f0a23e'],
      html: chain(['butter', `${h('Contact', 'xl', 1, 'cherry')}<div class="split split--top"><form class="ck-slab" data-contact novalidate>${CC.field('c-name', 'Name', '<input id="c-name" autocomplete="name" required aria-describedby="c-name-error">', { error: 'Enter your name.' })}${CC.field('c-reach', 'Phone or email', '<input id="c-reach" required aria-describedby="c-reach-error">', { error: 'Enter a phone number or an email address.' })}${CC.field('c-say', 'Message', '<textarea id="c-say" required aria-describedby="c-say-error"></textarea>', { error: 'Write a message.' })}<p>${btn('Send the message', { attr: 'data-send' })}</p><p role="status" class="sent"></p></form><div><h2 class="ck-title">Kitchen details</h2><dl class="facts">${['Phone', 'Email', 'Area', 'Collection'].map(t => `<div><dt>${t}</dt><dd>To be added</dd></div>`).join('')}</dl><p>For a cake with a date, the order form asks everything at once.</p>${btn('Order a cake', { href: '#/order', tint: 'chalk' })}</div></div>`, 'first']),
      after(root) {
        const f = root.querySelector('[data-contact]'), go = e => { e.preventDefault(); let first; f.querySelectorAll('[required]').forEach(i => { const bad = !i.value.trim(); i.setAttribute('aria-invalid', bad); f.querySelector(`#${i.id}-error`).hidden = !bad; if (bad) first ??= i; }); first?.focus(); f.querySelector('.sent').textContent = first ? '' : 'This is a sample form, so nothing was sent.'; };
        f.addEventListener('submit', go); f.querySelector('[data-send]').addEventListener('click', go);
      }
    }),
    lost: () => ({ title: 'Page not found', cream: ['#f8f0de', '#f3cf78'], html: chain(['persimmon', `${h('Page not found', 'xl', 1, 'chalk')}<p class="lead">Somebody ate this page.</p>${btn('See the cakes', { href: '#/cakes', tint: 'butter' })}`, 'first']) })
  };
})();
