// all.mjs: npm test   Every check, in order: the parts, the build, the pages as they are worked on, the built site. Starts and stops what it needs.
import { spawn } from 'node:child_process'; import { fileURLToPath } from 'node:url'; import net from 'node:net'
const root = fileURLToPath(new URL('../../', import.meta.url)), run = (args, env = {}) => new Promise(r => spawn(process.execPath, args, { cwd: root, stdio: 'inherit', env: { ...process.env, ...env } }).on('exit', c => r(c === 0)))
const free = () => new Promise(r => { const s = net.createServer().listen(0, () => { const { port } = s.address(); s.close(() => r(port)) }) }), up = async at => { for (let i = 0; i < 100; i++) { try { if ((await fetch(at)).ok) return } catch { } await new Promise(r => setTimeout(r, 100)) } throw new Error('no answer from ' + at) }
const quick = process.argv.includes('quick'), a = await free(), b = await free(), servers = [], serve = (dir, port) => servers.push(spawn(process.execPath, ['web/tools/serve.mjs', dir, port], { cwd: root, stdio: 'ignore' })), failed = []
const step = async (name, args, env) => { console.log('\n' + name); if (!await run(args, env)) failed.push(name) }
try {
  await step('Parts', ['web/test/parts.mjs']); await step('Build', ['web/tools/build.mjs', 'dist'])
  serve('.', a); serve('dist', b); await up(`http://localhost:${a}/web/index.html`); await up(`http://localhost:${b}/`)
  if (!quick) await step('Pages', ['web/test/site.mjs'], { SITE: `http://localhost:${a}/web/index.html` })
  for (const part of quick ? ['a', 'b'] : ['a', 'b', 'c', 'd']) await step('Built site, part ' + part, ['web/test/live.mjs'], { LIVE: `http://localhost:${b}`, PART: part })
} finally { for (const s of servers) s.kill() }
console.log(failed.length ? `\nFailed: ${failed.join(', ')}` : '\nEverything passed'); process.exit(failed.length ? 1 : 0)
