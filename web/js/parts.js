// parts.js: every part a page is built from. A button, a link or a field is written here and nowhere else (web/test/parts.mjs checks), so each looks and behaves the same on every page. #/parts shows them all.
export const esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' })[c])
export const w = (text, tone = 'brown', more = '') => `<span data-words="${tone}" ${more}>${esc(text)}</span>`                   // words in icing
const one = text => w(text, 'brown', 'data-fit')                                                                                 // words that make their own width, on one line
export const big = (text, tone = 'brown') => `<h1 tabindex="-1" class="big" data-words="${tone}">${esc(text)}</h1>`
export const button = (text, to, more = '') => to ? `<a class="button" data-button href="${to}" ${more}>${one(text)}</a>` : `<button class="button" data-button ${more}>${one(text)}</button>`
export const quiet = (text, to, more = '', kind = 'quiet') => to ? `<a class="${kind}" href="${to}" ${more}>${one(text)}</a>` : `<button type="button" class="${kind}" ${more}>${one(text)}</button>`
const here = 'aria-current="page" data-hollow="0.05" data-round="16"'                                                            // the menu is pressed in where you are
export const menu = (text, to, on) => quiet(text, to, on ? here : '')
export const step = (text, more) => `<button type="button" class="step" data-button ${more}>${one(text)}</button>`                // less and more
export const type = (text, to, on, ids) => `<a class="kind" ${on ? 'aria-current="true"' : ''} href="${to}" data-ring=".choice">${ids.length > 1 ? '<span class="few three">' : '<span class="few">'}${ids.map(id => cake(id)).join('')}</span><span class="choice wide" ${on ? 'data-button' : ''}>${one(text)}</span></a>`                                                                                        // one kind of cake, shown by a cake of that kind, or a few cakes for all of them
export const pick = (name, value, on, id) => `<label class="kind"><input type="radio" name="${name}" value="${esc(value)}" ${on ? 'checked' : ''} required aria-describedby="wrong">${cake(id)}<span class="choice wide" ${on ? 'data-button' : ''}>${one(value)}</span></label>`
export const dayOf = (n, date, { off, on, stop, say, first }) => `<button type="button" ${first ? `style="grid-column:${first}"` : ''} data-day="${date}" ${off ? 'disabled' : on ? 'data-button aria-pressed="true"' : 'aria-pressed="false"'} tabindex="${stop ? 0 : -1}" aria-label="${say}">${one(String(n))}</button>`
export const field = (id, value = '', more = '', kind = 'field') => `<input class="${kind}" data-field id="${id}" name="${id}" ${more} value="${esc(value)}">`
export const area = (id, value = '', more = '') => `<textarea class="field" data-field id="${id}" name="${id}" ${more}>${esc(value)}</textarea>`
export const files = () => '<input type="file" data-file accept="image/*" multiple hidden>'                                          // opened by a button of our own
export const user = name => `<input type="text" name="user" autocomplete="username" value="${esc(name)}" hidden>`                 // whose key it is, for the browser that keeps it
export const wrong = id => `<div class="wrong${id ? ' at' : ''}" id="wrong${id ? '-' + id : ''}" role="alert" data-wrong="${id || ''}"></div>`                                 // what is missing: under its own field, or under the step
export const ask = (id, text) => `<label class="ask" for="${id}">${w(text)}</label>`
export const cake = (id, says) => `<span class="cake" data-cake="${id}" ${says ? `role="img" aria-label="${esc(says)}"` : 'aria-hidden="true"'}></span>`

// every part in every state. The address #/parts opens it where the site is worked on; the built site does not have it
export const STATES = () => [
  ['Button', button('Continue', '#/parts')], ['Button, being pressed', button('Continue', '#/parts', 'data-state="pressed"')], ['Button, reached by keyboard', button('Continue', '#/parts', 'data-state="focus"')],
  ['Link', quiet('Open', '#/parts')], ['Link, reached by keyboard', quiet('Open', '#/parts', 'data-state="focus"')], ['Link, off', quiet('Open', '', 'disabled')],
  ['Menu', menu('Cakes', '#/parts')], ['Menu, where you are', menu('Cakes', '#/parts', true)], ['Less and more', `<span class="count">${step('-5', 'aria-label="Less"')}${step('+5', 'aria-label="More"')}</span>`],
  ['Kind of cake', type('Birthday', '#/parts', false, ['036'])], ['Kind of cake, chosen', type('All', '#/parts', true, ['025', '036', '003'])], ['Occasion, chosen', pick('sample', 'Birthday', true, '036')],
  ['Day', `<div class="days">${dayOf(5, '', { say: 'A day' })}</div>`], ['Day, chosen', `<div class="days">${dayOf(6, '', { on: true, say: 'A chosen day' })}</div>`], ['Day, past', `<div class="days">${dayOf(4, '', { off: true, say: 'A past day' })}</div>`],
  ['Field', ask('a', 'Name') + field('a')], ['Field, filled', ask('b', 'Name') + field('b', 'Ana')], ['Field, being typed in', ask('c', 'Name') + field('c', 'Ana', 'data-state="focus"')],
  ['Long field', ask('d', 'Idea') + area('d', 'Two tiers in blue')], ['Pictures and keys, asked for by a button and a browser', files() + user('Sample')], ['Mistake', wrong('a').replace('></', `>${w('Enter your name.')}</`)], ['Words', `<p>${w('Painted wood grain')}</p>`],
  ['Large words', '<p class="big" data-words="brown">Cakes</p>'], ['Name of the site', '<p class="big" data-words="cream">Cakes</p>'], ['Cake', cake('036', 'A cake')], ['Cake, being turned', cake('025', 'A cake seen from its side').replace('<span ', '<span data-state="turned" ')]]
