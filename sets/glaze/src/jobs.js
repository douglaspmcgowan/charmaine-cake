const C = { cassis: [.058, .004, .011], cassis2: [.27, .006, .030], rasp: [.40, .005, .040], rasp2: [.10, .002, .022], milk: [.68, .585, .47], milk2: [.72, .47, .28],
  passion: [.84, .30, .008], passion2: [.92, .40, .02], cocoa: [.050, .014, .006], cocoa2: [.20, .07, .025], pist: [.085, .20, .035], pist2: [.36, .50, .13] };
const heroU = { uCol: [C.rasp, C.rasp2, C.milk, C.milk2, C.passion, C.passion2], uFloorC: [.020, .004, .006], uWall: [.075, .026, .020], uAmb: .30, uTurn: .35, uPour: 3.2, uCam: [.12, 10.6, 1.78, 0] };
const H = { fs: 'hero', w: 1440, h: 900, spp: 3, draft: .6, q: .86, opaque: 1 };
/* The same three viewpoints as VIEWS in cake.js: arrival, the splash, the moon. */
const V = [[.12, 10.6, 1.78, 0], [.30, 4.3, 1.18, 0], [.42, 4.4, 2.75, 0]], T = [.35, .9, 2.2];
module.exports = {};
V.forEach((c, i) => {
  module.exports['hero' + (i + 1)] = { ...H, u: { ...heroU, uCam: c, uTurn: T[i], uSh: [i ? .36 : .50, 0] } };
  module.exports['hero' + (i + 1) + '-tall'] = { ...H, w: 720, h: 1385, u: { ...heroU, uCam: [c[0], c[1] * (i ? 1.25 : 1.42), c[2], 0], uTurn: T[i], uSh: [0, .22] } };
});
const K = { w: 720, h: 900, spp: 5, draft: .4, q: .88, opaque: 1 };
const U = (u) => ({ uAmb: .42, uTurn: .3, uPour: 9, uCam: [.16, 9, 1.85, 0], ...u });
Object.assign(module.exports, {
  gyre: { ...K, fs: 'gyre', u: U({ uCol: [C.passion, C.passion2, C.milk, C.milk2, C.rasp, C.rasp2], uFloorC: [.06, .012, .004], uWall: [.20, .055, .012] }) },
  cairn: { ...K, fs: 'cairn', u: U({ uCol: [C.pist, C.pist2, C.milk, C.milk2, C.passion, C.passion2], uFloorC: [.010, .022, .010], uWall: [.040, .070, .026], uCam: [.14, 9, 1.75, 0] }) },
  point: { ...K, fs: 'point', u: U({ uCol: [C.rasp, C.rasp2, C.milk, C.milk2, C.passion, C.passion2], uFloorC: [.03, .003, .007], uWall: [.17, .028, .035], uTurn: 0, uCam: [.15, 9, 1.8, 0] }) },
  drift: { ...K, fs: 'drift', u: U({ uCol: [C.cocoa, C.cocoa2, C.milk, C.milk2, C.passion, C.passion2], uFloorC: [.022, .010, .006], uWall: [.12, .068, .038], uCam: [.12, 9.6, 1.95, 0] }) },
});

/* What the live relighter needs: the cake without its reflections, and which way each point faces. */
for (const n of ['gyre', 'cairn', 'point', 'drift']) {
  const j = module.exports[n];
  module.exports[n + '-base'] = { ...j, w: 720, h: 900, mode: 1, spp: 4, q: .86 };
  module.exports[n + '-normal'] = { ...j, w: 720, h: 900, mode: 2, spp: 4, png: 1 };
}

/* Panels. W,H in world units, px = pixels per unit (twice the CSS size) */
const pan = (fs, W, H, px, u, o = {}) => ({ fs, w: Math.round(W * px), h: Math.round(H * px), spp: 8, draft: 1, q: .9, ...o,
  u: { uBox: [0, 0, W, H], uPer: 8, uSeed: 0, uPress: 0, uDrip: 0, uOn: 1, uFloorOn: 1, uNoWall: 0, uFade: .12, uMarb: 0, uMs: 1, uFloorC: [.55, .45, .36], uCol: [C.rasp, C.rasp2, C.milk, C.milk2, C.passion, C.passion2], ...u } });
