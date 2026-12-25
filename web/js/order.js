// order.js: the answers of an order, kept in this browser only, what each step asks, and how the finished order leaves the page.
import { ORDER } from '../settings.js'
const KEY = 'cake-order-2', fresh = { occasion: '', date: '', people: '', idea: '', like: '', name: '', reach: '', seen: '', picked: '' }          // picked: the occasion was chosen by hand, not taken from a cake. seen: the summary has been reached, so a changed step goes back to it
const kept = () => { try { const was = JSON.parse(localStorage.getItem(KEY)) || {}; return Object.fromEntries(Object.keys(fresh).map(k => [k, typeof was[k] === 'string' ? was[k] : ''])) } catch { return { ...fresh } } }
let last = null                                                                      // what Start again cleared, until the page is closed or something new is answered
let o = kept(); globalThis.addEventListener?.('storage', e => { if (e.key === KEY || e.key === null) { o = kept(); last = null } })          // another window of the site has answered something
export const order = { get: () => o, set(p) { last = null; Object.assign(o, p); try { localStorage.setItem(KEY, JSON.stringify(o)) } catch { } }, last: () => last, undo() { if (last) order.set({ ...last }) }, clear() { last = o; o = { ...fresh }; try { localStorage.removeItem(KEY) } catch { } } }
export const STEPS = ['occasion', 'date', 'people', 'idea', 'contact', 'summary'], TITLES = { occasion: 'Occasion', date: 'Date', people: 'People', idea: 'Idea', contact: 'Contact', summary: 'Summary' }
export const KINDS = { Birthday: '036', 'Baby shower': '051', Christening: '029', Communion: '035', Wedding: '032', Christmas: '015', 'Something else': '034' }      // each with a cake she made for one
const pad = n => String(n).padStart(2, '0')
export const iso = d => `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}`, day = s => { const d = new Date(s + 'T12:00'); return isNaN(d) ? '' : d.toLocaleDateString('en-US', { weekday: 'long', month: 'long', day: 'numeric', year: 'numeric' }) }
// what is missing at a step: which field, and what to do, in plain words
export const missing = {
  occasion: () => o.occasion ? [] : [['occasion', 'Choose an occasion.']],
  date: () => o.date && o.date >= iso(new Date()) ? [] : [['date', 'Choose a day.']],
  people: () => +o.people >= 1 && +o.people <= 999 ? [] : [['people', 'Enter a number of people, such as 30.']],
  idea: () => o.idea.trim() || o.like ? [] : [['idea', 'Describe the cake, such as two tiers in blue.']],
  contact: () => [...o.name.trim() ? [] : [['name', 'Enter your name.']], ...reachable(o.reach) ? [] : [['reach', 'Enter a phone number or an email, such as name@example.com.']]],
  summary: () => []
}
const reachable = s => s.split(/[\s,;<>]+/).some(t => /^[^@]+@[^@.]+(\.[^@.]+)*\.[\p{L}\d-]{2,}$/u.test(t.replace(/^[("']+|[.)"'!?]+$/g, ''))) || s.replace(/\P{Nd}/gu, '').length >= 7          // however it is written, and whatever is written beside it
export const unanswered = () => STEPS.slice(0, -1).find(s => missing[s]().length)                                     // the first step still to do
export const after = step => o.seen ? STEPS.slice(0, -1).find(s => s !== step && missing[s]().length) || 'summary' : STEPS[STEPS.indexOf(step) + 1]
export const rows = name => [['Occasion', o.occasion, 'occasion'], ['Date', missing.date().length ? '' : day(o.date), 'date'], ['People', o.people, 'people'], ...o.like ? [['Similar to', name, 'idea']] : [], ...o.idea.trim() || !o.like ? [['Idea', o.idea.trim(), 'idea']] : [], ['Name', o.name.trim(), 'contact'], ['Contact', o.reach.trim(), 'contact']]
export const text = name => 'Cake order for Charmaine\n\n' + rows(name).filter(r => r[1]).map(r => r[0] + ': ' + r[1]).join('\n')
// the ways a finished order can leave: straight to Charmaine once settings.js has an address, and until then by the visitor's own hand
export const ways = () => [...ORDER.email ? [['email', 'Email the order']] : [], ...ORDER.phone ? [['text', 'Text the order']] : [], ...!ORDER.email && !ORDER.phone && globalThis.navigator?.share ? [['share', 'Share the order']] : [], ['copy', 'Copy the order']]
export const mail = body => `mailto:${ORDER.email}?subject=${encodeURIComponent('Cake order')}&body=${encodeURIComponent(body)}`, sms = body => `sms:${ORDER.phone}?&body=${encodeURIComponent(body)}`
