// _form.js: what an order is made of, checked the same way whether it is sent by a visitor or put back from a saved copy.
import { ID } from './_store.js'
const TEXT = { occasion: 40, time: 200, idea: 1500, like: 80, words: 200, flavour: 200, allergies: 300, budget: 100, name: 100, reach: 200 }, PICTURES = 4, SIZE = 750e3       // the most of each
export function read(b) {
  const o = { id: String(b.id) }; for (const k in TEXT) o[k] = typeof b[k] === 'string' ? b[k].replace(/[\u0000-\u0008\u000b-\u001f\u007f]/g, '').trim().slice(0, TEXT[k]) : ''
  o.date = /^20\d\d-\d\d-\d\d$/.test(b.date) && !isNaN(new Date(b.date)) ? b.date : ''; o.people = +b.people >= 1 && +b.people <= 999 ? String(Math.round(+b.people)) : ''
  return [o, !ID.test(o.id) ? 'id' : ['occasion', 'date', 'people', 'name', 'reach'].find(k => !o[k]) || (!o.idea && !o.like ? 'idea' : '')]
}
// the pictures as bytes, or null when one of them is not a picture or there are too many
export function pictures(list) { if (!Array.isArray(list)) return []; if (list.length > PICTURES) return null; const all = list.map(p => typeof p === 'string' && p.length < SIZE * 1.4 ? Buffer.from(p, 'base64') : Buffer.alloc(0)); return all.some(p => p.length < 100 || p.length > SIZE || p.readUIntBE(0, 3) !== 0xffd8ff) ? null : all }
