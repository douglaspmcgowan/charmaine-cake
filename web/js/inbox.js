// inbox.js: the orders that came in, for whoever has the key. Read from the site's own address each time the page is opened, and never kept in the browser.
import { give } from './cakeart.js'; import { sheet } from './pictures.js'
export const inbox = { open: false, lost: false, orders: [], mail: false }
const ask = (at, v) => fetch('/api/orders' + at, v ? { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify(v) } : {})
export async function load() { try { const r = await ask(''); const v = r.ok ? await r.json() : {}; inbox.lost = !r.ok; inbox.open = !!v.open; inbox.orders = v.orders || []; inbox.mail = !!v.mail } catch { inbox.lost = true; inbox.open = false; inbox.orders = [] } }
export async function tell(v) { try { const r = await ask('', v); return r.ok ? '' : r.status === 401 ? 'key' : r.status === 502 ? 'mail' : 'lost' } catch { return 'lost' } }
export const shows = (o, n) => `own-${o.id}-${n}`
const had = new Set(); export async function look(o, then) { for (let n = 1; n <= o.pictures; n++) { const id = shows(o, n); if (had.has(id)) continue; try { const i = new Image(); i.src = `/api/orders?picture=${o.id}/${n}`; await i.decode(); had.add(id); give(id, sheet(i, n)); then() } catch { } } }
