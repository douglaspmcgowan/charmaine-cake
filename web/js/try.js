// try.js: a small tool for trying the options in settings.js. Shown only when the address has ?try. Not part of the design.
import { LOOKS, OPTIONS } from '../settings.js'
export function panel({ made, look }) {
  const box = Object.assign(document.createElement('details'), { className: 'try' }), pick = (k, all, on) => `<label>${k}<select name="${k}">${all.map(o => `<option ${o === on ? 'selected' : ''}>${o}</option>`).join('')}</select></label>`
  box.innerHTML = `<summary>Try</summary>${pick('made', Object.keys(LOOKS), made)}${['load', 'letters', 'cake', 'turn'].map(k => pick(k, k === 'cake' ? OPTIONS.cake : OPTIONS[made][k], look[k])).join('')}<button type="button">Replay</button>`
  const open = p => { p.set('try', ''); location.search = p.toString() }
  box.addEventListener('change', e => { const p = new URLSearchParams(e.target.name === 'made' ? '' : location.search); p.set(e.target.name, e.target.value); if (e.target.name !== 'made') p.set('made', made); open(p) }); box.querySelector('button').addEventListener('click', () => location.reload()); document.body.append(box)
}
