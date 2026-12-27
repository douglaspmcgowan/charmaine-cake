// orders.mjs: a copy of every order, with its pictures, in a folder, and the way back. It never changes an order that is already on the site.
//   ORDERS_KEY=… node web/tools/orders.mjs save FOLDER [SITE]
//   ORDERS_KEY=… node web/tools/orders.mjs restore FOLDER [SITE]
// The folder holds names, phone numbers and emails: keep it private. It cannot be inside this repository, which anyone can read.
import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath } from 'node:url'
const [how, folder, site = 'https://charmaines-cakes.vercel.app'] = process.argv.slice(2), stop = t => { console.error(t); process.exit(1) }
if (!['save', 'restore'].includes(how) || !folder) stop('Say save or restore, and a folder.'); if (!process.env.ORDERS_KEY) stop('Set ORDERS_KEY to the key of the orders page.')
const dir = path.resolve(folder), repo = fileURLToPath(new URL('../..', import.meta.url)); if ((dir + path.sep).startsWith(repo)) stop('Choose a folder outside this repository: orders are private.')
let cookie = ''; const ask = (at, v) => fetch(site + '/api/orders' + at, { headers: { cookie, origin: site, ...v && { 'content-type': 'application/json' } }, ...v && { method: 'POST', body: JSON.stringify(v) } })
const into = await ask('', { key: process.env.ORDERS_KEY }); if (!into.ok) stop('The key was not accepted.'); cookie = into.headers.get('set-cookie').split(';')[0]
if (how === 'save') {
  const r = await ask(''); if (!r.ok) stop('The orders did not open.'); const { orders } = await r.json(); fs.mkdirSync(dir, { recursive: true, mode: 0o700 })
  for (const o of orders) { const pictures = []; for (let i = 1; i <= o.pictures; i++) { const p = await ask(`?picture=${o.id}/${i}`); if (!p.ok) stop(`Picture ${i} of order ${o.id} did not open. The copy is not complete.`); pictures.push(Buffer.from(await p.arrayBuffer()).toString('base64')) } fs.writeFileSync(path.join(dir, o.id + '.json'), JSON.stringify({ restore: o, pictures }), { mode: 0o600 }) }
  console.log(`${orders.length} saved`)
} else {
  let back = 0, there = 0; for (const f of fs.readdirSync(dir).filter(f => f.endsWith('.json'))) { const r = await ask('', JSON.parse(fs.readFileSync(path.join(dir, f)))); if (!r.ok) stop(`${f} was not put back: ${r.status}. ${back} were.`); (await r.json()).there ? there++ : back++ }
  console.log(`${back} put back, ${there} already there`)
}
