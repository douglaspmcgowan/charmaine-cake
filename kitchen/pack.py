"""Turn a demo folder into one self-contained page: python3 kitchen/pack.py sets/piped mockups/giant

The tasting page may hold 512 files, and one demo alone has about a hundred.
Writes packed/<demo>/index.html. The demo folder itself is not changed.
Paths in the page and its styles are replaced here. Paths a script builds
while the page runs ("assets/spin_" + n + ".webp") are looked up in a table.
"""
import base64, json, os, posixpath as pp, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TYPES = {'.webp': 'image/webp', '.png': 'image/png', '.jpg': 'image/jpeg', '.svg': 'image/svg+xml', '.woff2': 'font/woff2', '.json': 'application/json', '.glb': 'model/gltf-binary'}

RUNTIME = """(() => {
  const T = window.PACK, base = new URL('.', location.href).pathname, own = new RegExp('(?:\\\\./)?(' + Object.keys(T).map(k => k.replace(/[.*+?^${}()|[\\]\\\\]/g, '\\\\$&')).sort((a, b) => b.length - a.length).join('|') + ')', 'g');
  const one = u => { let s = String(u).replace(/^\\.\\//, ''); if (T[s]) return T[s]; try { s = decodeURI(new URL(s, location.href).pathname); } catch { return u; } return T[s.startsWith(base) ? s.slice(base.length) : s] || u; };
  const all = h => typeof h === 'string' && h.length < 4e6 ? h.replace(own, (m, k) => T[k]) : h;
  const wrap = (o, k, f) => { const d = Object.getOwnPropertyDescriptor(o, k); if (d?.set) Object.defineProperty(o, k, { ...d, set(v) { d.set.call(this, f(v)); } }); };
  wrap(HTMLImageElement.prototype, 'src', one); wrap(HTMLImageElement.prototype, 'srcset', all); wrap(Element.prototype, 'innerHTML', all); wrap(ShadowRoot.prototype, 'innerHTML', all); wrap(CSSStyleDeclaration.prototype, 'cssText', all);
  const seen = new WeakMap(), traps = { get: (t, k) => typeof t[k] === 'function' ? t[k].bind(t) : t[k], set: (t, k, v) => (t[k] = all(v), true) };     // el.style.backgroundImage = 'url(...)' has no setter to wrap
  for (const o of [HTMLElement, SVGElement]) { const d = Object.getOwnPropertyDescriptor(o.prototype, 'style'); Object.defineProperty(o.prototype, 'style', { ...d, get() { const t = d.get.call(this); let p = seen.get(t); if (!p) seen.set(t, p = new Proxy(t, traps)); return p; } }); }
  const set = Element.prototype.setAttribute; Element.prototype.setAttribute = function (n, v) { return set.call(this, n, /^(src|href|xlink:href)$/.test(n) ? one(v) : /^(style|srcset)$/.test(n) ? all(v) : v); };
  const ns = Element.prototype.setAttributeNS; Element.prototype.setAttributeNS = function (s, n, v) { return ns.call(this, s, n, /href$/.test(n) ? one(v) : v); };
  const ins = Element.prototype.insertAdjacentHTML; Element.prototype.insertAdjacentHTML = function (w, h) { return ins.call(this, w, all(h)); };
  const prop = CSSStyleDeclaration.prototype.setProperty; CSSStyleDeclaration.prototype.setProperty = function (n, v, p) { return prop.call(this, n, all(v), p || ''); };
  const f = window.fetch; window.fetch = (u, o) => f(typeof u === 'string' ? one(u) : u, o);
})();"""


def pack(demo):
    here = os.path.join(ROOT, demo)
    read = lambda p: open(os.path.join(here, p), encoding='utf8').read()

    def data(path):
        full = os.path.normpath(os.path.join(here, path))
        kind = TYPES.get(os.path.splitext(full)[1])
        if not kind or not full.startswith(ROOT) or not os.path.isfile(full):
            return None
        return f"data:{kind};base64,{base64.b64encode(open(full, 'rb').read()).decode()}"

    def css(text, folder):
        def swap(m):
            u = m[2].split('#')[0].split('?')[0]
            return f'url({d})' if (d := data(pp.join(folder, u))) else m[0]
        return re.sub(r'url\(\s*(["\']?)([^)"\']+)\1\s*\)', swap, text)

    html = read('index.html')
    table = {}
    for folder, dirs, files in os.walk(here):
        dirs[:] = [d for d in dirs if d not in ('src', 'turn', 'make', 'test')]      # the two runs of pictures stay as files; publish them beside the page
        for f in files:
            path = os.path.relpath(os.path.join(folder, f), here)
            if os.path.splitext(f)[1] in ('.webp', '.png', '.jpg', '.svg', '.json', '.glb') and f != 'poster.jpg':
                table[path] = data(path)
    for ref in set(re.findall(r'\.\./[\w./-]+\.(?:webp|png|jpg|svg)', html + ''.join(read(f) for f in os.listdir(here) if f.endswith('.js')))):
        if d := data(ref):
            table[ref] = d

    def style(m):
        href = re.search(r'href="([^"]+)"', m[0])
        if 'stylesheet' not in m[0] or not href or href[1].startswith('http'):
            return '' if 'preload' in m[0] else m[0]
        return '<style>' + css(read(href[1]), pp.dirname(href[1])) + '</style>'

    def script(m):
        src = re.search(r'\ssrc="([^"]+)"', m[1])
        if not src or src[1].startswith('http'):
            return m[0]
        text = read(src[1]).replace('</script', '<\\/script')
        if 'type="module"' in m[1]:
            return f'<script type="module">{text}</script>'
        if re.search(r'\sdefer|\sasync', m[1]):              # keep a deferred script after the page
            late.append(text)
            return ''
        return f'<script>{text}</script>'

    late = []
    html = re.sub(r'<script([^>]*)></script>', script, html)
    html = re.sub(r'<link\b[^>]*>', style, html)
    markup = re.split(r'(<script.*?</script>|<style.*?</style>)', html, flags=re.S)
    for i in range(0, len(markup), 2):                         # the page itself, outside scripts and styles
        markup[i] = re.sub(r'(\s(?:src|href|xlink:href|poster)=")([^"#]+)(")', lambda m: m[1] + (data(m[2]) or m[2]) + m[3], markup[i])
        markup[i] = css(markup[i].replace('&quot;', "'"), '') if 'url(' in markup[i] else markup[i]
    html = ''.join(p if i % 2 == 0 or not p.startswith('<style') else css(p, '') for i, p in enumerate(markup))
    head = '<script>window.PACK=' + json.dumps(table, separators=(',', ':')) + ';' + RUNTIME + '</script>'
    html = re.sub(r'(<head[^>]*>\s*(?:<meta charset[^>]*>)?)', lambda m: m[1] + head, html, count=1)
    if late:
        html = html.replace('</body>', ''.join(f'<script>{t}</script>' for t in late) + '</body>')
    out = os.path.join(ROOT, 'packed', demo)
    os.makedirs(out, exist_ok=True)
    open(os.path.join(out, 'index.html'), 'w', encoding='utf8').write(html)
    print(demo, len(table), 'files in the table,', round(len(html) / 1e6, 1), 'MB')


for demo in sys.argv[1:]:
    pack(demo.strip('/'))
