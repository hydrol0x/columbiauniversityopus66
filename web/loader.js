// Brings the engine and the cooked world (tools/web_bundle.py) to the page and starts it, step by step, so that the page stays alive and can show how far it is.
//   import {boot} from './loader.js';
//   const Module = await boot({canvas, tier, share, go, onProgress(text, fraction), onStage(name), onLost(text)});
// tier: 0 telephones, 1 ordinary computers, 2 strong ones; share: of the lines drawn at most, to begin with (web/tier.js finds both). What boot throws has a message for the player.
// Downloading begins at once. go: a promise that comes true when the player enters; until then the world is only put together while nobody types or points, and the first picture waits for it. onStage: 'download', 'world', 'programs', 'picture', for whoever writes down how far it came (web/tries.js).
import {guessTier} from './tier.js';
const here = new URL('.', import.meta.url), CACHE = 'morningside', AT_ONCE = 5, TRIES = 4;
const wait = ms => new Promise(r => setTimeout(r, ms));
// lets the browser draw and listen; unlike a timer it is not held back in a window behind others
const breath = () => new Promise(r => { const c = new MessageChannel(); c.port1.onmessage = () => { c.port1.close(); r(); }; c.port2.postMessage(0); });

function check() {
  const gl = document.createElement('canvas').getContext('webgl2'); if (!gl) throw Error('This browser has no WebGL 2, which the world needs. A current Chrome, Edge, Firefox or Safari has it.');
  const good = gl.getExtension('EXT_color_buffer_float'), size = gl.getParameter(gl.MAX_TEXTURE_SIZE); gl.getExtension('WEBGL_lose_context')?.loseContext();
  if (!good) throw Error('This graphics card cannot draw to high-range pictures, which the world needs.'); if (size < 4096) throw Error('This graphics card allows only small textures, too small for the world.');
  if (typeof DecompressionStream === 'undefined' || typeof OffscreenCanvas === 'undefined') throw Error('This browser is too old for the world. Please update it.');
}

let brought = 0;      // bytes that came over the net
let store;      // what was downloaded before; names say what is in a file, so an entry never goes stale
async function cache() { if (store === undefined) { try { store = await caches.open(CACHE); } catch { store = null; } } return store; }
async function part(name, size, tick) {
  const url = new URL(name, here).href, c = await cache(), kept = c && await c.match(url).catch(() => null);
  if (kept) { const b = new Uint8Array(await kept.arrayBuffer()); if (b.length === size) { tick(size); return b; } }
  for (let n = 1; ; n++) {
    let got = 0; try {
      const r = await fetch(url, {cache: c ? 'no-store' : 'default'}); if (!r.ok) throw Error('answer ' + r.status);
      const b = new Uint8Array(size), rd = r.body.getReader(); for (;;) { const {done, value} = await rd.read(); if (done) break; if (got + value.length > size) throw Error('too long'); b.set(value, got); got += value.length; tick(value.length); }
      if (got !== size) throw Error('incomplete'); brought += size; if (c) c.put(url, new Response(b, {headers: {'content-type': 'application/octet-stream'}})).catch(() => {}); return b;
    } catch (e) { tick(-got); if (n === TRIES) throw Error('The download was interrupted (' + name + ': ' + e.message + '). Please check the connection and try again.'); await wait(400 * 3 ** (n - 1)); }
  }
}

