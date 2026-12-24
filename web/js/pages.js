// pages.js: the real page behind the icing, one function for each address. Each gives { title, html, name } and is plain HTML that works without the icing.
import { CAKES, GROUPS, inGroup, bySlug } from './cakes.js'
import { order, STEPS, KINDS, iso, day, lines } from './order.js'
const esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' })[c]), slug = s => s.toLowerCase().replace(/\W+/g, '-')
export const w = (text, tone = 'brown', more = '') => `<span data-words="${tone}" ${more}>${esc(text)}</span>`
const button = (text, to, more = '') => to ? `<a class="button" data-button href="${to}" ${more}>${w(text, 'brown', 'data-fit')}</a>` : `<button class="button" data-button ${more}>${w(text, 'brown', 'data-fit')}</button>`
const quiet = (text, to, more = '') => to ? `<a class="quiet" href="${to}" ${more}>${w(text, 'brown', 'data-fit')}</a>` : `<button type="button" class="quiet" ${more}>${w(text, 'brown', 'data-fit')}</button>`
const top = here => `<nav class="top" aria-label="Site">${quiet("Charmaine's Cakes", '#/', 'class="quiet home-link"').replace('class="quiet" ', '')}<span>${quiet('Cakes', '#/cakes', here === 'cakes' ? 'aria-current="page"' : '')}${quiet('Order', '#/order', here === 'order' ? 'aria-current="page"' : '')}</span></nav>`
const alt = c => `${c.name}: ${c.details.join(', ').toLowerCase()}`
export const TURNS = { '025': 1, '036': 1 }

const home = () => ({ name: 'home', title: "Charmaine's Cakes", html: `<div class="home"><h1 tabindex="-1"><span data-words="cream" data-span class="one">Charmaine's</span> <span data-words="cream" data-span class="two">Cakes</span></h1>
<div class="crown" role="img" aria-label="Crown on a pillow, a cake Charmaine made in 2014"></div>${button('See the cakes', '#/cakes')}${quiet('Order a cake', '#/order')}</div>` })

const cakes = occasion => {
  const pick = GROUPS.find(o => slug(o) === occasion), list = CAKES.filter(c => !pick || inGroup(c, pick))
  return { name: 'cakes', part: pick || 'All', title: pick ? 'Cakes, ' + pick.toLowerCase() : 'Cakes', html: `${top('cakes')}<h1 tabindex="-1" class="big" data-words="cream">Cakes</h1>
<ul class="choices" aria-label="Occasion">${['All', ...GROUPS].map(o => { const on = o === (pick || 'All'); return `<li><a class="choice" ${on ? 'data-button aria-current="true"' : 'data-hollow=".045" data-round="22"'} href="#/cakes${o === 'All' ? '' : '/for/' + slug(o)}">${w(o, 'brown', 'data-fit')}</a></li>` }).join('')}</ul>
<ul class="cakes" data-part>${list.map(c => `<li><a href="#/cakes/${c.slug}"><span class="cake" data-cake="${c.id}" role="img" aria-label="${esc(alt(c))}"></span>${w(c.name, 'brown', 'class="name"')}</a></li>`).join('')}</ul>
<p class="note">${w('These are renderings of cakes Charmaine made.')}</p>` }
}
const cake = s => {
  const i = CAKES.findIndex(c => c.slug === s), c = CAKES[i]; if (!c) return lost(); const n = CAKES.length, p = CAKES[(i + n - 1) % n], x = CAKES[(i + 1) % n]
  return { name: 'cake', title: c.name, html: `${top('cakes')}<div class="one-cake"><h1 tabindex="-1" class="big" data-words="cream">${esc(c.name)}</h1>
<div class="cake" data-cake="${c.id}" ${TURNS[c.id] ? `data-turns tabindex="0" role="slider" aria-label="${esc(alt(c))}. Turn it with the arrow keys." aria-valuemin="0" aria-valuemax="360" aria-valuenow="0"` : `role="img" aria-label="${esc(alt(c))}"`}></div>
<div class="about">${c.occasion ? `<p>${w(`${c.occasion}, ${c.year}`)}</p>` : `<p>${w(String(c.year))}</p>`}<ul class="details" aria-label="Details">${c.details.map(d => `<li>${w(d)}</li>`).join('')}</ul>
${button('Make one like this', '#/order', `data-like="${c.slug}"`)}</div>
<nav class="pair" aria-label="More cakes">${quiet('Previous', '#/cakes/' + p.slug, `aria-label="Previous: ${esc(p.name)}"`)}${quiet('Next', '#/cakes/' + x.slug, `aria-label="Next: ${esc(x.name)}"`)}</nav>
<p class="note">${w('This is a rendering of a cake Charmaine made.')}</p></div>` }
}

