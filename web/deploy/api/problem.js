// problem.js: the live site tells this address when a page breaks. It writes one line to the host's log: release, page, look, message, place in the code. Nothing about the visitor.
export default async function (req, res) {
  if (req.method !== 'POST') return res.status(405).setHeader('Allow', 'POST').end()
  let b = req.body; try { if (typeof b === 'string') b = JSON.parse(b); if (Buffer.isBuffer(b)) b = JSON.parse(b.toString()) } catch { return res.status(400).end() }
  if (!b || typeof b.what !== 'string') return res.status(400).end()
  const s = (v, n) => String(v ?? '').replace(/[\r\n]+/g, ' ').replace(/\S+@\S+/g, '[address]').slice(0, n)
  console.error(JSON.stringify({ kind: 'page-problem', release: s(b.release, 20), route: s(b.route, 80), look: s(b.look, 12), what: s(b.what, 300), where: s(b.where, 120) })); res.status(204).end()
}