// Files by name. They lie here as they came; when the engine will want one it is unpacked by a worker, and let go of once it has been read.
class Files {
  constructor() { this.raw = new Map(); this.open = new Map(); this.asked = new Set(); this.jobs = new Map(); this.ids = 0; this.workers = []; this.turn = 0; this.fault = null; this.bells = []; this.coming = new Set(); }
  start() { const n = Math.max(1, Math.min(3, (navigator.hardwareConcurrency || 2) - 1)); for (let k = 0; k < n; k++) { const w = new Worker(new URL('loader-worker.js', here)); w.onmessage = e => this.done(e.data); w.onerror = e => this.stop(e.message || 'the helper could not be started'); this.workers.push(w); } }
  stop(text) { this.fault = Error('The world could not be unpacked: ' + text); this.ring(); }
  ring() { const b = this.bells; this.bells = []; for (const r of b) r(); }
  news() { return new Promise(r => this.bells.push(r)); }      // until something has come in or been unpacked
  add([path, , at, size, kind, , keep, second], bytes) { this.raw.set(path, {kind, keep, bytes: bytes.subarray(at, at + size), more: second ? bytes.subarray(second[0], second[0] + second[1]) : null}); this.names = null; this.coming.delete(path); }
  done({id, out, error}) { const path = this.jobs.get(id); this.jobs.delete(id); this.asked.delete(path); if (error) return this.stop(path + ': ' + error); this.open.set(path, out); this.ring(); }
  prepare(path) {      // true: it can be read
    if (this.open.has(path)) return true; const f = this.raw.get(path); if (!f) return false; if (!f.kind) return true; if (this.asked.has(path)) return false; this.asked.add(path); const id = ++this.ids; this.jobs.set(id, path);
    const bytes = f.bytes.slice(), more = f.more && f.more.slice(); this.workers[this.turn++ % this.workers.length].postMessage({id, kind: f.kind, bytes, more}, more ? [bytes.buffer, more.buffer] : [bytes.buffer]); return false;
  }
  has(list) {      // are all of them here, and unpacked? What is on its way is waited for, for what is not in the bundle nobody waits
    let all = true; for (const n of list.split(',')) {
      if (n.endsWith('*')) { const p = n.slice(0, -1); for (const q of this.coming) if (q.startsWith(p)) all = false; this.names ||= [...this.raw.keys()]; for (const q of this.names) if (q.startsWith(p)) all = this.prepare(q) && all; }
      else if (this.raw.has(n)) all = this.prepare(n) && all; else if (this.coming.has(n)) all = false;
    } return all;
  }
  async until(list) { while (!this.has(list)) { if (this.fault) throw this.fault; await this.news(); } }
  file(n) { const o = this.open.get(n); if (o) return o; const f = this.raw.get(n); return f && !f.kind ? f.bytes : null; }
  taken(n) { const f = this.raw.get(n); if (f && !f.keep) { this.raw.delete(n); this.open.delete(n); this.names = null; } else if (f && f.keep === 1) this.open.delete(n); }
}

