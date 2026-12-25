// order.js: takes an order from the site. It is checked, kept, and only then a copy is emailed, so an order is never lost because an email was.
import { store, read, write, body, ours, say } from './_store.js'; import { read as form, pictures } from './_form.js'; import { mail } from './_mail.js'
const HOUR = 40       // orders taken in an hour, so nobody can fill the store
export default async function (req, res) {
  if (req.method !== 'POST') return res.status(405).setHeader('Allow', 'POST').end()
  if (!ours(req)) return say(res, 403, { wrong: 'site' })
  let b; try { b = body(req) } catch { return say(res, 400, { wrong: 'form' }) }
  const [o, bad] = form(b), wrong = bad || (Date.parse(o.date) < Date.now() - 2 * 864e5 ? 'date' : ''), photos = pictures(b.pictures); if (wrong || !photos) return say(res, 400, { wrong: wrong || 'pictures' })
  try {
    if (await read(o.id)) return say(res, 200, { ok: true })                         // sent twice: the first one was kept
    const since = Date.now() - 36e5, late = (await store.list('orders')).filter(f => f.at > since); if (late.length >= HOUR && (await Promise.all(late.map(f => store.get(f.name)))).filter(f => f && Date.parse(JSON.parse(f).at) > since).length >= HOUR) return say(res, 429, { wrong: 'busy' })          // read only when there are many: marked or put back orders are not new ones
    await Promise.all(photos.map((p, i) => store.put(`pictures/${o.id}/${i + 1}.jpg`, p, 'image/jpeg')))
    Object.assign(o, { pictures: photos.length, state: 'new', at: new Date().toISOString(), mailed: false }); await write(o)
  } catch (e) { console.error(JSON.stringify({ kind: 'order-lost', what: String(e?.message).slice(0, 200) })); return say(res, 503, { wrong: 'store' }) }
  if (await mail(o, photos, 'https://' + (req.headers['x-forwarded-host'] || req.headers.host))) await write({ ...o, mailed: true }).catch(() => { })
  return say(res, 200, { ok: true })
}
