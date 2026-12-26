// node src/shots.js OUTDIR WIDTH[,WIDTH] [css selector]
const { chromium } = require("playwright"), path = require("path"), http = require("http"), fs = require("fs");
const root = path.resolve(__dirname, ".."), T = { html: "text/html", css: "text/css", js: "text/javascript", webp: "image/webp", json: "application/json" };
(async () => {
  const srv = http.createServer((q, r) => { const f = path.join(root, decodeURIComponent(q.url.split("?")[0])); fs.readFile(f, (e, b) => { if (e) { r.writeHead(404); return r.end(); } r.writeHead(200, { "content-type": T[f.split(".").pop()] || "x" }); r.end(b); }); }).listen(0);
  const [out, ws, sel] = process.argv.slice(2), b = await chromium.launch();
  for (const w of ws.split(",").map(Number)) {
    const p = await b.newPage({ viewport: { width: w, height: 900 }, deviceScaleFactor: +process.env.DPR || 1 }); p.on("pageerror", e => console.log("ERR", e.message)); p.on("response", r => r.status() > 399 && console.log(r.status(), r.url().split("/").slice(-2).join("/")));
    await p.goto(`http://localhost:${srv.address().port}/index.html`, { waitUntil: "load" }); await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(900);
    if (process.env.JS) { console.log(await p.evaluate(process.env.JS)); await p.waitForTimeout(+process.env.WAIT || 600); }
    console.log(w, await p.evaluate(() => document.documentElement.scrollWidth), "h", await p.evaluate(() => document.body.scrollHeight), await p.evaluate(() => [...document.fonts].filter(f => f.status == "loaded").map(f => f.family).join()));
    if (sel) await p.locator(sel).first().screenshot({ path: `${out}/s${w}.png` }); else await p.screenshot({ path: `${out}/s${w}.png`, fullPage: true });
    await p.close();
  }
  await b.close(); srv.close();
})();