export async function boot({canvas, tier, share = 1, go = null, onProgress = () => {}, onStage = () => {}, onLost = () => {}}) {
  tier ??= guessTier()?.tier ?? 1; onStage('download'); check(); onProgress('Asking for the world', 0);
  const answer = await fetch(new URL('world.json', here), {cache: 'no-cache'}).catch(() => null); if (!answer || !answer.ok) throw Error('The world could not be reached. Please check the connection and try again.');
  const index = await answer.json(), files = new Files(), have = new Set(), t0 = performance.now(), log = [];
  tier = Math.max(0, Math.min(2, tier | 0)); if (!index.tiers[tier]) tier = +Object.keys(index.tiers)[0];
  const sets = index.tiers[tier], total = index.engine.size + sets.flatMap(s => index.sets[s].parts).reduce((a, p) => a + p[1], 0);
  let got = 0, step = 0, words = 'Downloading', failed = null, lost = null; const show = () => onProgress(words, Math.min(.999, .62 * got / total + .38 * step / 1000)), tick = n => { got += n; show(); };
  const drop = e => { e.preventDefault(); lost = 'The graphics card has let go of the world. Please reload the page, with less detail if it happens again.'; files.ring(); onLost(lost); }; canvas.addEventListener('webglcontextlost', drop);
  const bring = async (name, count, lanes = AT_ONCE) => { const s = index.sets[name], bin = s.files.reduce((a, f) => { (a[f[1]] ||= []).push(f); return a; }, []); let next = 0; const one = async () => { while (next < s.parts.length && !failed) { const k = next++, [file, size] = s.parts[k], b = await part(file, size, count); for (const f of bin[k] || []) files.add(f, b); files.ring(); } }; await Promise.all(Array.from({length: lanes}, one)); have.add(name); };
  let entered = !go, touched = 0; if (go) { const busy = () => { touched = performance.now(); }, on = ['keydown', 'input', 'pointerdown', 'pointermove', 'wheel', 'touchmove']; for (const e of on) addEventListener(e, busy, {capture: true, passive: true}); go.then(() => { entered = true; for (const e of on) removeEventListener(e, busy, {capture: true}); files.ring(); }); }
  const ask = canvas.getContext; canvas.getContext = (kind, how) => ask.call(canvas, kind, {...how, powerPreference: 'high-performance'});      // a computer with two graphics cards gives the lesser one otherwise
  for (const s of [...sets, 'more' + tier, 'sound']) for (const f of index.sets[s].files) files.coming.add(f[0]); files.start(); const all = (async () => { for (const s of sets) await bring(s, tick); files.ring(); })().catch(e => { failed = e; files.ring(); });
  let bad = null; all.then(() => failed || bring('more' + tier, () => {}, 3)).catch(e => { bad = e; files.ring(); });      // what stands farther from the gate, already while the player is still choosing his name
  const wasm = await part(index.engine.wasm, index.engine.size, tick), {default: create} = await import(new URL(index.engine.js, here).href);
  // squares and things in full, each in a file of its own, are brought when the engine asks for them (nearby.cpp); true: it can be read
  const near = index.sets['near' + tier], pieces = new Map(near.files.map(f => [f[0], f])), under = new Set();
  const piece = n => {
    if (files.raw.has(n)) return files.prepare(n); if (under.has(n) || under.size > 7) return false; under.add(n); const f = pieces.get(n), [file, size] = near.parts[f[1]];
    part(file, size, () => {}).then(b => { files.add(f, b); files.prepare(n); under.delete(n); files.ring(); }, async e => { console.warn(e.message); await wait(5000); under.delete(n); }); return false;
  };
  let light = null; const Module = await create({canvas, wasmBinary: wasm, print: t => console.log(t), printErr: t => console.warn(t), has: n => pieces.has(n) ? piece(n) : files.has(n), file: n => files.file(n), taken: n => files.taken(n),
    // the rooms of a building, brought when somebody comes near its doors (inside.cpp); without them the doors stay shut
    needInside: async n => { let b = null; try { const f = index.inside?.[n]; if (f) b = await part(f[0], f[1], () => {}); } catch (e) { console.warn(e.message); await wait(5000); } const at = b ? Module._malloc(b.length) : 0; if (at) Module.HEAPU8.set(b, at); Module.ccall('on_inside', null, ['string', 'number', 'number'], [n, at, at ? b.length : 0]); if (at) Module._free(at); },
    // the light of another hour is brought when it is first asked for: true means that the engine has to wait (web_light)
    needLight: k => { const n = k ? index.later[tier][0] : sets[0]; if (have.has(n)) return false; light ||= (async () => { try { await bring(n, () => {}); await files.until('assets/light/*'); Module._web_light(k); } catch (e) { console.warn(e); } light = null; })(); return true; }});
  log.push(['engine', performance.now() - t0]); const box = canvas.getBoundingClientRect(), refused = Module._web_start(Math.max(16, Math.round(box.width || innerWidth)), Math.max(16, Math.round(box.height || innerHeight)), tier);
  if (!refused && share < 1) Module._web_share?.(share); if (refused) throw Error(refused === -3 ? 'This graphics card cannot draw to high-range pictures, which the world needs.' : 'The graphics driver refused the world (code ' + refused + ').');
  for (let last = -1, was = '', came = ''; ;) {
    if (failed) throw failed; if (files.fault) throw files.fault; if (lost) throw Error(lost);
    if (!entered) {      // in front of the door: not while something is typed, and nothing that would be drawn
      if (last >= 990) { onProgress('Everything is here', .97); await files.news(); continue; }
      if (performance.now() - touched < 600) { await wait(120); continue; }
    }
    const t = performance.now(), s = Module._web_step(), ms = performance.now() - t; if (s < 0) throw Error(s === -6 ? 'This device has not enough graphics memory for the world. Please try with less detail.' : 'The world arrived damaged (code ' + s + '). Please reload the page.');
    const w = Module.UTF8ToString(Module._web_words()); if (w !== was) { log.push([w, performance.now() - t0]); was = w; } words = got < total ? 'Downloading, ' + Math.round(got / 1e6) + ' of ' + Math.round(total / 1e6) + ' MB' : w; step = s; show(); const at = s < 990 ? 'world' : s < 998 ? 'programs' : 'picture'; if (at !== came) onStage(came = at); if (s >= 1000) break; if (ms > 1) Module.slowest = Math.max(Module.slowest || 0, ms);
    if (s === last && ms < 1.5) await Promise.race([files.news(), wait(60)]); else await breath(); last = s;
  }
  await all; log.push(['in the world', performance.now() - t0]); Module.startLog = log; Module.tier = tier; Module.downloaded = total; Module.fetched = brought; onProgress('Welcome', 1);
  // what stands farther from the gate follows while one is walking already, then the recordings: nobody has to wait for them
  Module.whole = (async () => {
    for (;;) { if (bad) throw bad; if (files.fault) throw files.fault; if (lost) return; const s = Module._web_more(); if (s >= 1000) break; if (s < -1) throw Error('a part of the world arrived damaged (code ' + s + ')'); if (s < 0) await Promise.race([files.news(), wait(500)]); else await wait(30); }
    Module.startLog.push(['everything there', performance.now() - t0]);
  })().catch(e => console.warn('The far parts are missing:', e.message));
  Module.sound = Module.whole.then(() => bring('sound', () => {}, 3)).then(() => files.until('assets/sound*')).then(() => Module._web_sound()).catch(e => console.warn('no sound:', e.message));
  if (await cache()) { const keep = new Set([index.engine.wasm, ...Object.values(index.inside || {}).map(f => f[0]), ...Object.values(index.sets).flatMap(s => s.parts.map(p => p[0]))].map(n => new URL(n, here).href)); store.keys().then(k => { for (const q of k) if (!keep.has(q.url)) store.delete(q); }).catch(() => {}); }
  return Module;
}
