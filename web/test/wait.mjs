// wait.mjs: what the checks wait for, in place of a fixed time.
// Two frames: what was just asked for has been worked out and drawn once.
export const drawn = p => p.evaluate(() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(() => r()))))
// Every cake on the screen has its picture.
export const pictures = p => p.waitForFunction(() => { const c = CAKE.stage.items.cakes.filter(c => c.y < innerHeight); return c.length > 0 && c.every(c => c.tex) }, null, { timeout: 40000 })
