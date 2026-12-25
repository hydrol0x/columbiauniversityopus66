// Fetches the engine and the world and starts them.
//   boot({canvas, tier, onProgress(text, fraction), go, onLost(text)}) -> the engine's module
// Downloading begins at once; `go` is a promise that comes true when the player enters. Whatever holds the page up (building the world) waits for it, so that nobody types into a frozen form.
export async function boot({ canvas, tier = 1, onProgress = () => {}, go = Promise.resolve(), onLost = () => {} }) {
  const probe = document.createElement('canvas').getContext('webgl2'); if (!probe) throw Error('This browser has no WebGL 2, which the campus needs. A newer browser will do.');
  if (!probe.getExtension('EXT_color_buffer_float') && !probe.getExtension('EXT_color_buffer_half_float')) throw Error('The graphics of this device cannot draw the campus.'); probe.getExtension('WEBGL_lose_context')?.loseContext();
  const get = async f => { const r = await fetch(f); if (!r.ok) throw Error('The campus could not be downloaded. Please try again.'); return r; }, frame = () => new Promise(r => requestAnimationFrame(() => setTimeout(r, 30)));
  if (!window.createEngine) await new Promise((yes, no) => { const s = document.createElement('script'); s.src = 'engine.js'; s.onload = yes; s.onerror = () => { s.remove(); no(Error('The campus could not be downloaded. Please try again.')); }; document.head.append(s); });
  const index = await (await get('index.json')).json(), sets = [index.core, index.lights[0]], total = sets.flatMap(s => s.parts).reduce((a, p) => a + p[1], 0), have = new Set([0]); let done = 0, busy = false;
  const grab = async (set, tick) => { const out = []; for (const [f, n] of set.parts) { const buf = new Uint8Array(n), rd = (await get(f)).body.getReader(); let at = 0; for (;;) { const { done, value } = await rd.read(); if (done) break; if (at + value.length > n) throw Error('The download arrived damaged. Please try again.'); buf.set(value, at); at += value.length; tick(value.length); } if (at !== n) throw Error('The download was cut off. Please try again.'); out.push(buf); } return out; };
  const store = (set, parts) => { for (const [path, p, o, n] of set.files) { eng.FS.mkdirTree('/' + path.slice(0, path.lastIndexOf('/'))); eng.FS.writeFile('/' + path, parts[p].subarray(o, o + n)); } };
  async function light(k) { if (have.has(k) || busy) return; busy = true; try { store(index.lights[k], await grab(index.lights[k], () => {})); have.add(k); eng._web_light(k); } catch (e) { console.warn(e); } busy = false; }      // another hour or weather was asked for
  const mb = n => Math.round(n / 1e6), tick = n => { done += n; onProgress(`Downloading, ${mb(done)} of ${mb(total)} MB`, .9 * done / total); };
  const eng = await window.createEngine({ canvas, print: t => console.log(t), printErr: t => console.warn(t), needLight: k => { if (have.has(k)) return false; light(k); return true; } });
  for (const s of sets) store(s, await grab(s, tick));
  onProgress('Everything is here', .9); await go; onProgress('Building the campus. This takes up to a minute.', .93); await frame(); await frame();
  const q = Math.max(0, Math.min(2, tier)), c = canvas.getBoundingClientRect(), bad = eng.ccall('web_start', 'number', Array(7).fill('number'), [Math.round(c.width), Math.round(c.height), q ? 1024 : 512, [500, 900, 2500][q], [.65, .85, 1][q], [.6, .8, 1][q], [1024, 2048, 2048][q]]);
  canvas.addEventListener('webglcontextlost', () => onLost('The graphics card has let go of the campus.')); if (bad) throw Error(`The graphics driver refused the campus (code ${bad}).`); onProgress('', 1); return eng;
}