const glz = { rasp: [C.rasp, C.rasp2], cassis: [C.cassis, C.cassis2], passion: [C.passion, C.passion2], milk: [C.milk, C.milk2], pist: [C.pist, C.pist2], cocoa: [C.cocoa, C.cocoa2] };
const col = (n) => ({ uCol: [...glz[n], n === 'milk' ? C.passion2 : C.milk, C.milk2, C.passion, C.passion2] });
const J = module.exports;
for (const n of ['cassis', 'milk', 'passion']) J['drip-' + n] = pan('drip', 8, 2.1, 200, { ...col(n), uFade: 0, uBox: [4, -.75, 8, 2.1], uSeed: { cassis: 1, milk: 2, passion: 3 }[n] });
J.kiss = pan('kiss', 7.2, 1.2, 160, { ...col('rasp'), uNoWall: 1, uPer: 7.2, uBox: [3.6, .60, 7.2, 1.2] });
J.cut = pan('cut', 8, 2.9, 200, { ...col('cassis'), uBox: [4, 0, 8, 2.9] }, { opaque: 1, spp: 4, q: .85 });
J.board = pan('board', 2, 1, 160, { uBox: [1, -.12, 2, .96], uPer: 2 });
for (const n of ['rasp', 'milk', 'passion', 'cassis']) {
  const P = (u) => pan('pill', 4, 2, 120, { ...col(n), uBox: [0, 0, 4, 2], uDrip: 1, ...u });
  if (n !== 'cassis' && n !== 'passion') { J['btn-' + n] = P({}); J['btn-' + n + '-lit'] = P({ uL: [-.42, -.12] }); J['btn-' + n + '-down'] = P({ uPress: 1 }); }
  J['pill-' + n] = P({ uDrip: 0, uBox: [0, 0, 4, 1.4] }); J['pill-' + n].h = 168;
}
J['pill-bare'] = pan('pill', 4, 1.4, 120, { uOn: 0 });
for (const n of ['bare', 'passion', 'rasp', 'cassis']) J['frame-' + n] = pan('frame', 3, 3, 120, { ...(n === 'bare' ? { uOn: 0 } : col(n)) });
for (const on of [0, 1]) { const s = on ? 'on' : 'off';
  J['check-' + s] = pan('check', 1.12, 1.12, 144, { ...col('rasp'), uOn: on }); J['radio-' + s] = pan('check', 1.12, 1.12, 144, { ...col('cassis'), uOn: on, uSeed: 1 });
  J['toggle-' + s] = pan('toggle', 2, 1.16, 120, { ...col('passion'), uOn: on, uCol: [C.passion, C.passion2, C.cassis, C.milk2, C.passion, C.passion2] }); }
J.pearl = pan('pearl', 1.2, 1.2, 130, col('rasp')); J.seal = pan('seal', 2, 2, 130, {});
J.puddle = pan('puddle', 11, 6.4, 120, { ...col('cassis'), uMarb: .0 });
for (const n of Object.keys(glz)) J['sw-' + n] = pan('swatch', 3.2, 3.2, 125, { ...col(n), uSeed: 1, uMarb: 1, uMs: .8 }, { opaque: 1, spp: 4, q: .82 });
for (const [n, k] of Object.entries({ mousse: 6, velvet: 11, sponge: 5, crunch: 10, gelee: 9, gold: 3 })) J['sw-' + n] = pan('swatch', 3.2, 3.2, 125, { ...col('rasp'), uSeed: k }, { opaque: 1, spp: 4, q: .82 });
J.rope = pan('rope', .9, 3, 120, { uBox: [0, 1.5, .9, 3], uPer: 3, uFade: 0 });
J['tile-cassis'] = pan('tile', 4, 4, 150, { ...col('cassis'), uBox: [2, 2, 4, 4], uPer: 4, uSeed: 1 }, { opaque: 1, q: .8 });
