// calm.js: whether to do without movement: asked for in the device's settings, or a device so slow that movement would only keep people waiting (stage.js finds that out).
const asked = matchMedia('(prefers-reduced-motion:reduce)')
export const calm = { slow: false, get matches() { return asked.matches || calm.slow } }
