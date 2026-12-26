// clash.mjs: what lies on or too near something else on a page, in the drawn icing: letters on letters, letters on cakes, buttons on buttons. Run in the page; gives a list of the pairs.
export const clash = () => {
  const s = window.CAKE.stage, out = [], box = [], shown = e => !e || e.getClientRects().length
  for (const w of s.items.words) { if (!w.el || !w.lines || !shown(w.el) || w.el.matches('[data-field]')) continue; const big = w.cap > 30
    w.lines.forEach((l, k) => { const p = l.pieces; if (!p.length) return; const x0 = Math.min(...p.map(p => p.x + p.w * .12)), x1 = Math.max(...p.map(p => p.x + p.w * .88)), y0 = Math.min(...p.map(p => p.y + p.h * .22)), y1 = Math.max(...p.map(p => p.y + p.h * .78)); box.push({ el: w.el, kind: 'words', line: k, says: w.el.textContent.trim().slice(0, 22) + (k ? ' (line ' + (k + 1) + ')' : ''), x: w.x + l.x + x0 * w.cap, y: w.y + l.y + Math.max(y0, 0) * w.cap, r: w.x + l.x + x1 * w.cap, b: w.y + l.y + (big ? y1 : Math.min(y1, 1)) * w.cap }) }) }
  for (const b of s.items.buttons) if (b.el && shown(b.el)) box.push({ el: b.el, kind: 'button', says: '[' + b.el.textContent.trim().slice(0, 20) + ']', x: b.x, y: b.y, r: b.x + b.w, b: b.y + b.h })
  for (const f of document.querySelectorAll('main [data-field]')) { const r = f.getBoundingClientRect(); if (r.width) box.push({ el: f, kind: 'field', says: 'field ' + f.name, x: r.left, y: r.top + scrollY, r: r.right, b: r.bottom + scrollY }) }
  for (const c of s.items.cakes) if (c.el && shown(c.el)) box.push({ el: c.el, kind: 'cake', says: 'cake ' + c.id, x: c.x + c.w * .14, y: c.y + c.h * .10, r: c.x + c.w * .86, b: c.y + c.h * .92 })
  const gap = 2; for (let i = 0; i < box.length; i++) for (let j = i + 1; j < box.length; j++) { const a = box[i], b = box[j]; if (a.el.contains(b.el) && a.kind !== b.kind || b.el.contains(a.el) && a.kind !== b.kind) continue; const x = Math.min(a.r, b.r) - Math.max(a.x, b.x), y = Math.min(a.b, b.b) - Math.max(a.y, b.y); if (x > -gap && y > -gap) out.push(`${a.says} / ${b.says} ${Math.round(x)}x${Math.round(y)}`) }
  return out
}
