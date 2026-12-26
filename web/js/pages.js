// pages.js: the real page behind the icing, one function for each address. Each gives { title, html, name } and is plain HTML that works without the icing.
import { CAKES, GROUPS, inGroup, bySlug } from './cakes.js'
import { order, STEPS, TITLES, KINDS, DETAILS, iso, day, rows, ways, unanswered, number, answered } from './order.js'
import { pictures, MOST } from './pictures.js'; import { inbox, shows } from './inbox.js'
import { SIDES } from './sides.js'
import { ORDER, FRONT } from '../settings.js'
import { esc, w, big, button, quiet, menu, step, type, pick, dayOf, field, area, ask, wrong, files, user, cake as picture, STATES } from './parts.js'
const slug = s => s.toLowerCase().replace(/\W+/g, '-')
const top = here => `<nav class="top" aria-label="Site">${quiet("Charmaine's Cakes", '#/', '', 'quiet home-link')}<span>${menu('Cakes', '#/cakes', here === 'cakes')}${menu('Order', '#/order', here === 'order')}</span></nav>`
const alt = c => `${c.name}: ${c.details.join(', ').toLowerCase()}`

const foot = here => `<footer class="foot">${here === 'privacy' ? '' : quiet('Privacy', '#/privacy')}${ORDER.email ? quiet('Write to Charmaine', 'mailto:' + ORDER.email) : ''}</footer>`
const some = (id, k) => { const x = Math.sin(+id * 12.9898 + k * 78.233) * 43758.5453; return x - Math.floor(x) - .5 }, placed = id => `style="--dx:${(some(id, 1) * 2).toFixed(2)};--dy:${(some(id, 2) * 2).toFixed(2)};--s:${(1 + some(id, 3) * .13).toFixed(3)}"`      // no two cakes are put down quite in line
const home = () => ({ name: 'home', title: "Charmaine's Cakes", html: `<div class="home"><h1 tabindex="-1"><span data-words="cream" data-span class="one">Charmaine's</span> <span data-words="cream" data-span class="two">Cakes</span></h1>
<div class="cake front" data-cake="${FRONT}" ${SIDES[FRONT] ? 'data-turns ' : ''}role="img" aria-label="${esc(alt(CAKES.find(c => c.id === FRONT.slice(0, 3))))}"></div>${button('See the cakes', '#/cakes')}${quiet('Order a cake', '#/order')}</div>` })

const listOf = g => CAKES.filter(c => !g || inGroup(c, g)), groupOf = o => GROUPS.find(g => slug(g) === o)
const SOME = ['025', '036', '003']                                            // the three that stand for all of them, the back one first
const cakes = occasion => {
  const pick = groupOf(occasion), list = listOf(pick), at = pick ? 'for/' + slug(pick) + '/' : ''; if (occasion && !pick) return lost()
  return { name: 'cakes', part: pick || 'All', title: pick === 'Others' ? 'Other cakes' : pick ? pick + ' cakes' : 'Cakes', about: `${list.length} ${pick && pick !== 'Others' ? pick.toLowerCase() + ' ' : pick ? 'other ' : ''}cakes made by Charmaine.`, html: `${top('cakes')}${big('Cakes')}
<nav aria-label="Occasion"><ul class="kinds types">${['All', ...GROUPS].map(o => { const ids = o === 'All' ? SOME : [KINDS[o] || KINDS['Something else']]; return `<li ${placed(ids[0])}>${type(o, '#/cakes' + (o === 'All' ? '' : '/for/' + slug(o)), o === (pick || 'All'), ids)}</li>` }).join('')}</ul></nav>
<ul class="cakes" data-part>${list.map(c => `<li ${placed(c.id)}><a href="#/cakes/${at}${c.slug}">${picture(c.id, alt(c))}${w(c.name, 'brown', 'class="name"')}</a></li>`).join('')}</ul>${foot()}` }
}
const cake = (s, occasion) => {
  const pick = groupOf(occasion), list = listOf(pick), i = list.findIndex(c => c.slug === s), c = list[i]; if (!c || occasion && !pick) return lost(); const n = list.length, p = list[(i + n - 1) % n], x = list[(i + 1) % n], at = '#/cakes' + (pick ? '/for/' + slug(pick) : '')
  return { name: 'cake', title: c.name, about: `${alt(c)}. ${c.occasion ? c.occasion + ' cake' : 'Cake'} made by Charmaine in ${c.year}.`, same: '#/cakes/' + c.slug, picture: c.id, html: `${top('cakes')}<div class="one-cake">${big(c.name)}
<div class="cake" data-cake="${c.id}" ${SIDES[c.id] ? 'data-turns ' : ''}role="img" aria-label="${esc(alt(c))}"></div>
<div class="about">${c.occasion ? `<p>${w(`${c.occasion}, ${c.year}`)}</p>` : `<p>${w(String(c.year))}</p>`}<ul class="details" aria-label="Details">${c.details.slice(0, 3).map(d => `<li>${w(d)}</li>`).join('')}</ul>
${button('Make one like this', '#/order', `data-like="${c.slug}"`)}</div>
${n > 1 ? `<nav class="pair" aria-label="More cakes">${quiet('Previous', at + '/' + p.slug, `aria-label="Previous: ${esc(p.name)}"`)}${quiet(`${i + 1} of ${n}`, at, `aria-label="${i + 1} of ${n}, back to the list"`)}${quiet('Next', at + '/' + x.slug, `aria-label="Next: ${esc(x.name)}"`)}</nav>` : ''}</div>${foot()}` }
}

