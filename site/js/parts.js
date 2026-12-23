/* parts.js: functions that return markup. Pages are made only from these. The data- attributes are explained in js/icing.js. */
window.CC = window.CC || {};
(() => {
  const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]);
  // the colours the icing runs through: light and deep, small writing, piped writing, and a colour to pass through on the way in
  const G = {
    cobalt: ['#4a68da,#3450bd', '#fff6e2', '#fff8ea'], cream: ['#fff7ea,#fae9cf', '#3d1a0c', '#c2331f'], butter: ['#fdebae,#f9da88', '#3d1a0c', '#b52a20'], apricot: ['#ffd3a3,#fbbc85', '#3d1a0c', '#a8281f'],
    coral: ['#fcb09a,#f5937c', '#3d1410', '#a11c28'], pink: ['#f58fab,#e56f92', '#3a0c1c', '#7f1038'], blush: ['#fbd3d6,#f3b5bd', '#3d1020', '#b3264d'], mint: ['#cfe8d4,#aed5ba', '#2c1a10', '#1f6a4a'], board: ['#fbf6ee,#efe4d6', '#3d1a0c', '#a8281f'], berry: ['#a32650,#7f1739', '#fff0e2', '#ffe3cf', '#f0799a']
  };
  const sec = (g, body, cls = '', tag = 'section', more = '') => { const [c, ink, p, via] = G[g]; return `<${tag} data-ice data-c="${c}"${via ? ` data-via="${via}"` : ''} class="${cls}" ${more} style="--c1:${c.split(',')[0]};--ink:${ink};--p:${p}">${body.replaceAll('data-c="auto"', `data-c="${p}"`)}</${tag}>`; };
  const h = (t, size = 'l', lvl = 2, c = 'auto') => `<h${lvl} class="piped ${size}" data-c="${c}"${lvl === 1 ? ' tabindex="-1"' : ''}>${t}</h${lvl}>`;
  const TINT = { orange: '#f2673a', marigold: '#f7cf63', chalk: '#fff8ea', pink: '#f58fb0', sky: '#a9bdf3' };
  const btn = (t, { href, tint = 'orange', attr = '' } = {}) => `<${href ? `a href="${href}"` : 'button type="button"'} class="btn" data-slab="button" data-c="${TINT[tint]}" style="--ink:#3d1a0c" ${attr}>${t}</${href ? 'a' : 'button'}>`;
  const alt = c => `Rendering of the ${c.name} cake. ${c.details.slice(0, 3).join(', ')}.`;
  const cake = (id, a, late) => `<img class="cake" data-slab="cake" src="assets/cakes/${id}.webp" alt="${esc(a)}" width="800" height="800" decoding="async"${late ? ' loading="lazy"' : ''}>`;
  const tag = body => `<span class="tag">${body}</span>`;
  const card = (c, lvl = 3, i = 0) => `<li class="card" data-row="feet" data-occasion="${c.occasion}" data-shape="${c.shape}"><a href="#/cakes/${c.slug}">${cake(c.id, alt(c), i > 11)}${tag(`<h${lvl}>${c.name}</h${lvl}><p>${c.occasion ? c.occasion + ', ' : ''}${c.year}</p>`)}</a></li>`;
  const pick = (name, rows, now) => `<div class="choices">${rows.map(([v, t, c, ink]) => `<label class="choice"><input type="radio" name="${name}" value="${esc(v)}"${String(v) === String(now) ? ' checked' : ''}><span class="btn" data-slab="button" data-c="${c || '#fff8ea'}"${c ? '' : ' data-on="#f7cf63"'} style="--ink:${ink || '#3d1a0c'}">${t}</span></label>`).join('')}</div>`;
  const dark = c => { const [r, g, b] = c.match(/\w\w/g).map(x => parseInt(x, 16)); return r * .3 + g * .59 + b * .11 < 125; };
  const swatches = (name, list, now, label) => `<fieldset><legend>${label}</legend>${pick(name, Object.entries(list).map(([k, [t, c]]) => [k, t, c, dark(c) ? '#fff6e2' : '#3d1a0c']), now)}</fieldset>`;
  const radios = (name, list, now, label) => `<fieldset><legend>${label}</legend>${pick(name, Array.isArray(list) ? list.map(x => [x, x]) : Object.entries(list), now)}</fieldset>`;
  const field = (id, label, ctl, { hint, error } = {}) => `<div class="field"><label for="${id}">${label}</label>${ctl.replace(/<(input|textarea)/, '<$1 data-slab="field" data-c="#fffaf0"')}${hint ? `<p class="hint" id="${id}-hint">${hint}</p>` : ''}<p class="error" id="${id}-error" hidden>${error || ''}</p></div>`;
  const slot = (kind, label, { turn = true, id = '025' } = {}) => `<div class="slot${turn ? ' can-turn' : ''}" data-cake="${kind}" role="img" aria-label="${esc(label)}"${turn ? ' tabindex="0"' : ''}><img src="assets/cakes/${id}.webp" alt=""></div>`;
  Object.assign(CC, { esc, sec, h, btn, cake, tag, card, alt, pick, swatches, radios, field, slot, bySlug: s => CC.CAKES.find(c => c.slug === s) });
})();
