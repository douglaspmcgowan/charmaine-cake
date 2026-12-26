// address.js: where the visitor is. The built site has real addresses (/cakes/gramophone); opened as plain files, and in the preview, the same places are #/cakes/gramophone.
// pages.js always writes the # kind; here they are turned into whichever this page uses.
export const real = document.documentElement.hasAttribute('data-real')
export const here = () => real ? location.pathname.replace(/\/+$/, '') || '/' : location.hash || '#/'
const own = to => real ? to.replace(/^#/, '') : to
export const link = html => real ? html.replaceAll('href="#/', 'href="/') : html
let tell = () => { }; const seen = new Map(), state = { y: 0, high: 0, at: null, back: false }
export const visit = to => { state.back = false; if (!real) { if (location.hash === own(to)) tell(); else { state.link = true; location.hash = own(to) } return } if (own(to) !== here()) history.pushState(null, '', own(to) + location.search); tell() }
export const scrolled = (y, high) => { state.y = y; state.high = high }
export const place = () => state.back ? seen.get(here()) : null                          // where on the page the visitor was, when they come back to it with the browser's own buttons
// loading the page again, or coming back to it from elsewhere, opens it where it was left
const KEPT = 'cake-places'; let from = null
export const left = () => { const p = from; from = null; return p }
const keep = () => { seen.set(state.at, { y: scrollY, high: document.querySelector('main').offsetHeight }); try { sessionStorage.setItem(KEPT, JSON.stringify([...seen].slice(-30))) } catch { } }
export function watch(then) {
  try { if (document.wasDiscarded || /reload|back/.test(performance.getEntriesByType('navigation')[0]?.type)) { for (const [k, v] of JSON.parse(sessionStorage.getItem(KEPT)) || []) seen.set(k, v); from = seen.get(here()) } } catch { }
  addEventListener('pagehide', keep); document.addEventListener('visibilitychange', () => document.hidden && keep())
  if (real && location.hash.startsWith('#/')) history.replaceState(null, '', location.hash.slice(1) + location.search)        // an old address
  history.scrollRestoration = 'manual'; state.at = here(); tell = () => { seen.set(state.at, { y: state.y, high: state.high }); state.at = here(); then(); state.back = false }
  addEventListener(real ? 'popstate' : 'hashchange', () => { state.back = !state.link; state.link = false; tell() })
  document.addEventListener('click', e => { const a = e.target.closest?.('a[href]'); if (!a || e.defaultPrevented || e.button || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey || a.origin !== location.origin || a.protocol === 'mailto:') return; if (!real) { state.link = true; if (a.hash === location.hash) state.link = false; return } e.preventDefault(); if (a.pathname !== here()) visit(a.pathname) })
}