// ---- the order, one thing at a time
const kind = (k, id, on) => `<li ${placed(id)}>${pick('occasion', k, on, id)}</li>`
let month = null
export const turnMonth = d => { month = new Date(month.getFullYear(), month.getMonth() + d, 1) }
export function calendar() {
  const o = order.get(), now = new Date(), today = iso(now); if (!month) { const d = o.date >= today ? new Date(o.date + 'T12:00') : now; month = new Date(d.getFullYear(), d.getMonth(), 1) } const y = month.getFullYear(), m = month.getMonth(), first = new Date(y, m, 1).getDay(), n = new Date(y, m + 1, 0).getDate(), back = y > now.getFullYear() || m > now.getMonth(), days = Array.from({ length: n }, (_, i) => iso(new Date(y, m, i + 1))), stop = days.includes(o.date) ? o.date : days.find(d => d >= today)
  return `<div class="month">${quiet('Earlier', '', `data-month="-1" aria-label="Earlier month" ${back ? '' : 'disabled'}`)}<h2 aria-live="polite" data-words="brown">${month.toLocaleDateString('en-US', { month: 'long', year: 'numeric' })}</h2>${quiet('Later', '', 'data-month="1" aria-label="Later month"')}</div>
<div class="days" role="group" aria-label="Day">${['S', 'M', 'T', 'W', 'T', 'F', 'S'].map(d => `<span class="week" aria-hidden="true">${w(d)}</span>`).join('')}${days.map((d, i) => dayOf(i + 1, d, { off: d < today, on: d === o.date, stop: d === stop, say: day(d), first: i ? 0 : first + 1 })).join('')}</div>`
}
const said = 'aria-describedby="wrong" required', own = id => `aria-describedby="wrong-${id}" required`
// example pictures: printed on sugar sheets and laid on the page
const prints = more => pictures.get().length ? `<ul class="prints" aria-label="Pictures">${pictures.get().map((p, i) => `<li ${placed(i + 3)}>${picture('own-' + p.id, `Picture ${i + 1}`)}${more ? quiet('Remove', '', `data-unpicture="${p.id}" aria-label="Remove picture ${i + 1}"`) : ''}</li>`).join('')}</ul>` : ''
export const examples = () => prints(true) + (pictures.get().length < MOST ? `<p class="add">${quiet(pictures.get().length ? 'Add another picture' : 'Add pictures', '', 'data-add')}${files()}</p>` : '') + '<p class="done" role="status" data-said></p>'
const ASK = {
  occasion: o => `<div role="radiogroup" aria-label="Occasion" id="occasion"><ul class="kinds">${Object.entries(KINDS).map(([k, id]) => kind(k, id, k === o.occasion)).join('')}</ul></div>`,
  date: o => `<div data-calendar id="date">${calendar()}</div>`,
  people: o => `<div class="count">${step('-5', 'data-by="-5" aria-label="-5 people"')}${field('people', o.people, `inputmode="numeric" pattern="[0-9]*" maxlength="6" autocomplete="off" aria-label="People" ${said}`, 'field number')}${step('+5', 'data-by="5" aria-label="+5 people"')}</div>`,
  idea: o => { const c = o.like && bySlug(o.like); return `${c ? `<div class="like">${picture(c.id, alt(c))}<p>${w('Like ' + c.name)}</p>${quiet('Remove', '', `data-unlike aria-label="Remove ${esc(c.name)}"`)}</div>` : ''}${ask('idea', c ? 'Changes, optional' : 'What the cake should be')}${area('idea', o.idea, `maxlength="1500" ${c ? 'aria-describedby="wrong"' : said}`)}<div data-pictures>${examples()}</div>` },
  details: o => DETAILS.map(([k, t]) => ask(k, t + ', optional') + area(k, o[k], `maxlength="${k === 'budget' ? 100 : 200}" rows="1" autocomplete="off"`)).join(''),
  contact: o => `${ask('name', 'Name')}${field('name', o.name, `maxlength="100" autocomplete="name" ${own('name')}`)}${wrong('name')}${ask('reach', 'Phone or email')}${field('reach', o.reach, `maxlength="200" autocomplete="email" autocapitalize="off" spellcheck="false" ${own('reach')}`)}${wrong('reach')}`,
  summary: o => { const c = o.like && bySlug(o.like); return `<dl class="summary">${rows(c?.name).map(([a, b, s]) => `<div><dt>${w(a)}</dt><dd>${w(b || 'Not answered')}</dd><dd class="alter">${quiet(b ? 'Change' : 'Add', '#/order/' + s, `aria-label="${b ? 'Change' : 'Add'} ${a.toLowerCase()}"`)}</dd></div>`).join('')}</dl><div data-pictures>${prints()}</div>` }
}
const orderPage = s => {
  const i = Math.max(0, STEPS.indexOf(s || 'occasion')), step = STEPS[i], title = TITLES[step], o = order.get(), last = i === STEPS.length - 1, c = o.like && bySlug(o.like) || CAKES.find(c => c.id === KINDS[o.occasion]), out = ways(), left = last && unanswered()
  return { name: 'order', part: step, step, title: `${title}, step ${i + 1} of ${STEPS.length}`, about: 'Order a custom cake from Charmaine: the occasion, the date, how many people and what the cake should be.', html: `${top('order')}<form class="order at-${step}${c && i ? ' with' : ''}" data-part novalidate>${c && i ? `<div class="stand">${picture(c.id, alt(c))}</div>` : ''}<div class="step-page">${big(title)}<p class="where">${w(`${i + 1} of ${STEPS.length}`)}</p>${ASK[step](o)}${last ? `<p class="note">${w('Talk to Charmaine about price, deposits, changes and allergies.')}</p>` : ''}${step === 'contact' || last ? '' : wrong()}
<div class="go">${left ? button('Finish the order', '#/order/' + left) : last ? out.map(([k, t], j) => j ? quiet(t, '', `data-send="${k}"`) : button(t, '', `type="button" data-send="${k}"`)).join('') : button('Continue', '', 'type="submit"')}${last ? quiet('Start again', '', 'data-clear') : i || o.seen ? quiet('Back', '#/order/' + (o.seen ? 'summary' : STEPS[i - 1])) : order.last() ? quiet('Undo start again', '', 'data-undo') : ''}</div><p class="done" role="status" data-done></p></div></form>${foot()}` }
}
const sent = () => { const o = order.get(); return o.sent ? { name: 'sent', title: 'Order sent', about: 'The order was sent.', html: `${top('order')}<div class="read sent">${big('Order sent')}${o.number ? `<p class="number">${w('Order ' + o.number)}</p>
` : ''}<p>${w('The answer goes to ' + o.sent)}</p>${answered().length ? `<dl class="summary">${answered().map(([t, v]) => `<div><dt>${w(t)}</dt><dd>${w(v)}</dd></div>`).join('')}</dl>` : ''}<div class="go">${button('See the cakes', '#/cakes')}${quiet('Order another', '#/order')}</div></div>${foot()}` } : orderPage() }
// ---- the orders that came in. Not linked from anywhere: Charmaine opens /orders
const ABOUT = 'For Charmaine.', short = s => new Date(s + 'T12:00').toLocaleDateString('en-US', { month: 'long', day: 'numeric', year: 'numeric' }), group = (t, all) => all.length ? `<h2>${w(t)}</h2><dl class="summary">${all.map(o => `<div><dt>${w(`${short(o.date)}, ${o.people} people`)}</dt><dd>${w(`${o.name}, ${o.occasion}`)}</dd><dd class="alter">${quiet('Open', '#/orders/' + o.id, `aria-label="Open the order from ${esc(o.name)}"`)}</dd></div>`).join('')}</dl>` : ''
const orders = () => { const by = k => inbox.orders.filter(o => o.state === k).sort((a, b) => a.date < b.date ? -1 : 1), says = t => `<p class="note">${w(t)}</p>`
  return { name: 'orders', title: 'Orders', about: ABOUT, html: `${top()}${inbox.open ? `<div class="read desk">${big('Orders')}${inbox.orders.length ? group('New', by('new')) + group('Answered', by('answered')) : says('No orders yet.')}<div class="go">${quiet('Sign out', '', 'data-out')}</div></div>` : `<form class="order desk" novalidate>${big('Orders')}${inbox.lost ? says('The orders did not open. Try again in a minute.') : ''}${user('Charmaine')}${ask('key', 'Key')}${field('key', '', 'type="password" autocomplete="current-password" aria-describedby="wrong" required')}${wrong()}<div class="go">${button('Open', '', 'type="submit"')}</div></form>`}${foot()}` } }
