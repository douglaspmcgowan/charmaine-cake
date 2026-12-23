/* parts.js: functions that return markup. Pages are made only from these. The data- attributes are explained in js/icing.js. */
window.CC = window.CC || {};
(() => {
  const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]);
  // the grounds: what it is made of, light and deep colour, small writing, piped writing
  const G = {
    cobalt: ['cream', '#4562d6,#2f49b4', '#fff6e2', '#fff8ea'], chalk: ['cream', '#fbf3e0,#efe0c0', '#3d1a0c', '#c2331f'], marigold: ['cream', '#f9cf5c,#eeb033', '#3d1a0c', '#b52a20'], coral: ['cream', '#f8a183,#ee7f5f', '#3d1a0c', '#fff8ea'], mint: ['cream', '#bfe0c8,#9bcbaa', '#2c1a10', '#1f6a4a'],
    sponge: ['sponge', '#f3cf83,#b9782f', '#3a1708', '#7a2410'], jam: ['ganache', '#a01532,#6d0c22', '#fff0dc', '#ffe3c4'], ganache: ['ganache', '#5a2c17,#3a1a0d', '#fff0d6', '#fbe6bd'], fondant: ['fondant', '#f9f4ea,#ece2d0', '#3d1a0c', '#2a2430'], pink: ['fondant', '#f8a8c0,#ee7fa2', '#3d1020', '#fff8ea']
  };
  const sec = (g, body, cls = '', tag = 'section') => { const [ice, c, ink, p] = G[g]; return `<${tag} data-ice="${ice}" data-c="${c}" class="${cls}" style="--c1:${c.split(',')[0]};--ink:${ink};--p:${p}">${body.replaceAll('data-c="auto"', `data-c="${p}"`)}</${tag}>`; };
  const h = (t, size = 'l', lvl = 2, c = 'auto') => `<h${lvl} class="piped ${size}" data-c="${c}"${lvl === 1 ? ' tabindex="-1"' : ''}>${t}</h${lvl}>`;
  const TINT = { orange: '#f2673a', marigold: '#f7cf63', chalk: '#fff8ea', pink: '#f58fb0', sky: '#a9bdf3' };
  const btn = (t, { href, tint = 'orange', attr = '' } = {}) => `<${href ? `a href="${href}"` : 'button type="button"'} class="btn" data-slab="button" data-c="${TINT[tint]}" style="--ink:#3d1a0c" ${attr}>${t}</${href ? 'a' : 'button'}>`;
  const alt = c => `${c.name} cake, photographed by Charmaine. ${c.details.slice(0, 3).join(', ')}.`;
  const RIM = ['#fff6e2', '#f6a58f', '#f7cf63', '#a9bdf3', '#f58fb0', '#bfe0c8'];
  const photo = (id, a, rim = 0) => `<img data-slab="photo" data-rope="${RIM[rim % RIM.length]}" src="assets/photos/${id}.jpg" alt="${esc(a)}" width="640" height="640" decoding="async">`;
  const card = (c, lvl = 3, i = 0) => `<li class="card" data-occasion="${c.occasion}" data-shape="${c.shape}"><a href="#/cakes/${c.slug}">${photo(c.id, alt(c), i)}<h${lvl}>${c.name}</h${lvl}><p>${c.occasion ? c.occasion + ', ' : ''}${c.year}</p></a></li>`;
  const pick = (name, rows, now) => `<div class="choices">${rows.map(([v, t, c, ink]) => `<label class="choice"><input type="radio" name="${name}" value="${esc(v)}"${String(v) === String(now) ? ' checked' : ''}><span class="btn" data-slab="button" data-lift="7" data-c="${c || '#fff8ea'}"${c ? '' : ' data-on="#f7cf63"'} style="--ink:${ink || '#3d1a0c'}">${t}</span></label>`).join('')}</div>`;
  const dark = c => { const [r, g, b] = c.match(/\w\w/g).map(x => parseInt(x, 16)); return r * .3 + g * .59 + b * .11 < 125; };
  const swatches = (name, list, now, label) => `<fieldset><legend>${label}</legend>${pick(name, Object.entries(list).map(([k, [t, c]]) => [k, t, c, dark(c) ? '#fff6e2' : '#3d1a0c']), now)}</fieldset>`;
  const radios = (name, list, now, label) => `<fieldset><legend>${label}</legend>${pick(name, Array.isArray(list) ? list.map(x => [x, x]) : Object.entries(list), now)}</fieldset>`;
  const field = (id, label, ctl, { hint, error } = {}) => `<div class="field"><label for="${id}">${label}</label>${ctl.replace(/<(input|textarea)/, '<$1 data-slab="field" data-c="#fffaf0"')}${hint ? `<p class="hint" id="${id}-hint">${hint}</p>` : ''}<p class="error" id="${id}-error" hidden>${error || ''}</p></div>`;
  const slot = (kind, label, { turn = true, id = '025' } = {}) => `<div class="slot${turn ? ' can-turn' : ''}" data-cake="${kind}" role="img" aria-label="${esc(label)}"${turn ? ' tabindex="0"' : ''}><img src="assets/photos/${id}.jpg" alt=""></div>`;
  Object.assign(CC, { esc, sec, h, btn, photo, card, alt, pick, swatches, radios, field, slot, bySlug: s => CC.CAKES.find(c => c.slug === s) });
})();
