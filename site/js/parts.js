/* parts.js: functions that return markup. Pages are made only from these and the kit's classes. */
window.CC = window.CC || {};
(() => {
  const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]);
  const h = (t, size = 'l', lvl = 2, tint = '') => `<h${lvl} class="ck-heading ck-heading--${size}"${lvl === 1 ? ' tabindex="-1"' : ''}${tint ? ` style="color:var(--ck-${tint})"` : ''}>${t}</h${lvl}>`;
  const btn = (t, { href, tint = 'persimmon', small, shape = '', attr = '' } = {}) => `<${href ? `a href="${href}"` : 'button type="button"'} class="ck-btn ck-stroke ${shape} ck-tint-${tint}${small ? ' ck-btn--small' : ''}" ${attr}><span class="t">${t}</span></${href ? 'a' : 'button'}>`;
  const tier = (c, body, { cls = '', next } = {}) => `<section class="ck-surface ck-surface--${c} ck-tier ${cls}"><div class="ck-in">${body}</div></section>${next ? `<div class="ck-lip ck-surface--${c}" aria-hidden="true"></div>` : ''}`;
  const lip = c => `<div class="ck-lip ck-surface--${c}" aria-hidden="true"></div>`;
  // a picture that is spread on once it has loaded
  const pic = (src, alt, w, hh, { lazy = true, cls = '' } = {}) => `<div class="smear ${cls}" style="aspect-ratio:${w}/${hh}"><img src="${src}" alt="${esc(alt)}" width="${w}" height="${hh}"${lazy ? ' loading="lazy"' : ''} decoding="async"></div>`;
  const alt = c => `${c.name}, drawn in frosting. ${c.details.slice(0, 3).join(', ')}.`;
  const card = (c, lvl = 3) => `<li class="card" data-occasion="${c.occasion}" data-shape="${c.shape}"><a href="#/cakes/${c.slug}"><div class="ck-frame">${pic(`assets/cakes/${c.id}.webp`, alt(c), c.w || 760, c.h || 760)}</div><h${lvl} class="ck-title">${c.name}</h${lvl}>${c.occasion ? `<p>${c.occasion}, ${c.year}</p>` : `<p>${c.year}</p>`}</a></li>`;
  const sculpt = (k, lvl = 3, href = '#/order') => { const [id, t, d, a] = CC.SCULPTS.find(x => x[0] === k); return `<article class="ck-card"><div class="ck-frame ck-card__pic"><div>${pic(`kit/assets/cake-${id}.webp`, a, 1080, 1350, { cls: 'smear--fill' })}</div></div><div class="ck-card__label ck-stroke ck-stroke--b ck-tint-${id === 'bloom' ? 'butter' : 'chalk'}"><h${lvl} class="ck-title"><a href="${href}">${t}</a></h${lvl}><p>${d}</p></div></article>`; };
  const swatches = (name, list, now, label) => `<fieldset class="swatches"><legend>${label}</legend>${Object.entries(list).map(([k, [t, c]]) => `<label class="swatch"><input type="radio" name="${name}" value="${k}"${k === now ? ' checked' : ''}><span class="ck-stroke dab" style="--c:${c};--c2:color-mix(in srgb, ${c} 70%, #fff)"><i></i></span><b class="t">${t}</b></label>`).join('')}</fieldset>`;
  const radios = (name, list, now, label) => `<fieldset class="radios"><legend class="ck-legend">${label}</legend>${(Array.isArray(list) ? list.map(x => [x, x]) : Object.entries(list)).map(([k, t]) => `<label class="ck-choice"><input type="radio" name="${name}" value="${k}"${String(k) === String(now) ? ' checked' : ''}><span class="t">${t}</span></label>`).join('')}</fieldset>`;
  const field = (id, label, ctl, { hint, error } = {}) => `<div class="ck-field"><label for="${id}">${label}</label>${ctl}${hint ? `<p class="ck-hint" id="${id}-hint">${hint}</p>` : ''}<p class="ck-error" id="${id}-error" hidden>${error || ''}</p></div>`;

  /* ---------- the live cake: neutral sprites, tinted and stacked. units are px in a 900 wide picture ---------- */
  const T = { 1: [732, 472, 330, 236, 115.4], 2: [580, 417, 254, 220, 95.7], 3: [440, 365, 184, 204, 77.6], 4: [316, 309, 122, 180, 61.6] };   // w, h, radius, height, foot (see kitchen/builder.py)
  const skin = (n, c) => `background-image:url(assets/build/${n}.webp);background-color:${c};-webkit-mask-image:url(assets/build/${n}.webp);mask-image:url(assets/build/${n}.webp);`;
  const u = v => `calc(${v.toFixed(1)} * var(--u))`;
  const cake = o => {
    const n = +o.tiers || 1, z = [0, 1, .97, .80, .665][n], base = 690, col = k => (CC.COLOURS[k] || CC.COLOURS.chalk)[1]; let y = base, out = '';
    for (let i = 1; i <= n; i++) {
      const [w, h, r, tall, foot] = T[i].map(v => v * z), c = i % 2 ? col(o.colour) : col(o.second || o.colour);
      out += `<i class="tint" style="${skin((o.finish || 'strokes') + '-' + i, c)}width:${u(w)};height:${u(h)};left:${u(450 - w / 2)};top:${u(y - h + foot)};z-index:${i * 2}"></i>`;
      if (i < n) out += `<i class="shade" style="width:${u(T[i + 1][2] * z * 2.24)};height:${u(T[i + 1][2] * z * .66)};left:${u(450 - T[i + 1][2] * z * 1.06)};top:${u(y - tall * .966 - T[i + 1][2] * z * .27)};z-index:${i * 2 + 1}"></i>`;
      y -= tall * .966;
    }
    const f = o.flowers && o.flowers !== 'none' ? o.flowers : '';
    if (f) {
      const s = (x, yy, k, flip, zz) => `<img class="bunch" src="assets/build/flowers-${f}.webp" alt="" width="420" height="330" style="width:${u(420 * k * z)};left:${u(x - 210 * k * z)};top:${u(yy - 165 * k * z)};z-index:${zz}${flip ? ';transform:scaleX(-1)' : ''}">`;
      const tr = T[n][2] * z; out += s(450 - tr * .1, y - 34 * z, Math.min(.95, .42 + tr / 480), false, 20);
      let yy = base; for (let i = 1; i < n; i++) { yy -= T[i][3] * z * .966; out += s(450 + (i % 2 ? 1 : -1) * T[i + 1][2] * z * .93, yy + T[i][2] * z * .04, .5 + .09 * (3 - i), i % 2 === 0, 21); }
    }
    const m = (o.message || '').trim().slice(0, 24); let msg = '';
    if (m) { const R = T[1][2] * z, my = base + R * .259 - T[1][3] * z * .42, fs = Math.min(76 * z, R * 1.62 / (m.length * .52)), dark = ['chocolate', 'cherry', 'cornflower', 'persimmon'].includes(o.colour); msg = `<svg class="message" viewBox="0 0 900 900" aria-hidden="true"><path id="arc" d="M${450 - R * .95} ${my - R * .19}Q450 ${my + R * .23} ${450 + R * .95} ${my - R * .19}" fill="none"/><text font-size="${fs.toFixed(1)}" fill="${dark ? '#fff6e4' : '#4b230f'}" text-anchor="middle"><textPath href="#arc" startOffset="50%">${esc(m)}</textPath></text></svg>`; }
    const say = `A computer drawing of a cake with ${CC.TIERS[n].toLowerCase()} tier${n > 1 ? 's' : ''}, ${(CC.COLOURS[o.colour] || CC.COLOURS.chalk)[0].toLowerCase()}${o.second && o.second !== o.colour && n > 1 ? ' and ' + CC.COLOURS[o.second][0].toLowerCase() : ''}${f ? ', with flowers' : ''}${m ? `, reading ${esc(m)}` : ''}`;
    return `<div class="live"><div class="live__in" role="img" aria-label="${say}"><i class="tint stand" style="${skin('stand', '#fffaf0')}width:${u(900)};height:${u(440)};left:0;top:${u(base - 125)};z-index:0"></i><i class="shade shade--base" style="width:${u(T[1][2] * z * 2.3)};height:${u(T[1][2] * z * .68)};left:${u(450 - T[1][2] * z * 1.08)};top:${u(base - T[1][2] * z * .30)};z-index:1"></i>${out}${msg}</div></div>`;
  };
  const slice = o => `<div class="live live--slice"><div class="live__in" role="img" aria-label="A computer drawing of a slice: ${CC.SPONGES[o.sponge][0].toLowerCase()} sponge, ${CC.FILLINGS[o.filling][0].toLowerCase()} and ${CC.COLOURS[o.icing][0].toLowerCase()} icing">${[['sponge', CC.SPONGES[o.sponge][1]], ['filling', CC.FILLINGS[o.filling][1]], ['icing', CC.COLOURS[o.icing][1]]].map(([k, c]) => `<i class="tint" style="${skin('slice-' + k, c)}"></i>`).join('')}</div></div>`;
  Object.assign(CC, { esc, h, btn, tier, lip, pic, card, alt, sculpt, swatches, radios, field, cake, slice, bySlug: s => CC.CAKES.find(c => c.slug === s) });
})();
