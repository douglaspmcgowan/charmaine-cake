// order.js: the answers of an order, kept in this browser until it is sent, what each step asks, and how the finished order leaves the page.
import { ORDER } from '../settings.js'
const KEY = 'cake-order-2', fresh = { occasion: '', date: '', time: '', people: '', idea: '', like: '', words: '', flavour: '', allergies: '', budget: '', name: '', reach: '', seen: '', picked: '', id: '', sent: '', number: '' }          // picked: the occasion was chosen by hand, not taken from a cake. seen: the summary has been reached, so a changed step goes back to it. id: names this order, so sending it twice keeps one; any change makes it a new one. sent: where the answer to the last order goes. number: what the last order is called
const kept = () => { try { const was = JSON.parse(localStorage.getItem(KEY)) || {}; return Object.fromEntries(Object.keys(fresh).map(k => [k, typeof was[k] === 'string' ? was[k] : ''])) } catch { return { ...fresh } } }
export const number = id => id.replace(/-/g, '').slice(0, 6).toUpperCase()          // short enough to say on the phone
let answers = []; export const answered = () => answers                                  // what the order just sent said. Never kept in the browser, so a reload forgets it
let last = null                                                                      // what Start again cleared, until the page is closed or something new is answered
let o = kept(); globalThis.addEventListener?.('storage', e => { if (e.key === KEY || e.key === null) { o = kept(); last = null } })          // another window of the site has answered something
export const order = { get: () => o, set(p) { last = null; Object.assign(o, Object.keys(p).every(k => k === 'seen' || k === 'picked') ? {} : { id: '' }, p); try { localStorage.setItem(KEY, JSON.stringify(o)) } catch { } }, last: () => last, undo() { if (last) order.set({ ...last }) }, clear() { last = o; o = { ...fresh }; try { localStorage.removeItem(KEY) } catch { } },
  done(name) { answers = rows(name).filter(r => r[1]); const { reach, id } = o; order.clear(); order.set({ sent: reach.trim(), number: number(id) }) } }
export const STEPS = ['occasion', 'date', 'people', 'idea', 'details', 'contact', 'summary'], TITLES = { occasion: 'Occasion', date: 'Date', people: 'People', idea: 'Idea', details: 'Details', contact: 'Contact', summary: 'Summary' }
export const KINDS = { Birthday: '036', 'Baby shower': '051', Christening: '029', Communion: '035', Wedding: '032', Christmas: '015', 'Something else': '034' }      // each with a cake she made for one
const pad = n => String(n).padStart(2, '0')
export const iso = d => `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}`, day = s => { const d = new Date(s + 'T12:00'); return isNaN(d) ? '' : d.toLocaleDateString('en-US', { weekday: 'long', month: 'long', day: 'numeric', year: 'numeric' }) }
// what is missing at a step: which field, and what to do, in plain words
export const missing = {
  occasion: () => o.occasion ? [] : [['occasion', 'Choose an occasion.']],
  date: () => o.date && o.date >= iso(new Date()) ? [] : [['date', 'Choose a day.']],
  people: () => +o.people >= 1 && +o.people <= 999 ? [] : [['people', +o.people > 999 ? 'Enter 999 people or fewer.' : 'Enter a number of people, such as 30.']],
  idea: () => o.idea.trim() || o.like ? [] : [['idea', 'Describe the cake, such as two tiers in blue.']],
  contact: () => [...o.name.trim() ? [] : [['name', 'Enter your name.']], ...reachable(o.reach) ? [] : [['reach', 'Enter a phone number or an email, such as name@example.com.']]],
  details: () => [],
  summary: () => []
}
const reachable = s => s.split(/[\s,;<>]+/).some(t => /^[^@]+@[^@.]+(\.[^@.]+)*\.[\p{L}\d-]{2,}$/u.test(t.replace(/^[("']+|[.)"'!?]+$/g, ''))) || s.replace(/\P{Nd}/gu, '').length >= 7          // however it is written, and whatever is written beside it
export const unanswered = () => STEPS.slice(0, -1).find(s => missing[s]().length)                                     // the first step still to do
export const after = step => o.seen ? STEPS.slice(0, -1).find(s => s !== step && missing[s]().length) || 'summary' : STEPS[STEPS.indexOf(step) + 1]
export const DETAILS = [['time', 'Time, or other days that work'], ['words', 'Words on the cake'], ['flavour', 'Flavour'], ['allergies', 'Allergies'], ['budget', 'Budget']]
const extra = (t, v, s) => v.trim() ? [[t, v.trim(), s]] : []          // asked, but only shown when answered
export const rows = name => [['Occasion', o.occasion, 'occasion'], ['Date', missing.date().length ? '' : day(o.date), 'date'], ...extra('Time', o.time, 'details'), ['People', o.people, 'people'], ...o.like ? [['Similar to', name, 'idea']] : [], ...o.idea.trim() || !o.like ? [['Idea', o.idea.trim(), 'idea']] : [], ...DETAILS.slice(1).flatMap(([k, t]) => extra(t, o[k], 'details')), ['Name', o.name.trim(), 'contact'], ['Contact', o.reach.trim(), 'contact']]
export const text = name => 'Cake order for Charmaine\n\n' + rows(name).filter(r => r[1]).map(r => r[0] + ': ' + r[1]).join('\n')
// the ways a finished order can leave: sent from the page, which also keeps it for Charmaine, by text once settings.js has a number, or copied
export const ways = () => [['send', 'Send the order'], ...ORDER.phone ? [['text', 'Text the order']] : [], ['copy', 'Copy the order']]
export const sms = body => `sms:${ORDER.phone}?&body=${encodeURIComponent(body)}`
// sends it to the site. Gives '' when it is safely there, or what to say when it is not
export async function post(name, pictures) {
  if (!o.id) order.set({ id: globalThis.crypto?.randomUUID?.() || [...crypto.getRandomValues(new Uint8Array(16))].map(b => b.toString(16).padStart(2, '0')).join('') })
  try { const { id, occasion, date, time, people, idea, words, flavour, allergies, budget, reach } = o, r = await fetch('/api/order', { method: 'POST', headers: { 'content-type': 'application/json' }, signal: AbortSignal.timeout?.(60000), body: JSON.stringify({ id, occasion, date, time, people, idea, words, flavour, allergies, budget, reach, name: o.name, like: name || '', pictures }) }); if (r.ok && (await r.json()).ok) return ''; if (r.status === 429) return 'Too many orders came in at once. Try again in an hour, or copy the order.' } catch { }
  return navigator.onLine === false ? 'There is no internet connection. The order is kept here. Try again later.' : 'The order was not sent. It is kept here. Try again, or copy it.'
}