// ---- the order, one thing at a time
const choice = (name, v, on) => `<li><label class="choice wide" ${on ? 'data-button' : 'data-hollow=".055" data-round="28"'}><input type="radio" name="${name}" value="${esc(v)}" ${on ? 'checked' : ''}>${w(v, 'brown', 'data-fit')}</label></li>`
let month = null
export const turnMonth = d => { month = new Date(month.getFullYear(), month.getMonth() + d, 1) }
export function calendar() {
  const o = order.get(), now = new Date(), today = iso(now); if (!month) { const d = o.date >= today ? new Date(o.date + 'T12:00') : now; month = new Date(d.getFullYear(), d.getMonth(), 1) } const y = month.getFullYear(), m = month.getMonth(), first = new Date(y, m, 1).getDay(), n = new Date(y, m + 1, 0).getDate(), back = y > now.getFullYear() || m > now.getMonth(), days = Array.from({ length: n }, (_, i) => iso(new Date(y, m, i + 1))), stop = days.includes(o.date) ? o.date : days.find(d => d >= today)
  return `<div class="month"><button type="button" class="quiet" data-month="-1" aria-label="Previous month" ${back ? '' : 'disabled'}>${w('Back', 'brown', 'data-fit')}</button><h2 aria-live="polite" data-words="brown">${month.toLocaleDateString('en-US', { month: 'long', year: 'numeric' })}</h2><button type="button" class="quiet" data-month="1" aria-label="Next month">${w('Next', 'brown', 'data-fit')}</button></div>
<div class="days" role="group" aria-label="Day">${['S', 'M', 'T', 'W', 'T', 'F', 'S'].map(d => `<span class="week" aria-hidden="true">${w(d, 'cream')}</span>`).join('')}${days.map((d, i) => `<button type="button" ${i ? '' : `style="grid-column:${first + 1}"`} data-day="${d}" ${d < today ? 'disabled' : d === o.date ? 'data-button aria-pressed="true"' : 'data-hollow=".05" data-round="22" aria-pressed="false"'} tabindex="${d === stop ? 0 : -1}" aria-label="${day(d)}">${w(String(i + 1), 'brown', 'data-fit')}</button>`).join('')}</div>`
}
const ASK = {
  occasion: o => ['Occasion', `<ul class="stack" role="radiogroup" aria-label="Occasion">${KINDS.map(k => choice('occasion', k, k === o.occasion)).join('')}</ul>`],
  date: () => ['Date', `<div data-calendar>${calendar()}</div>`],
  people: o => ['People', `<div class="count"><button type="button" class="step" data-button data-by="-5" aria-label="Five fewer">${w('-5', 'brown', 'data-fit')}</button><input class="field number" data-field id="people" name="people" inputmode="numeric" pattern="[0-9]*" maxlength="3" autocomplete="off" aria-label="People" value="${esc(o.people)}"><button type="button" class="step" data-button data-by="5" aria-label="Five more">${w('+5', 'brown', 'data-fit')}</button></div>`],
  idea: o => { const c = o.like && bySlug(o.like); return ['Idea', `${c ? `<div class="like"><span class="cake" data-cake="${c.id}" role="img" aria-label="${esc(alt(c))}"></span><p>${w('Like ' + c.name)}</p>${quiet('Remove', '', 'data-unlike')}</div>` : ''}<label class="ask" for="idea">${w(c ? 'Changes' : 'What the cake should be')}</label><textarea class="field" data-field id="idea" name="idea" maxlength="600">${esc(o.idea)}</textarea>`] },
  contact: o => ['Contact', `<label class="ask" for="name">${w('Name')}</label><input class="field" data-field id="name" name="name" autocomplete="name" value="${esc(o.name)}"><label class="ask" for="reach">${w('Phone or email')}</label><input class="field" data-field id="reach" name="reach" autocomplete="email" autocapitalize="off" value="${esc(o.reach)}">`],
  summary: o => { const c = o.like && bySlug(o.like); return ['Summary', `${c ? `<div class="like"><span class="cake" data-cake="${c.id}" role="img" aria-label="${esc(alt(c))}"></span></div>` : ''}<dl class="summary">${lines(c?.name).map(([a, b]) => `<div><dt>${w(a, 'cream')}</dt><dd>${w(b)}</dd></div>`).join('')}</dl><p class="plain">${w('Nothing has been sent. Copy the summary and send it to Charmaine.')}</p>`] }
}
const orderPage = s => {
  const i = Math.max(0, STEPS.indexOf(s || 'occasion')), step = STEPS[i], [title, body] = ASK[step](order.get()), last = i === STEPS.length - 1
  return { name: 'order', part: step, step, title: `${title}, step ${i + 1} of ${STEPS.length}`, html: `${top('order')}<form class="order" data-part novalidate><p class="at">${w(`Order, ${i + 1} of ${STEPS.length}`)}</p><h1 tabindex="-1" class="big" data-words="cream">${title}</h1>${body}<p class="wrong" role="alert" data-wrong></p>
<div class="go">${last ? button('Copy the summary', '', 'type="button" data-copy') : button('Continue', '', 'type="submit"')}${i ? quiet('Back', '#/order/' + STEPS[i - 1]) : ''}${last ? quiet('Start again', '', 'data-clear') : ''}</div><p class="done" role="status" data-done></p></form>` }
}
const lost = () => ({ name: 'lost', title: 'Page not found', html: `${top()}<h1 tabindex="-1" class="big" data-words="cream">Page not found</h1><p class="go">${button('See the cakes', '#/cakes')}</p>` })

export function pageFor(hash) {
  const p = hash.replace(/^#?\/?/, '').split('/').filter(Boolean)
  if (!p.length) return home(); if (p[0] === 'cakes') return p[1] === 'for' ? cakes(p[2]) : p[1] ? cake(p[1]) : cakes(); if (p[0] === 'order' && (!p[1] || STEPS.includes(p[1]))) return orderPage(p[1]); return lost()
}
