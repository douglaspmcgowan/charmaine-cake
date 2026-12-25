// orders.js: the orders, for whoever has the key. GET lists them, or gives one picture (?picture=ID/1). POST signs in or out, marks one, emails it again, deletes it, or puts back a saved one (web/tools/orders.mjs).
import { store, ID, read, write, body, ours, say, may, knows, cookie } from './_store.js'; import { mail, ready } from './_mail.js'; import { read as form, pictures as photos } from './_form.js'
const site = req => 'https://' + (req.headers['x-forwarded-host'] || req.headers.host), pictures = async o => (await Promise.all(Array.from({ length: o.pictures }, (_, i) => store.get(`pictures/${o.id}/${i + 1}.jpg`)))).filter(Boolean)
export default async function (req, res) {
  if (!['GET', 'POST'].includes(req.method)) return res.status(405).setHeader('Allow', 'GET, POST').end()
  if (req.method === 'POST') {
    if (!ours(req)) return say(res, 403, { wrong: 'site' }); let b; try { b = body(req) } catch { return say(res, 400, { wrong: 'form' }) }
    if ('key' in b) { await new Promise(r => setTimeout(r, 700)); if (!knows(b.key)) return say(res, 401, { wrong: 'key' }); res.setHeader('Set-Cookie', cookie(true)); return say(res, 200, { ok: true }) }      // a wait, so guessing is slow
    if (b.out) { res.setHeader('Set-Cookie', cookie(false)); return say(res, 200, { ok: true }) }
    if (!may(req)) return say(res, 401, { wrong: 'key' })
    if (b.restore) { const [o, wrong] = form(b.restore), p = photos(b.pictures), { state, at, mailed } = b.restore; if (wrong || !p || p.length !== b.restore.pictures || isNaN(Date.parse(at))) return say(res, 400, { wrong: wrong || 'pictures' }); if (await read(o.id)) return say(res, 200, { ok: true, there: true }); await Promise.all(p.map((x, i) => store.put(`pictures/${o.id}/${i + 1}.jpg`, x, 'image/jpeg'))); await write({ ...o, pictures: p.length, state: state === 'answered' ? 'answered' : 'new', at: new Date(at).toISOString(), mailed: !!mailed }); return say(res, 200, { ok: true }) }
    if (!ID.test(b.id)) return say(res, 400, { wrong: 'id' }); const o = await read(b.id); if (!o) return say(res, 404, { wrong: 'id' })
    if (b.remove) { await store.drop([...Array.from({ length: o.pictures }, (_, i) => `pictures/${o.id}/${i + 1}.jpg`), `orders/${o.id}.json`]); return say(res, 200, { ok: true }) }
    if (b.mail) { if (!await mail(o, await pictures(o), site(req))) return say(res, 502, { wrong: 'mail' }); o.mailed = true } else if (['new', 'answered'].includes(b.state)) o.state = b.state; else return say(res, 400, { wrong: 'state' })
    await write(o); return say(res, 200, { ok: true })
  }
  if (!may(req)) return req.query?.picture === undefined ? say(res, 200, { open: false }) : say(res, 401, { wrong: 'key' })
  const p = req.query?.picture; if (p !== undefined) { const [id, n] = String(p).split('/'), b = ID.test(id) && /^[1-9]$/.test(n) && await store.get(`pictures/${id}/${n}.jpg`); if (!b) return say(res, 404, { wrong: 'picture' }); res.setHeader('Content-Type', 'image/jpeg'); res.setHeader('Cache-Control', 'no-store'); return res.status(200).send(b) }
  const all = (await Promise.all((await store.list('orders')).map(f => store.get(f.name)))).filter(Boolean).map(b => JSON.parse(b)).sort((a, b) => a.at < b.at ? 1 : -1); return say(res, 200, { open: true, orders: all, mail: ready() })
}
