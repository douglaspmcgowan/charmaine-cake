// all.mjs: npm test   Every check, in order: the parts, the build, the pages as they are worked on, the built site. Starts and stops what it needs.
// all.mjs quick: under five minutes. all.mjs pages b d: only those. A check that fails and then passes is called unsteady, never passed.
import { spawn } from 'node:child_process'; import { fileURLToPath } from 'node:url'; import net from 'node:net'
const root = fileURLToPath(new URL('../../', import.meta.url)), run = (args, env = {}) => new Promise(r => spawn(process.execPath, args, { cwd: root, stdio: 'inherit', env: { ...process.env, ...env } }).on('exit', c => r(c === 0)))
const free = () => new Promise(r => { const s = net.createServer().listen(0, () => { const { port } = s.address(); s.close(() => r(port)) }) }), up = async at => { for (let i = 0; i < 100; i++) { try { if ((await fetch(at)).ok) return } catch { } await new Promise(r => setTimeout(r, 100)) } throw new Error('no answer from ' + at) }
const asked = process.argv.slice(2), quick = asked.includes('quick'), wants = k => quick ? 'parts a b'.includes(k) : !asked.length || asked.includes(k), unsteady = [], a = await free(), b = await free(), servers = [], serve = (dir, port) => servers.push(spawn(process.execPath, ['web/tools/serve.mjs', dir, port], { cwd: root, stdio: 'ignore' })), failed = []
const step = async (name, args, env) => { console.log('\n' + name); if (await run(args, env)) return; if (process.env.ONCE || name === 'Build') return void failed.push(name); console.log('Once more: ' + name); (await run(args, env) ? unsteady : failed).push(name) }
try {
  if (wants('parts')) await step('Parts', ['web/test/parts.mjs']); await step('Build', ['web/tools/build.mjs', 'dist'])
  serve('.', a); serve('dist', b); await up(`http://localhost:${a}/web/index.html`); await up(`http://localhost:${b}/`)
  if (wants('pages')) await step('Pages', ['web/test/site.mjs'], { SITE: `http://localhost:${a}/web/index.html` })
  for (const part of ['a', 'b', 'c', 'd', 'e', 'f']) if (wants(part)) await step('Built site, part ' + part, ['web/test/live.mjs'], { LIVE: `http://localhost:${b}`, PART: part })
} finally { for (const s of servers) s.kill() }
if (unsteady.length) console.log(`\nUnsteady, failed and then passed: ${unsteady.join(', ')}`); if (failed.length) console.log(`\nFailed: ${failed.join(', ')}`); const bad = failed.length + unsteady.length
if (!bad) console.log('\nEverything passed'); process.exit(bad ? 1 : 0)
