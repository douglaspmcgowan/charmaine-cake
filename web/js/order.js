// order.js: the answers of an order, kept in this browser only, and what each step asks.
const KEY = 'cake-order-2', fresh = { occasion: '', date: '', people: '', idea: '', like: '', name: '', reach: '' }
let o; try { o = { ...fresh, ...JSON.parse(localStorage.getItem(KEY) || '{}') } } catch { o = { ...fresh } }
export const order = { get: () => o, set(p) { Object.assign(o, p); try { localStorage.setItem(KEY, JSON.stringify(o)) } catch { } }, clear() { o = { ...fresh }; order.set({}) } }
export const STEPS = ['occasion', 'date', 'people', 'idea', 'contact', 'summary']
export const KINDS = ['Birthday', 'Baby shower', 'Christening', 'Communion', 'Wedding', 'Christmas', 'Something else']
const pad = n => String(n).padStart(2, '0')
export const iso = d => `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}`, day = s => { const d = new Date(s + 'T12:00'); return isNaN(d) ? '' : d.toLocaleDateString('en-US', { weekday: 'long', month: 'long', day: 'numeric', year: 'numeric' }) }
// what is missing at a step, in plain words, or nothing
export const missing = {
  occasion: () => o.occasion ? '' : 'Choose an occasion.',
  date: () => o.date && o.date >= iso(new Date()) ? '' : 'Choose a day.',
  people: () => +o.people >= 1 && +o.people <= 999 ? '' : 'Enter how many people.',
  idea: () => o.idea.trim() || o.like ? '' : 'Describe the cake.',
  contact: () => !o.name.trim() ? 'Enter your name.' : /(@.+\.|\d[\d\s()+.-]{5,})/.test(o.reach) ? '' : 'Enter a phone number or an email address.',
  summary: () => ''
}
export const lines = name => [['Occasion', o.occasion], ['Date', day(o.date)], ['People', o.people], ['Similar to', name], ['Idea', o.idea.trim()], ['Name', o.name.trim()], ['Contact', o.reach.trim()]].filter(l => l[1])
