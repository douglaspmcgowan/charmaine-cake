// _mail.js: the copy of an order that goes out by email, through Resend. ORDER_TO is who gets it, ORDER_FROM the sender (Resend's own test sender until a domain is set up), RESEND_API_KEY signs it. All three are set at the host and never written here.
const day = s => new Date(s + 'T12:00Z').toLocaleDateString('en-US', { weekday: 'long', month: 'long', day: 'numeric', year: 'numeric', timeZone: 'UTC' })
export const number = id => id.replace(/-/g, '').slice(0, 6).toUpperCase()          // as the visitor is told it, web/js/order.js
export const ROWS = [['Occasion', 'occasion'], ['Date', 'date'], ['Time', 'time'], ['People', 'people'], ['Similar to', 'like'], ['Idea', 'idea'], ['Words on the cake', 'words'], ['Flavour', 'flavour'], ['Allergies', 'allergies'], ['Budget', 'budget'], ['Name', 'name'], ['Contact', 'reach']]
export const ready = () => !!(process.env.RESEND_API_KEY && process.env.ORDER_TO)
export async function mail(o, pictures, site) {
  if (!ready()) return false
  const line = s => String(s).replace(/\s+/g, ' ').trim(), back = /[^\s<>,;"]+@[^\s<>,;"]+\.[^\s<>,;"]+/.exec(o.reach)?.[0], text = `Order ${number(o.id)}\n\n` + ROWS.filter(([, k]) => o[k]).map(([a, k]) => `${a}: ${k === 'date' ? day(o.date) : o[k]}`).join('\n') + `\n\n${pictures.length ? `Pictures: ${pictures.length}, attached\n` : ''}${site}/orders/${o.id}\n`
  try {
    const r = await fetch(process.env.RESEND_URL || 'https://api.resend.com/emails', { method: 'POST', signal: AbortSignal.timeout(12000), headers: { authorization: 'Bearer ' + process.env.RESEND_API_KEY, 'content-type': 'application/json', 'idempotency-key': o.id }, body: JSON.stringify({ from: process.env.ORDER_FROM || "Charmaine's Cakes <onboarding@resend.dev>", to: [process.env.ORDER_TO], ...back ? { reply_to: back } : {}, subject: line(`Cake order ${number(o.id)}: ${o.occasion}, ${day(o.date)}, ${o.name}`).slice(0, 150), text, attachments: pictures.map((b, i) => ({ filename: `picture-${i + 1}.jpg`, content: b.toString('base64') })) }) })
    if (!r.ok) console.error(JSON.stringify({ kind: 'order-mail', status: r.status })); return r.ok
  } catch (e) { console.error(JSON.stringify({ kind: 'order-mail', status: e.name })); return false }
}
