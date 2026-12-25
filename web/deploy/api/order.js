// order.js: takes an order from the site. It is checked, kept, and only then a copy is emailed, so an order is never lost because an email was.
import { store, ID, read, write, body, ours, say } from './_store.js'; import { mail } from './_mail.js'
const TEXT = { occasion: 40, time: 200, idea: 1500, like: 80, words: 200, flavour: 200, allergies: 300, budget: 100, name: 100, reach: 200 }, PICTURES = 4, SIZE = 750e3, HOUR = 40       // the most of each. HOUR: orders taken in an hour, so nobody can fill the store
export default async function (req, res) {
  if (req.method !== 'POST') return res.status(405).setHeader('Allow', 'POST').end()
  if (!ours(req)) return say(res, 403, { wrong: 'site' })
  let b; try { b = body(req) } catch { return say(res, 400, { wrong: 'form' }) }
  const o = { id: String(b.id) }; for (const k in TEXT) o[k] = typeof b[k] === 'string' ? b[k].replace(/[\u0000-\u0008\u000b-\u001f\u007f]/g, '').trim().slice(0, TEXT[k]) : ''
  o.date = /^20\d\d-\d\d-\d\d$/.test(b.date) && !isNaN(new Date(b.date)) ? b.date : ''; o.people = +b.people >= 1 && +b.people <= 999 ? String(Math.round(+b.people)) : ''
  const wrong = !ID.test(o.id) ? 'id' : ['occasion', 'date', 'people', 'name', 'reach'].find(k => !o[k]) || (!o.idea && !o.like ? 'idea' : '') || (Date.parse(o.date) < Date.now() - 2 * 864e5 ? 'date' : ''); if (wrong) return say(res, 400, { wrong })
  const list = Array.isArray(b.pictures) ? b.pictures : []; if (list.length > PICTURES) return say(res, 400, { wrong: 'pictures' })
  const pictures = list.map(p => typeof p === 'string' && p.length < SIZE * 1.4 ? Buffer.from(p, 'base64') : Buffer.alloc(0)); if (pictures.some(p => p.length < 100 || p.length > SIZE || p.readUIntBE(0, 3) !== 0xffd8ff)) return say(res, 400, { wrong: 'pictures' })
  try {
    if (await read(o.id)) return say(res, 200, { ok: true })                         // sent twice: the first one was kept
    const since = Date.now() - 36e5; if ((await store.list('orders')).filter(f => f.at > since).length >= HOUR) return say(res, 429, { wrong: 'busy' })
    await Promise.all(pictures.map((p, i) => store.put(`pictures/${o.id}/${i + 1}.jpg`, p, 'image/jpeg')))
    Object.assign(o, { pictures: pictures.length, state: 'new', at: new Date().toISOString(), mailed: false }); await write(o)
  } catch (e) { console.error(JSON.stringify({ kind: 'order-lost', what: String(e?.message).slice(0, 200) })); return say(res, 503, { wrong: 'store' }) }
  if (await mail(o, pictures, 'https://' + (req.headers['x-forwarded-host'] || req.headers.host))) await write({ ...o, mailed: true }).catch(() => { })
  return say(res, 200, { ok: true })
}
