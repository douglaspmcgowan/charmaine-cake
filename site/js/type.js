/* type.js: lettering as icing. Two SVG filters light real text as a piped bead; the kit's #ck-spread filters do the headings.
   Text stays text: selectable, searchable, readable by a screen reader. */
window.CC = window.CC || {};
(() => {
  const bead = (id, r, lift, sh, fat) => `
  <filter id="${id}" x="-4%" y="-12%" width="108%" height="130%" color-interpolation-filters="sRGB">
    ${fat ? `<feMorphology in="SourceGraphic" operator="dilate" radius="${fat}" result="g0"/>` : '<feOffset in="SourceGraphic" result="g0"/>'}
    <feGaussianBlur in="g0" stdDeviation="${r}" result="b"/>
    <feDiffuseLighting in="b" surfaceScale="${lift}" diffuseConstant="1.25" lighting-color="#fff6ea" result="d0"><feDistantLight azimuth="232" elevation="52"/></feDiffuseLighting>
    <feComponentTransfer in="d0" result="d"><feFuncR type="linear" slope=".8" intercept=".2"/><feFuncG type="linear" slope=".8" intercept=".2"/><feFuncB type="linear" slope=".8" intercept=".2"/></feComponentTransfer>
    <feBlend in="g0" in2="d" mode="multiply" result="lit"/>
    <feSpecularLighting in="b" surfaceScale="${lift * 1.5}" specularConstant=".85" specularExponent="22" lighting-color="#fff2e0" result="s"><feDistantLight azimuth="232" elevation="42"/></feSpecularLighting>
    <feComposite in="lit" in2="s" operator="arithmetic" k2="1" k3=".55" result="ls"/><feComposite in="ls" in2="g0" operator="in" result="ice"/>
    <feGaussianBlur in="g0" stdDeviation="${sh}" result="sb"/><feOffset in="sb" dx="${sh}" dy="${sh * 1.5}" result="so"/>
    <feColorMatrix in="so" type="matrix" values="0 0 0 0 .20  0 0 0 0 .09  0 0 0 0 .10  0 0 0 .55 0" result="shd"/>
    <feMerge><feMergeNode in="shd"/><feMergeNode in="ice"/></feMerge>
  </filter>`;
  const d = document.createElement('div');
  d.innerHTML = `<svg width="0" height="0" aria-hidden="true" focusable="false" style="position:absolute">${bead('cc-pipe', .7, 1.7, .8, 0)}${bead('cc-pipe-l', 1.1, 3, 1.3, 0)}${bead('cc-pipe-xl', 2, 5, 2.4, .6)}</svg>`;
  document.body.prepend(d.firstChild);

  /* headings are spread on as they arrive: a streaked mask travels across, once */
  const seen = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { e.target.classList.add('is-spread'); seen.unobserve(e.target); } }), { rootMargin: '0px 0px -8% 0px' });
  CC.letter = root => root.querySelectorAll('.ck-heading').forEach(h => { h.classList.add('to-spread'); seen.observe(h); });
})();
