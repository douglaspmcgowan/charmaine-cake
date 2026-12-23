/* order.js: the order, kept in this browser until it is cleared. */
window.CC = window.CC || {};
(() => {
  const KEY = 'crafty-order', fresh = { occasion: '', date: '', guests: 40, tiers: 2, finish: 'strokes', colour: 'chalk', second: 'butter', flowers: 'persimmon', sponge: 'vanilla', filling: 'raspberry', icing: 'chalk', message: '', name: '', contact: '', notes: '', like: '', step: 0 };
  let o; try { o = { ...fresh, ...JSON.parse(localStorage.getItem(KEY) || '{}') }; } catch { o = { ...fresh }; }
  const set = p => { Object.assign(o, p); try { localStorage.setItem(KEY, JSON.stringify(o)); } catch { } };
  const day = d => { const t = new Date(d + 'T12:00'); return isNaN(t) ? '' : t.toLocaleDateString('en-GB', { day: 'numeric', month: 'long', year: 'numeric' }); };
  const lines = () => [['Occasion', o.occasion], ['Date', day(o.date)], ['Guests', o.guests], ['Tiers', CC.TIERS[o.tiers]], ['Outside', CC.FINISHES[o.finish]], ['Colours', CC.COLOURS[o.colour][0] + (o.tiers > 1 && o.second !== o.colour ? ' and ' + CC.COLOURS[o.second][0].toLowerCase() : '')], ['Flowers', CC.FLOWERS[o.flowers]], ['Sponge', CC.SPONGES[o.sponge][0]], ['Filling', CC.FILLINGS[o.filling][0]], ['Message', o.message], ['Similar to', o.like && CC.bySlug(o.like)?.name], ['Name', o.name], ['Phone or email', o.contact], ['Notes', o.notes]].filter(l => l[1]);
  CC.order = { get: () => o, set, lines, day, reset: () => { o = { ...fresh }; set({}); } };
  CC.STEPS = ['Event', 'Size', 'Flavour', 'Design', 'Contact', 'Summary'];
  CC.stepBody = i => {
    const { field, radios, swatches, esc, slice } = CC, min = new Date().toISOString().slice(0, 10), like = o.like && CC.bySlug(o.like);
    return [
      () => `${like ? `<div class="like"><div class="ck-frame">${CC.pic(`assets/cakes/${like.id}.webp`, CC.alt(like), like.w || 760, like.h || 760)}</div><div><p class="ck-title">${like.name}</p><p>You are asking for a cake similar to this one.</p>${CC.btn('Remove it', { tint: 'chalk', small: 1, attr: 'data-unlike' })}</div></div>` : ''}${radios('occasion', CC.OCCASIONS, o.occasion, 'Occasion')}<p class="ck-error" id="occasion-error" hidden>Choose an occasion.</p>${field('o-date', 'Date of the event', `<input id="o-date" name="date" type="date" min="${min}" value="${esc(o.date)}" required aria-describedby="o-date-error">`, { error: 'Enter a date from today onwards.' })}`,
      () => `<div class="ck-slider"><div class="ck-slider__row"><label for="o-guests">Guests</label><output for="o-guests" class="t"></output></div><div class="ck-slider__track"><div class="ck-stroke ck-stroke--long ck-tint-cornflower"></div><input id="o-guests" name="guests" type="range" min="10" max="180" step="5" value="${o.guests}"></div></div>${radios('tiers', CC.TIERS, o.tiers, 'Tiers')}<p class="ck-hint">The tiers follow the number of guests, and you can change them. This is a sample rule; Charmaine confirms the size.</p>`,
      () => `<div class="mini">${slice(o)}</div>${swatches('sponge', CC.SPONGES, o.sponge, 'Sponge')}${swatches('filling', CC.FILLINGS, o.filling, 'Filling')}<p class="ck-hint">Sample flavours, until Charmaine sends her list.</p>`,
      () => `<div class="mini mini--cake" data-mini></div>${radios('finish', CC.FINISHES, o.finish, 'Outside')}${swatches('colour', CC.COLOURS, o.colour, 'Main colour')}${o.tiers > 1 ? swatches('second', CC.COLOURS, o.second, 'Second colour') : ''}${radios('flowers', CC.FLOWERS, o.flowers, 'Flowers')}${field('o-message', 'Message on the cake', `<input id="o-message" name="message" maxlength="24" value="${esc(o.message)}" placeholder="Happy birthday" aria-describedby="o-message-hint">`, { hint: 'Up to 24 letters.' })}`,
      () => `${field('o-name', 'Name', `<input id="o-name" name="name" autocomplete="name" value="${esc(o.name)}" required aria-describedby="o-name-error">`, { error: 'Enter your name.' })}${field('o-contact', 'Phone or email', `<input id="o-contact" name="contact" value="${esc(o.contact)}" required aria-describedby="o-contact-error">`, { error: 'Enter a phone number or an email address.' })}${field('o-notes', 'Notes', `<textarea id="o-notes" name="notes" placeholder="Allergies, delivery, anything else">${esc(o.notes)}</textarea>`)}`,
      () => `<dl class="summary">${lines().map(([a, b]) => `<div><dt>${a}</dt><dd>${esc(b)}</dd></div>`).join('')}</dl><p>This is a sample form. Nothing is sent, and the order stays in this browser.</p>`
    ][i]();
  };
  CC.stepOk = (i, form) => {
    const bad = [], mark = (id, on) => { const m = form.querySelector(`#${id}-error`), f = form.querySelector('#' + id); if (m) m.hidden = !on; f?.setAttribute('aria-invalid', on); if (on) bad.push(f || form.querySelector(`[name=${id}]`)); };
    if (i === 0) { mark('occasion', !o.occasion); mark('o-date', !o.date || o.date < new Date().toISOString().slice(0, 10)); }
    if (i === 4) { mark('o-name', !o.name.trim()); mark('o-contact', !/(@.+\.|\d[\d\s()+-]{5,})/.test(o.contact)); }
    bad[0]?.focus(); return !bad.length;
  };
})();
