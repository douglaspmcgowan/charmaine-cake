/* parts.js: functions that return markup. Pages are made only from these. The data- attributes are explained in js/icing.js. */
window.CC = window.CC || {};
(() => {
  const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]);
  // the grounds: what it is made of, light and deep colour, small writing, piped writing
  // the grounds: what it is made of, light and deep colour, small writing, piped writing, what runs along the top edge, and how that edge is cut
  const G = {
    cobalt: ['cream', '#4562d6,#2f49b4', '#fff6e2', '#fff8ea', 'shells:#fbf3e0'], chalk: ['cream', '#fbf3e0,#efe0c0', '#3d1a0c', '#c2331f', 'shells:#f7cf63'], marigold: ['cream', '#f9cf5c,#eeb033', '#3d1a0c', '#b52a20', 'shells:#fbf3e0'],
    linen: ['fondant', '#fdf8ee,#f0e6d6', '#3d1a0c', '#c2331f', '', 'scallop'], pink: ['fondant', '#f8a8c0,#ee7fa2', '#3d1020', '#fff8ea', 'ruffle'], mint: ['fondant', '#c3e4cd,#a2d0b2', '#2c1a10', '#1f6a4a', 'pearls:#fff8ea', 'scallop'],
    coral: ['quilt', '#f8a183,#ea7a59', '#3d1a0c', '#fff8ea', 'pearls:#fff6e6'],
    sponge: ['sponge', '#f3cf83,#b9782f', '#3a1708', '#7a2410'], jam: ['ganache', '#a01532,#6d0c22', '#fff0dc', '#ffe3c4'], ganache: ['ganache', '#5a2c17,#3a1a0d', '#fff0d6', '#fbe6bd']
  };
  const sec = (g, body, cls = '', tag = 'section') => { const [ice, c, ink, p, trim, cut] = G[g]; return `<${tag} data-ice="${ice}" data-c="${c}"${trim ? ` data-trim="${trim}"` : ''}${cut ? ` data-cut="${cut}"` : ''} class="${cls}" style="--c1:${c.split(',')[0]};--ink:${ink};--p:${p}">${body.replaceAll('data-c="auto"', `data-c="${p}"`)}</${tag}>`; };
  const h = (t, size = 'l', lvl = 2, c = 'auto') => `<h${lvl} class="piped ${size}" data-c="${c}"${lvl === 1 ? ' tabindex="-1"' : ''}>${t}</h${lvl}>`;
  const TINT = { orange: '#f2673a', marigold: '#f7cf63', chalk: '#fff8ea', pink: '#f58fb0', sky: '#a9bdf3' };
  const btn = (t, { href, tint = 'orange', attr = '' } = {}) => `<${href ? `a href="${href}"` : 'button type="button"'} class="btn" data-slab="button" data-c="${TINT[tint]}" style="--ink:#3d1a0c" ${attr}>${t}</${href ? 'a' : 'button'}>`;
  const alt = c => `Rendering of the ${c.name} cake. ${c.details.slice(0, 3).join(', ')}.`;
  const cake = (id, a, late) => `<img class="cake" data-slab="cake" src="assets/cakes/${id}.webp" alt="${esc(a)}" width="800" height="800" decoding="async"${late ? ' loading="lazy"' : ''}>`;
  const TAGS = ['#f7cf63', '#f9b9a4', '#bfe0c8', '#b9c8f6', '#f8b3c8', '#fff8ea'];
  const tag = (body, i = 0) => `<span class="tag" data-slab="plaque" data-c="${TAGS[i % TAGS.length]}" style="--ink:#3d1a0c">${body}</span>`;
  const card = (c, lvl = 3, i = 0) => `<li class="card" data-occasion="${c.occasion}" data-shape="${c.shape}"><a href="#/cakes/${c.slug}">${cake(c.id, alt(c), i > 11)}${tag(`<h${lvl}>${c.name}</h${lvl}><p>${c.occasion ? c.occasion + ', ' : ''}${c.year}</p>`, i)}</a></li>`;
  const pick = (name, rows, now) => `<div class="choices">${rows.map(([v, t, c, ink]) => `<label class="choice"><input type="radio" name="${name}" value="${esc(v)}"${String(v) === String(now) ? ' checked' : ''}><span class="btn" data-slab="button" data-lift="7" data-c="${c || '#fff8ea'}"${c ? '' : ' data-on="#f7cf63"'} style="--ink:${ink || '#3d1a0c'}">${t}</span></label>`).join('')}</div>`;
  const dark = c => { const [r, g, b] = c.match(/\w\w/g).map(x => parseInt(x, 16)); return r * .3 + g * .59 + b * .11 < 125; };
  const swatches = (name, list, now, label) => `<fieldset><legend>${label}</legend>${pick(name, Object.entries(list).map(([k, [t, c]]) => [k, t, c, dark(c) ? '#fff6e2' : '#3d1a0c']), now)}</fieldset>`;
  const radios = (name, list, now, label) => `<fieldset><legend>${label}</legend>${pick(name, Array.isArray(list) ? list.map(x => [x, x]) : Object.entries(list), now)}</fieldset>`;
  const field = (id, label, ctl, { hint, error } = {}) => `<div class="field"><label for="${id}">${label}</label>${ctl.replace(/<(input|textarea)/, '<$1 data-slab="field" data-c="#fffaf0"')}${hint ? `<p class="hint" id="${id}-hint">${hint}</p>` : ''}<p class="error" id="${id}-error" hidden>${error || ''}</p></div>`;
  const slot = (kind, label, { turn = true, id = '025' } = {}) => `<div class="slot${turn ? ' can-turn' : ''}" data-cake="${kind}" role="img" aria-label="${esc(label)}"${turn ? ' tabindex="0"' : ''}><img src="assets/cakes/${id}.webp" alt=""></div>`;
  Object.assign(CC, { esc, sec, h, btn, cake, tag, card, alt, pick, swatches, radios, field, slot, bySlug: s => CC.CAKES.find(c => c.slug === s) });
})();
