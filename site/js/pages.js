/* pages.js: one function per route. Each returns { title, html, after(root) }. */
window.CC = window.CC || {};
(() => {
  const { sec, h, btn, cake, tag, card, slot, esc } = CC, LEAD = ['025', '036', '031', '048', '034', '023', '047', '037'], byId = id => CC.CAKES.find(c => c.id === id);
  const foot = () => sec('board', `<p class="piped m" data-c="auto" data-done="1">${CC.NAME}</p><ul><li><a href="#/cakes">Cakes</a></li><li><a href="#/making">Making</a></li><li><a href="#/flavours">Flavours</a></li><li><a href="#/care">Care</a></li><li><a href="#/about">About</a></li><li><a href="#/contact">Contact</a></li><li><a href="#/order">Order a cake</a></li></ul><p>Custom cakes in fondant and buttercream. This is a sample site.</p>`, 'foot', 'footer');
  const STEPS = [
    ['cream', 'Bake', 'Each tier starts as three layers of sponge. The tops are trimmed flat, so the tiers stand straight.'],
    ['butter', 'Fill', 'Filling goes between the layers. The cake is chilled until it is firm enough to ice.'],
    ['apricot', 'Ice', 'A coat of buttercream goes on with a palette knife while the cake turns. It holds the crumbs in and evens out the sides.'],
    ['coral', 'Cover', 'Fondant is rolled into a thin sheet, laid over the tier, and smoothed down by hand.'],
    ['pink', 'Decorate', 'Stripes are cut and wrapped round each tier. Flowers are shaped by hand, one petal at a time.']
  ];
  const make = (lvl, first) => `<div class="make"><div class="make__cake">${slot('stages', 'Renderings of a striped cake being made, from bare sponge to sugar flowers', { turn: false })}</div>${STEPS.map(([g, t, d], i) => sec(g, `${i || !first ? '' : first}<div class="make__step stand" aria-hidden="true"></div><div class="make__words"><p class="step">Step ${i + 1} of 5</p>${h(t, 'l', lvl)}<p class="lead">${d}</p>${i === 4 ? `<p>${btn('Order a cake', { href: '#/order', tint: 'marigold' })}</p>` : ''}</div>`)).join('')}</div>`;
  const orderEnd = () => sec('blush', `<div class="split"><div>${h('Orders')}<p class="lead">The order form has six short steps. It builds a 3D model of your cake as you choose.</p><p>${btn('Order a cake', { href: '#/order', tint: 'marigold' })}</p></div><div class="stand">${slot('sample', 'A 3D model of a cake from the order form: three tiers with flowers and a message')}</div></div>`);

  CC.PAGES = {
    '': () => ({
      title: CC.NAME,
      html: sec('cobalt', `<div class="hero__text">${h('<span>Charmaine’s</span> <span>Cakes</span>', 'xxl', 1)}<p class="lead">Tiered and sculpted cakes by Charmaine, decorated in fondant and sugar flowers.</p><p class="row">${btn('See the cakes', { href: '#/cakes' })}${btn('Order a cake', { href: '#/order', tint: 'marigold' })}</p></div><div class="hero__cake stand">${slot('striped', 'A rendering of the black and white striped cake Charmaine made in 2014, with orange, yellow and blue sugar flowers')}</div>`, 'hero', 'section', 'data-back="#dfe4f3"')
        + sec('cream', `${h('Her cakes')}<p>The striped cake at the top is one she made in 2014, as a rendering. Drag it to turn it.</p><ul class="cards cards--lead">${LEAD.map((id, i) => card(byId(id), 3, i)).join('')}</ul><p class="row" style="margin-top:44px">${btn('See all the cakes', { href: '#/cakes', tint: 'marigold' })}</p>`)
        + make(3, h('The making of a cake', 'xl', 2)) + orderEnd() + foot()
    }),
    making: () => ({ title: 'The making of a cake', html: make(2, h('The making of a cake', 'xl', 1)) + foot() }),
    cakes: () => {
      const count = (k, v) => CC.CAKES.filter(c => c[k] === v).length, set = (k, all, vals) => `<fieldset><legend>${k[0].toUpperCase() + k.slice(1)}</legend>${CC.pick(k, [['', all], ...vals.map(v => [v, `${v}, ${count(k, v)}`])], '')}</fieldset>`;
      return {
        title: 'Cakes',
        html: sec('cream', `${h('Her cakes', 'xl', 1)}<p class="lead">Fifty-four cakes Charmaine made between 2013 and 2015. The pictures are renderings, modelled on her photographs.</p><form class="filters" data-filters>${set('occasion', 'All', ['Birthday', 'Baby shower', 'Christening', 'Wedding'])}${set('shape', 'All', ['Sculpted', 'Tiered', 'Single tier'])}</form><p class="found" role="status"></p><ul class="cards">${CC.CAKES.map((c, i) => card(c, 2, i)).join('')}</ul>`, '', 'section', 'data-back="#f0dccb" data-ombre="#fdf1cf,#fde2a0,#ffd0a0,#fdbd9f,#fbc6c2,#f6d3dc,#dcdcf0,#cfe4e4,#d3ead2,#eef0cf"') + foot(),
        after(root) {
          const f = root.querySelector('[data-filters]'), cards = [...root.querySelectorAll('.card')], n = root.querySelector('.found');
          const go = () => { const d = new FormData(f), a = d.get('occasion'), b = d.get('shape'); let k = 0; cards.forEach(c => { const on = (!a || c.dataset.occasion === a) && (!b || c.dataset.shape === b); c.hidden = !on; k += on; }); n.textContent = k ? `${k} ${k === 1 ? 'cake' : 'cakes'}` : 'No cakes match. Choose another occasion or shape.'; CC.reice?.(); };
          f.addEventListener('change', go); go();
        }
      };
    },
    cake: slug => {
      const i = CC.CAKES.findIndex(c => c.slug === slug), c = CC.CAKES[i]; if (!c) return CC.PAGES.lost();
      const p = CC.CAKES[(i + CC.CAKES.length - 1) % CC.CAKES.length], x = CC.CAKES[(i + 1) % CC.CAKES.length], same = CC.CAKES.filter(o => o !== c && o.shape === c.shape && o.occasion === c.occasion).slice(0, 4);
      const month = new Date(c.date + 'T12:00').toLocaleDateString('en-GB', { month: 'long', year: 'numeric' });
      return {
        title: c.name,
        html: sec(['cream', 'mint', 'blush'][i % 3], `<div class="detail"><div class="big stand">${cake(c.id, CC.alt(c))}</div><div data-row="phone">${h(c.name, 'l', 1)}<dl class="facts">${[['Occasion', c.occasion], ['Shape', c.shape], ['Tiers', c.tiers > 1 ? c.tiers : ''], ['Colours', c.colours.join(', ')], ['Posted', month], ['Details', c.details.join(', ').toLowerCase()]].filter(r => r[1]).map(([a, b]) => `<div><dt>${a}</dt><dd>${b}</dd></div>`).join('')}</dl><p>${btn('Order one like this', { attr: `data-like="${c.slug}"` })}</p></div></div><nav class="pager" data-row aria-label="More cakes">${btn('Previous cake', { href: '#/cakes/' + p.slug, tint: 'chalk', attr: `aria-label="Previous cake: ${esc(p.name)}"` })}${btn('All cakes', { href: '#/cakes', tint: 'chalk' })}${btn('Next cake', { href: '#/cakes/' + x.slug, tint: 'chalk', attr: `aria-label="Next cake: ${esc(x.name)}"` })}</nav>`)
          + (same.length ? sec('cream', `${h('Similar cakes')}<ul class="cards cards--lead">${same.map((s, i) => card(s, 3, i + 1)).join('')}</ul>`) : '') + foot(),
        after(root) { root.querySelector('[data-like]').addEventListener('click', () => { CC.order.set({ like: c.slug, occasion: CC.OCCASIONS.includes(c.occasion) ? c.occasion : CC.order.get().occasion, tiers: c.tiers, step: 0 }); location.hash = '#/order'; }); }
      };
    },
    flavours: () => ({
      title: 'Flavours',
      html: sec('butter', `<form data-slice-form><div>${h('Flavours', 'xl', 1)}<p class="lead">Choose a sponge and a filling. The tier below is cut open to show them, and the order form keeps your choice.</p></div><div class="pair">${CC.swatches('sponge', CC.SPONGES, CC.order.get().sponge, 'Sponge')}${CC.swatches('filling', CC.FILLINGS, CC.order.get().filling, 'Filling')}</div><p class="row" style="margin-top:34px">${btn('Order a cake', { href: '#/order', tint: 'orange' })}<span class="hint">Sample flavours, until Charmaine sends her list.</span></p></form>`, '', 'section', 'data-back="#f1dcc4"')
        + sec('cream', `<div class="cutface" data-slab="sponge" role="img"></div>`, 'opened') + foot(),
      after(root) { const cut = root.querySelector('.cutface'), show = () => { const o = CC.order.get(), a = CC.SPONGES[o.sponge], b = CC.FILLINGS[o.filling]; cut.dataset.c = a[1]; cut.dataset.c2 = b[1]; cut.setAttribute('aria-label', `The inside of the tier: three layers of ${a[0].toLowerCase()} sponge with ${b[0].toLowerCase()} between them`); }; show(); root.querySelector('form').addEventListener('change', e => { CC.order.set({ [e.target.name]: e.target.value }); show(); CC.reice(); }); }
    }),
    order: () => ({
      title: 'Order a cake',
      html: sec('coral', `<div class="order">${h('Order a cake', 'l', 1)}<div class="order__cake stand">${slot('order', 'A 3D model of the cake you are ordering')}</div><form novalidate data-row="phone"><div class="part"><p class="order__at" role="status"></p><h2 class="piped m" data-c="auto" data-done="1" tabindex="-1"></h2><div data-step class="panel__in"></div></div><div class="order__nav" style="margin-top:34px"></div></form></div>`, 'tall') + foot(),
      after(root) {
        const O = CC.order, form = root.querySelector('form'), step = root.querySelector('[data-step]'), title = root.querySelector('.part h2'), nav = root.querySelector('.order__nav'), at = root.querySelector('.order__at'), LOOK = ['tiers', 'finish', 'colour', 'second', 'flowers', 'message', 'sponge', 'filling'];
        const show = (i, focus) => {
          O.set({ step: i }); title.textContent = CC.STEPS[i]; step.innerHTML = CC.stepBody(i); at.textContent = `Step ${i + 1} of 6`; nav.innerHTML = (i ? btn('Back', { tint: 'chalk', attr: 'data-back' }) : '<span></span>') + (i < 5 ? btn('Continue', { tint: 'marigold', attr: 'data-next' }) : btn('Finish and cut the cake', { tint: 'marigold', attr: 'data-finish' })); CC.reice?.();
          if (focus) { title.focus({ preventScroll: true }); if (form.getBoundingClientRect().top < 0 || innerWidth <= 900) form.scrollIntoView({ block: 'start', behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' }); }
        };
        const guests = v => { v = Math.min(180, Math.max(10, v || 10)); const t = CC.tiersFor(v); O.set({ guests: v, tiers: t }); const r = form.querySelector(`[name=tiers][value="${t}"]`); if (r) r.checked = true; CC.rebuild(); };
        form.addEventListener('input', e => { const { name, value } = e.target; if (!name) return; if (name === 'guests') guests(+value); else O.set({ [name]: name === 'tiers' ? +value : value }); if (e.target.getAttribute('aria-invalid') === 'true') { e.target.setAttribute('aria-invalid', false); form.querySelector(`#${e.target.id}-error`).hidden = true; } if (name === 'occasion') form.querySelector('#occasion-error').hidden = true; if (LOOK.includes(name)) CC.rebuild(name === 'message' ? 260 : 0); CC.reice(); });
        form.addEventListener('submit', e => { e.preventDefault(); nav.querySelector('[data-next],[data-finish]')?.click(); });
        form.addEventListener('click', async e => {
          const i = O.get().step, by = e.target.closest('[data-by]'); if (by) { const g = form.querySelector('#o-guests'); guests(+g.value + +by.dataset.by); g.value = O.get().guests; CC.reice(); } if (e.target.closest('[data-unlike]')) { O.set({ like: '' }); show(0); } if (e.target.closest('[data-back]')) show(i - 1, true); if (e.target.closest('[data-next]')) CC.stepOk(i, form) ? show(i + 1, true) : CC.reice();
          if (e.target.closest('[data-finish]')) {
            const bad = [0, 4].find(s => { const d = document.createElement('div'); d.innerHTML = CC.stepBody(s); return !CC.stepOk(s, d); }); if (bad !== undefined) { show(bad, true); CC.stepOk(bad, form); CC.reice(); return; }
            nav.innerHTML = ''; CC.reice(); if (innerWidth <= 900) root.querySelector('.order__cake').scrollIntoView({ block: 'center' }); await CC.cut?.(); title.textContent = 'Order ready'; at.textContent = 'All six steps are done'; nav.innerHTML = btn('Start another order', { tint: 'chalk', attr: 'data-new' }) + btn('Save the summary', { tint: 'marigold', attr: 'data-save' }); title.focus({ preventScroll: true }); CC.reice();
          }
          if (e.target.closest('[data-save]')) { const a = document.createElement('a'); a.href = URL.createObjectURL(new Blob([`${CC.NAME}: order summary\n\n` + O.lines().map(l => l.join(': ')).join('\n') + '\n'], { type: 'text/plain' })); a.download = 'cake-order.txt'; a.click(); setTimeout(() => URL.revokeObjectURL(a.href), 4000); }
          if (e.target.closest('[data-new]')) { O.reset(); CC.rebuild(); show(0, true); }
        });
        show(Math.min(5, O.get().step || 0));
      }
    }),
    about: () => ({
      title: 'About',
      html: sec('blush', `${h('About Charmaine', 'xl', 1)}<p class="lead">Charmaine started posting her cakes in September 2013. Two years later there were more than fifty.</p><p>This space is for her story: how she learned, where she bakes, and a photograph of her at work.</p>`, '', 'section', 'data-back="#f0d6d2"')
        + sec('cream', `${h('Two years of cakes')}<ol class="years">${[['056', 'September 2013', 'The first cake she posted: white fondant, a loop bow and cut scrolls.'], ['036', 'March 2014', 'A crown that stands on its own, on a pillow of blue fondant.'], ['025', 'September 2014', 'Three striped tiers with a run of sugar flowers down one side.'], ['009', 'April 2015', 'A full-size mask on three tiers, with lace, pearls and feathers.'], ['005', 'June 2015', 'A gramophone with a painted wood case, a record and a light-up panel.']].map(([id, t, d], i) => { const c = byId(id); return `<li class="card" data-row><a class="stand" href="#/cakes/${c.slug}" aria-label="${esc(c.name)}">${cake(id, CC.alt(c))}</a>${tag(`<h3>${t}</h3><p>${d}</p>`)}</li>`; }).join('')}</ol>`) + foot()
    }),
    care: () => ({
      title: 'Cake care',
      html: sec('mint', `${h('Cake care', 'xl', 1)}<p class="lead">Sample answers. Charmaine will replace them with her own.</p><div class="qa">${CC.CARE.map(([q, a]) => `<div data-row><h2 class="piped m" data-c="#1f6a4a" data-done="1">${q}</h2><p>${a}</p></div>`).join('')}</div>`, '', 'section', 'data-back="#e4ead9"') + foot()
    }),
    contact: () => ({
      title: 'Contact',
      html: sec('apricot', `${h('Contact', 'xl', 1)}<div class="split" style="align-items:start;margin-top:40px"><form class="fields" data-contact novalidate>${CC.field('c-name', 'Name', '<input id="c-name" autocomplete="name" required aria-describedby="c-name-error">', { error: 'Enter your name.' })}${CC.field('c-reach', 'Phone or email', '<input id="c-reach" required aria-describedby="c-reach-error">', { error: 'Enter a phone number or an email address.' })}${CC.field('c-say', 'Message', '<textarea id="c-say" required aria-describedby="c-say-error"></textarea>', { error: 'Write a message.' })}<p>${btn('Send the message', { attr: 'data-send' })}</p><p role="status" class="sent"></p></form><div><h2>Kitchen details</h2><dl class="facts">${['Phone', 'Email', 'Area', 'Collection'].map(t => `<div><dt>${t}</dt><dd>To be added</dd></div>`).join('')}</dl><p>For a cake with a date, the order form asks everything at once.</p><p>${btn('Order a cake', { href: '#/order', tint: 'chalk' })}</p></div></div>`) + foot(),
      after(root) {
        const f = root.querySelector('[data-contact]'), go = e => { e.preventDefault(); let first; f.querySelectorAll('[required]').forEach(i => { const bad = !i.value.trim(); i.setAttribute('aria-invalid', bad); f.querySelector(`#${i.id}-error`).hidden = !bad; if (bad) first ??= i; }); first?.focus(); f.querySelector('.sent').textContent = first ? '' : 'This is a sample form, so nothing was sent.'; CC.reice?.(); };
        f.addEventListener('submit', go); f.querySelector('[data-send]').addEventListener('click', go);
      }
    }),
    lost: () => ({ title: 'Page not found', html: sec('coral', `${h('Page not found', 'xl', 1)}<p class="lead">Somebody ate this page.</p><p>${btn('See the cakes', { href: '#/cakes', tint: 'marigold' })}</p>`, 'hero') + foot() })
  };
})();
