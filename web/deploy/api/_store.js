// _store.js: where orders are kept and who may read them. On the host that is a private Vercel Blob store. On a computer, or in the tests, it is the folder named by ORDERS_DIR.
// An order is orders/ID.json, its pictures are pictures/ID/1.jpg and so on. Nothing here has a public address.
import crypto from 'node:crypto'; import fs from 'node:fs/promises'; import path from 'node:path'
const dir = process.env.ORDERS_DIR, blob = dir ? null : await import('@vercel/blob'), at = f => path.join(dir, f)
export const store = dir ? {
  async put(f, data) { await fs.mkdir(path.dirname(at(f)), { recursive: true }); await fs.writeFile(at(f), data) },
  async get(f) { try { return await fs.readFile(at(f)) } catch { return null } },
  async list(p) { try { return await Promise.all((await fs.readdir(at(p))).map(async n => ({ name: p + '/' + n, at: +(await fs.stat(at(p + '/' + n))).mtime }))) } catch { return [] } },
  async drop(fs_) { for (const f of fs_) await fs.rm(at(f), { force: true }) },
} : {
  async put(f, data, contentType) { await blob.put(f, data, { access: 'private', addRandomSuffix: false, allowOverwrite: true, contentType }) },
  async get(f) { const r = await blob.get(f, { access: 'private', useCache: false }); return r?.stream ? Buffer.from(await new Response(r.stream).arrayBuffer()) : null },
  async list(p) { const out = []; let cursor; do { const r = await blob.list({ prefix: p + '/', cursor, limit: 1000 }); out.push(...r.blobs.map(b => ({ name: b.pathname, at: +new Date(b.uploadedAt) }))); cursor = r.hasMore ? r.cursor : null } while (cursor); return out },
  async drop(fs_) { if (fs_.length) await blob.del(fs_) },
}
export const ID = /^[0-9a-f-]{16,40}$/, read = async id => { const b = await store.get(`orders/${id}.json`); return b && JSON.parse(b) }, write = o => store.put(`orders/${o.id}.json`, JSON.stringify(o), 'application/json')

// ---- what every address here asks of a request
export const body = req => { let b = req.body; if (Buffer.isBuffer(b)) b = b.toString(); if (typeof b === 'string') b = JSON.parse(b); if (!b || typeof b !== 'object' || Array.isArray(b)) throw new Error('not an object'); return b }
export const ours = req => { const from = req.headers.origin; return !!from && URL.canParse(from) && [req.headers.host, req.headers['x-forwarded-host']].includes(new URL(from).host) }                  // sent by this site's own pages
export const say = (res, code, v) => { res.setHeader('Cache-Control', 'no-store'); return res.status(code).json(v) }

// ---- who may read them: whoever knows ORDERS_KEY. Signing in leaves a cookie that scripts cannot read, good for 30 days, and for nothing once the key is changed
const key = () => process.env.ORDERS_KEY || '', sign = t => crypto.createHmac('sha256', key()).update('orders ' + t).digest('hex'), same = (a, b) => crypto.timingSafeEqual(...[a, b].map(x => crypto.createHash('sha256').update(String(x)).digest()))
export const knows = k => key().length >= 12 && same(k, key())
export const cookie = on => { const t = Date.now() + 30 * 864e5; return `orders=${on ? t + '.' + sign(t) : ''}; Path=/api; HttpOnly; Secure; SameSite=Strict; Max-Age=${on ? 30 * 86400 : 0}` }
export const may = req => { const [t, s] = (/(?:^|; )orders=([\d]+\.[0-9a-f]+)/.exec(req.headers.cookie || '')?.[1] || '.').split('.'); return !!t && key().length >= 12 && +t > Date.now() && same(s, sign(t)) }
