// pages.js: the real page behind the icing, one function for each address. Each gives { title, html, name } and is plain HTML that works without the icing.
import { CAKES, GROUPS, inGroup, bySlug } from './cakes.js'
import { order, STEPS, TITLES, KINDS, iso, day, rows, ways } from './order.js'
import { SIDES } from './sides.js'
import { ORDER } from '../settings.js'
const esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' })[c]), slug = s => s.toLowerCase().replace(/\W+/g, '-')
export const w = (text, tone = 'brown', more = '') => `<span data-words="${tone}" ${more}>${esc(text)}</span>`
const button = (text, to, more = '') => to ? `<a class="button" data-button href="${to}" ${more}>${w(text, 'brown', 'data-fit')}</a>` : `<button class="button" data-button ${more}>${w(text, 'brown', 'data-fit')}</button>`
const quiet = (text, to, more = '') => to ? `<a class="quiet" href="${to}" ${more}>${w(text, 'brown', 'data-fit')}</a>` : `<button type="button" class="quiet" ${more}>${w(text, 'brown', 'data-fit')}</button>`
const top = here => `<nav class="top" aria-label="Site">${quiet("Charmaine's Cakes", '#/', 'class="quiet home-link"').replace('class="quiet" ', '')}<span>${quiet('Cakes', '#/cakes', here === 'cakes' ? 'aria-current="page"' : '')}${quiet('Order', '#/order', here === 'order' ? 'aria-current="page"' : '')}</span></nav>`
const alt = c => `${c.name}: ${c.details.join(', ').toLowerCase()}`

const foot = here => `<footer class="foot">${here === 'privacy' ? '' : quiet('Privacy', '#/privacy')}${ORDER.email ? quiet('Write to Charmaine', 'mailto:' + ORDER.email) : ''}</footer>`
const some = (id, k) => { const x = Math.sin(+id * 12.9898 + k * 78.233) * 43758.5453; return x - Math.floor(x) - .5 }, placed = id => `style="--dx:${(some(id, 1) * 2).toFixed(2)};--dy:${(some(id, 2) * 2).toFixed(2)};--s:${(1 + some(id, 3) * .13).toFixed(3)}"`      // no two cakes are put down quite in line
const home = () => ({ name: 'home', title: "Charmaine's Cakes", html: `<div class="home"><h1 tabindex="-1"><span data-words="cream" data-span class="one">Charmaine's</span> <span data-words="cream" data-span class="two">Cakes</span></h1>
<div class="crown" role="img" aria-label="Crown on a pillow, a cake Charmaine made in 2014"></div>${button('See the cakes', '#/cakes')}${quiet('Order a cake', '#/order')}</div>` })

const listOf = g => CAKES.filter(c => !g || inGroup(c, g)), groupOf = o => GROUPS.find(g => slug(g) === o)
const cakes = occasion => {
  const pick = groupOf(occasion), list = listOf(pick), at = pick ? 'for/' + slug(pick) + '/' : ''; if (occasion && !pick) return lost()
  return { name: 'cakes', part: pick || 'All', title: pick === 'Others' ? 'Other cakes' : pick ? pick + ' cakes' : 'Cakes', about: `${list.length} ${pick && pick !== 'Others' ? pick.toLowerCase() + ' ' : pick ? 'other ' : ''}cakes made by Charmaine.`, html: `${top('cakes')}<h1 tabindex="-1" class="big" data-words="cream">Cakes</h1>
<nav aria-label="Occasion"><ul class="choices">${['All', ...GROUPS].map(o => { const on = o === (pick || 'All'), n = listOf(o === 'All' ? null : o).length; return `<li><a class="choice" ${on ? 'data-button aria-current="true"' : ''} href="#/cakes${o === 'All' ? '' : '/for/' + slug(o)}">${w(`${o} ${n}`, 'brown', 'data-fit')}</a></li>` }).join('')}</ul></nav>
<ul class="cakes" data-part>${list.map(c => `<li ${placed(c.id)}><a href="#/cakes/${at}${c.slug}"><span class="cake" data-cake="${c.id}" role="img" aria-label="${esc(alt(c))}"></span>${w(c.name, 'brown', 'class="name"')}</a></li>`).join('')}</ul>${foot()}` }
}
const cake = (s, occasion) => {
  const pick = groupOf(occasion), list = listOf(pick), i = list.findIndex(c => c.slug === s), c = list[i]; if (!c || occasion && !pick) return lost(); const n = list.length, p = list[(i + n - 1) % n], x = list[(i + 1) % n], at = '#/cakes' + (pick ? '/for/' + slug(pick) : '')
  return { name: 'cake', title: c.name, about: `${alt(c)}. ${c.occasion ? c.occasion + ' cake' : 'Cake'} made by Charmaine in ${c.year}.`, same: '#/cakes/' + c.slug, picture: c.id, html: `${top('cakes')}<div class="one-cake"><h1 tabindex="-1" class="big" data-words="cream">${esc(c.name)}</h1>
<div class="cake" data-cake="${c.id}" ${SIDES[c.id] ? `data-turns tabindex="0" role="slider" aria-label="${esc(alt(c))}" aria-valuemin="0" aria-valuemax="359" aria-valuenow="0" aria-valuetext="0 degrees"` : `role="img" aria-label="${esc(alt(c))}"`}></div>
<div class="about">${c.occasion ? `<p>${w(`${c.occasion}, ${c.year}`)}</p>` : `<p>${w(String(c.year))}</p>`}<ul class="details" aria-label="Details">${c.details.slice(0, 3).map(d => `<li>${w(d)}</li>`).join('')}</ul>
${button('Make one like this', '#/order', `data-like="${c.slug}"`)}</div>
${n > 1 ? `<nav class="pair" aria-label="More cakes">${quiet('Previous', at + '/' + p.slug, `aria-label="Previous: ${esc(p.name)}"`)}${quiet(`${i + 1} of ${n}`, at, `aria-label="${i + 1} of ${n}, back to the list"`)}${quiet('Next', at + '/' + x.slug, `aria-label="Next: ${esc(x.name)}"`)}</nav>` : ''}</div>${foot()}` }
}