const FULL = [['Occasion', 'occasion'], ['Date', 'date'], ['Time', 'time'], ['People', 'people'], ['Similar to', 'like'], ['Idea', 'idea'], ...DETAILS.slice(1).map(([k, t]) => [t, k]), ['Contact', 'reach']]
const orderIn = id => { if (!inbox.open) return orders(); const o = inbox.orders.find(o => o.id === id); if (!o) return lost(); const mail = /[^\s<>,;"]+@[^\s<>,;"]+/.exec(o.reach)?.[0], tel = o.reach.replace(/[^\d+]/g, ''), new_ = o.state === 'new'
  return { name: 'order-in', title: o.name, about: ABOUT, html: `${top()}<div class="read desk">${big(o.name)}<p class="number">${w('Order ' + number(o.id))}</p>
<dl class="summary">${FULL.filter(([, k]) => o[k]).map(([t, k]) => `<div><dt>${w(t)}</dt><dd>${w(k === 'date' ? day(o.date) : o[k])}</dd></div>`).join('')}</dl>
${o.pictures ? `<ul class="prints large" aria-label="Pictures">${Array.from({ length: o.pictures }, (_, i) => `<li ${placed(i + 3)}>${picture(shows(o, i + 1), `Picture ${i + 1}`)}</li>`).join('')}</ul>` : ''}${o.mailed || !inbox.mail ? '' : `<p class="note">${w('This order was not emailed.')}</p>`}
<div class="go">${mail ? button('Answer', `mailto:${esc(encodeURIComponent(mail).replace('%40', '@'))}?subject=${encodeURIComponent('Your cake order')}`) : tel ? button('Call', 'tel:' + tel) : ''}${quiet(new_ ? 'Mark answered' : 'Mark new', '', `data-mark="${new_ ? 'answered' : 'new'}"`)}${!o.mailed && inbox.mail ? quiet('Email it', '', 'data-mail') : ''}${quiet('Delete', '', 'data-remove')}${quiet('All orders', '#/orders')}</div><p class="done" role="status" data-done></p></div>${foot()}` } }
const privacy = () => ({ name: 'privacy', title: 'Privacy', about: 'What this site keeps and what it does not.', html: `${top()}<article class="read">${big('Privacy')}<h2>${w('Orders')}</h2><p>${w('An order is saved in this browser while you make it. When you send it, the site keeps your answers and pictures for Charmaine and emails a copy to the person who looks after her orders. Nobody else is given them. To have an order deleted, say so when you are answered.')}</p>
<h2>${w('Visits')}</h2><p>${w('There are no cookies, ads or visitor tracking. Vercel, which hosts the site and stores the orders, receives your internet address and browser type to deliver each page.')}</p><h2>${w('Errors')}</h2><p>${w('If a page breaks, the site is told which page it was and what the error said. Your answers are never included.')}</p><p>${w('Last changed December 25, 2026.')}</p></article>${foot('privacy')}` })
const lost = () => ({ name: 'lost', title: 'Page not found', missing: true, html: `${top()}${big('Page not found')}<p class="go">${button('See the cakes', '#/cakes')}</p>${foot()}` })

