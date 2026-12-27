// get.js: files are asked for again when a phone's connection drops one, so one lost file does not cost the page its icing or a cake its picture.
const WAITS = [400, 1200, 3000], rest = ms => new Promise(r => setTimeout(r, ms))
export async function again(ask) { for (let i = 0; ; i++) try { return await ask() } catch (e) { if (i === WAITS.length || e?.gone) throw e; await rest(WAITS[i]) } }
export const file = url => again(async () => { const sent = window.PRELOAD?.[url]; if (sent) delete window.PRELOAD[url]; const r = await (sent || fetch(url)); if (!r?.ok) throw Object.assign(new Error(url + ' ' + r?.status), { gone: r && r.status < 500 }); return r })          // gone: it is not there, so asking again does not help
export async function picture(src) { const one = async () => { const i = new Image(); i.src = src; await i.decode(); return i }; return src.startsWith('data:') ? one() : again(one) }