// ---- the order, one thing at a time
const kind = (k, id, on) => `<li ${placed(id)}><label class="kind"><input type="radio" name="occasion" value="${esc(k)}" ${on ? 'checked' : ''} required aria-describedby="wrong"><span class="cake" data-cake="${id}" aria-hidden="true"></span><span class="choice wide" ${on ? 'data-button' : ''}>${w(k, 'brown', 'data-fit')}</span></label></li>`
let month = null
export const turnMonth = d => { month = new Date(month.getFullYear(), month.getMonth() + d, 1) }
export function calendar() {
  const o = order.get(), now = new Date(), today = iso(now); if (!month) { const d = o.date >= today ? new Date(o.date + 'T12:00') : now; month = new Date(d.getFullYear(), d.getMonth(), 1) } const y = month.getFullYear(), m = month.getMonth(), first = new Date(y, m, 1).getDay(), n = new Date(y, m + 1, 0).getDate(), back = y > now.getFullYear() || m > now.getMonth(), days = Array.from({ length: n }, (_, i) => iso(new Date(y, m, i + 1))), stop = days.includes(o.date) ? o.date : days.find(d => d >= today)
  return `<div class="month"><button type="button" class="quiet" data-month="-1" aria-label="Earlier month" ${back ? '' : 'disabled'}>${w('Earlier', 'brown', 'data-fit')}</button><h2 aria-live="polite" data-words="brown">${month.toLocaleDateString('en-US', { month: 'long', year: 'numeric' })}</h2><button type="button" class="quiet" data-month="1" aria-label="Later month">${w('Later', 'brown', 'data-fit')}</button></div>
<div class="days" role="group" aria-label="Day">${['S', 'M', 'T', 'W', 'T', 'F', 'S'].map(d => `<span class="week" aria-hidden="true">${w(d)}</span>`).join('')}${days.map((d, i) => `<button type="button" ${i ? '' : `style="grid-column:${first + 1}"`} data-day="${d}" ${d < today ? 'disabled' : d === o.date ? 'data-button aria-pressed="true"' : 'aria-pressed="false"'} tabindex="${d === stop ? 0 : -1}" aria-label="${day(d)}">${w(String(i + 1), 'brown', 'data-fit')}</button>`).join('')}</div>`
}
const said = 'aria-describedby="wrong" required'
const ASK = {
  occasion: o => `<div role="radiogroup" aria-label="Occasion" id="occasion"><ul class="kinds">${Object.entries(KINDS).map(([k, id]) => kind(k, id, k === o.occasion)).join('')}</ul></div>`,
  date: () => `<div data-calendar id="date">${calendar()}</div>`,
  people: o => `<div class="count"><button type="button" class="step" data-button data-by="-5" aria-label="-5 people">${w('-5', 'brown', 'data-fit')}</button><input class="field number" data-field id="people" name="people" inputmode="numeric" pattern="[0-9]*" maxlength="3" autocomplete="off" aria-label="People" ${said} value="${esc(o.people)}"><button type="button" class="step" data-button data-by="5" aria-label="+5 people">${w('+5', 'brown', 'data-fit')}</button></div>`,
  idea: o => { const c = o.like && bySlug(o.like); return `${c ? `<div class="like"><span class="cake" data-cake="${c.id}" role="img" aria-label="${esc(alt(c))}"></span><p>${w('Like ' + c.name)}</p>${quiet('Remove', '', `data-unlike aria-label="Remove ${esc(c.name)}"`)}</div>` : ''}<label class="ask" for="idea">${w(c ? 'Changes, optional' : 'What the cake should be')}</label><textarea class="field" data-field id="idea" name="idea" maxlength="600" ${c ? 'aria-describedby="wrong"' : said}>${esc(o.idea)}</textarea>` },
  contact: o => `<label class="ask" for="name">${w('Name')}</label><input class="field" data-field id="name" name="name" autocomplete="name" ${said} value="${esc(o.name)}"><label class="ask" for="reach">${w('Phone or email')}</label><input class="field" data-field id="reach" name="reach" autocomplete="email" autocapitalize="off" spellcheck="false" ${said} value="${esc(o.reach)}">`,
  summary: o => { const c = o.like && bySlug(o.like); return `<dl class="summary">${rows(c?.name).map(([a, b, s]) => `<div><dt>${w(a)}</dt><dd>${w(b || 'Not answered')}</dd><dd class="alter">${quiet(b ? 'Change' : 'Add', '#/order/' + s, `aria-label="${b ? 'Change' : 'Add'} ${a.toLowerCase()}"`)}</dd></div>`).join('')}</dl>` }
}
const orderPage = s => {
  const i = Math.max(0, STEPS.indexOf(s || 'occasion')), step = STEPS[i], title = TITLES[step], o = order.get(), last = i === STEPS.length - 1, c = o.like && bySlug(o.like) || CAKES.find(c => c.id === KINDS[o.occasion]), out = ways()
  return { name: 'order', part: step, step, title: `${title}, step ${i + 1} of ${STEPS.length}`, about: 'Order a custom cake from Charmaine: the occasion, the date, how many people and what the cake should be.', html: `${top('order')}<form class="order at-${step}${c && i ? ' with' : ''}" data-part novalidate>${c && i ? `<div class="stand"><span class="cake" data-cake="${c.id}" role="img" aria-label="${esc(alt(c))}"></span></div>` : ''}<div class="step-page"><h1 tabindex="-1" class="big" data-words="cream">${title}</h1><p class="where">${w(`${i + 1} of ${STEPS.length}`)}</p>${ASK[step](o)}<div class="wrong" id="wrong" role="alert" data-wrong></div>
${last && !ORDER.email && !ORDER.phone ? `<p class="note">${w('This page does not send the order. Copy it and send it to Charmaine.')}</p>` : ''}<div class="go">${last ? out.map(([k, t], j) => j ? quiet(t, '', `data-send="${k}"`) : button(t, '', `type="button" data-send="${k}"`)).join('') : button('Continue', '', 'type="submit"')}${last ? quiet('Start again', '', 'data-clear') : i || o.seen ? quiet('Back', '#/order/' + (o.seen ? 'summary' : STEPS[i - 1])) : ''}</div><p class="done" role="status" data-done></p></div></form>${foot()}` }
}
const privacy = () => ({ name: 'privacy', title: 'Privacy', about: 'What this site keeps and what it does not.', html: `${top()}<article class="read"><h1 tabindex="-1" class="big" data-words="cream">Privacy</h1><h2>${w('Orders')}</h2><p>${w('What you type in an order is saved in this browser only. The site does not receive it. Start again, on the summary, deletes it.')}</p>
<h2>${w('Visits')}</h2><p>${w('There are no cookies, ads or visitor tracking. Vercel, which hosts the site, receives your internet address and browser type to deliver each page.')}</p><h2>${w('Errors')}</h2><p>${w('If a page breaks, the site is told which page it was and what the error said. Your answers are never included.')}</p></article>${foot('privacy')}` })
const lost = () => ({ name: 'lost', title: 'Page not found', missing: true, html: `${top()}<h1 tabindex="-1" class="big" data-words="cream">Page not found</h1><p class="go">${button('See the cakes', '#/cakes')}</p>${foot()}` })

export function pageFor(hash) {
  const p = hash.replace(/^#?\/?/, '').replace(/[?#].*$/, '').split('/').filter(Boolean)
  if (!p.length) return home(); if (p[0] === 'cakes') return p[1] === 'for' ? p[3] ? cake(p[3], p[2]) : cakes(p[2]) : p[1] ? cake(p[1]) : cakes(); if (p[0] === 'order' && (!p[1] || STEPS.includes(p[1]))) return orderPage(p[1]); if (p[0] === 'privacy') return privacy(); return lost()
}
export const every = () => ['#/', '#/cakes', ...GROUPS.map(g => '#/cakes/for/' + slug(g)), ...CAKES.map(c => '#/cakes/' + c.slug), '#/order', '#/privacy']          // the addresses a search engine should know