// every part in every state, for whoever changes them. Not linked from the site and left out of the built one
const parts = () => ({ name: 'parts', title: 'Parts', html: `${top('cakes')}${big('Parts')}<div class="parts">${STATES().map(([t, h]) => `<section><h2>${w(t)}</h2>${h}</section>`).join('')}</div>` })

export function pageFor(hash) {
  const p = hash.replace(/^#?\/?/, '').replace(/[?#].*$/, '').split('/').filter(Boolean)
  if (!p.length) return home(); if (p.length > ({ cakes: p[1] === 'for' ? 4 : 2, order: 2, orders: 2 }[p[0]] || 1)) return lost(); if (p[0] === 'cakes') return p[1] === 'for' ? p[3] ? cake(p[3], p[2]) : cakes(p[2]) : p[1] ? cake(p[1]) : cakes(); if (p[0] === 'order' && p[1] === 'sent') return sent(); if (p[0] === 'order' && (!p[1] || STEPS.includes(p[1]))) return orderPage(p[1]); if (p[0] === 'orders') return p[1] ? orderIn(p[1]) : orders(); if (p[0] === 'privacy') return privacy(); if (p[0] === 'parts' && globalThis.document && !document.documentElement.dataset.real) return parts(); return lost()
}
export const every = () => ['#/', '#/cakes', ...GROUPS.map(g => '#/cakes/for/' + slug(g)), ...CAKES.map(c => '#/cakes/' + c.slug), '#/order', '#/privacy']          // the addresses a search engine should know
