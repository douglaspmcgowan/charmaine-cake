// said.mjs: every word that a heading or a yellow button can say, read from the pages themselves, as JSON. words.py bakes them in script, and web/test/parts.mjs checks that none is missing.
import { pageFor, every } from '../js/pages.js'
import { STEPS } from '../js/order.js'
import { CAKES } from '../js/cakes.js'
// what only shows in some states: an order being finished, sent, or read
const SOMETIMES = ['Finish the order', 'Send the order', 'Text the order', 'Email the order', 'Copy the order', 'Order sent', 'New', 'Answered', 'Answer', 'Call', 'Open', 'See the cakes']
const plain = s => s.replace(/<[^>]*>/g, '').replace(/&amp;/g, '&').replace(/&quot;/g, '"')
const read = html => [...html.matchAll(/<h[12][^>]*>(.*?)<\/h[12]>|class="button"[^>]*>(.*?)<\/(?:a|button)>/gs)].map(m => plain(m[1] ?? m[2]))
export const all = () => [...new Set([...['#/orders', '#/order/sent', '#/nowhere', ...STEPS.map(s => '#/order/' + s), ...every()].flatMap(a => read(pageFor(a).html)), ...CAKES.map(c => c.name), ...SOMETIMES].filter(t => !/ \d{4}$/.test(t)).flatMap(t => t.split(/\s+/)))].filter(Boolean).sort()
if (process.argv[1]?.endsWith('said.mjs')) console.log(JSON.stringify(all()))
