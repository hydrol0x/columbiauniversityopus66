// Stands in for loader.js and the engine while the page is worked on: the same functions, a flat world on a 2D canvas over a still picture.
// It takes keys the way the real one does (GLFW listens on the window and swallows Tab and Backspace), so that the page meets the same trouble.
export async function boot({ canvas, onProgress = () => {}, go = Promise.resolve() }) {
  const q = new URLSearchParams(location.search), wait = ms => new Promise(r => setTimeout(r, ms)), T = +(q.get('load') || 900); if (q.has('fail')) throw Error('This browser has no WebGL 2, which the campus needs. A newer browser will do.');
  for (let i = 0; i <= 10; i++) { onProgress(`Downloading, ${i * 12} of 120 MB`, i * .09); await wait(T / 10); } onProgress('Everything is here', .9); await go; onProgress('Building the campus', .93); await wait(T / 2); onProgress('', 1);
  const heap = new ArrayBuffer(48 << 20), HEAPU8 = new Uint8Array(heap), HEAPF32 = new Float32Array(heap), free = new Map(), size = new Map(); let top = 1 << 16;
  const g = canvas.getContext('2d'), back = Object.assign(new Image(), { src: q.get('back') || 'still.jpg' }), people = new Map(), faces = new Map(), keys = new Set(), calls = [];
  const me = { x: -.5, y: -98, z: 29, h: Math.PI / 2, view: Math.PI / 2, pitch: 0, speed: 0, up: 0, vz: 0, far: 3.2, look: null }; let offset = 0, listen = true, pad = [0, 0, 0], grabbed = false, frames = 0;
  const now = () => Date.now() / 1000 + offset, STATE = 1024, TAGS = 2048, note = (...a) => { calls.push(a); if (calls.length > 5000) calls.shift(); };
  const M = {
    HEAPU8, HEAPF32, calls, people, faces, me, get listens() { return listen; }, get grabbed() { return grabbed; },
    _malloc(n) { n = n + 15 & ~15; const f = free.get(n); let p = f?.pop(); if (!p) { p = top; top += n; if (top > heap.byteLength) throw Error('mock heap is full'); } size.set(p, n); return p; }, _free(p) { const n = size.get(p); if (n) { size.delete(p); free.has(n) || free.set(n, []); free.get(n).push(p); } },
    ccall(f, ret, types, args) { return M['_' + f](...args); },
    _on_clock(t) { offset = t - Date.now() / 1000; }, _on_me(j) { me.look = JSON.parse(j); note('on_me', me.look); }, _on_spawn(x, y, d) { me.x = x; me.y = y; me.h = me.view = d * Math.PI / 180; note('on_spawn', x, y, d); },
    _on_person(id, j) { const p = people.get(id) || { x: 0, y: 0, z: 0, h: 0 }; p.look = JSON.parse(j); people.set(id, p); note('on_person', id); }, _on_move(id, t, state, pitch, speed, h, view, x, y, z) { Object.assign(people.get(id) || {}, { away: false, state, pitch, speed, h, view, x, y, z }); note('on_move', id); },
    _on_away(id, since, x, y, z, h) { Object.assign(people.get(id) || {}, { away: true, since, x0: x, y0: y, z, h }); note('on_away', id); }, _on_gone(id) { people.delete(id); note('on_gone', id); },
    _on_face(id, a, b) { faces.set(id, [HEAPU8[a], HEAPU8[a + 1], HEAPU8[a + 2], HEAPU8[b]]); note('on_face', id); }, _on_input(ahead, aside, turn, tilt, buttons) { pad = [ahead, aside, buttons]; me.view += turn; me.pitch = Math.max(-1.4, Math.min(1.4, me.pitch + tilt)); note('on_input', ahead, aside, turn, tilt, buttons); },
    _on_zoom(n) { if (!me.far) { if (n < 0) me.far = 1.3; } else { me.far = Math.min(7, me.far * .86 ** n); if (me.far < 1.1) me.far = 0; } note('on_zoom', n); }, _on_keys(on) { listen = !!on; if (!on) { keys.clear(); grabbed = false; } note('on_keys', on); },
    _on_state() { HEAPF32.set([me.up > 0 ? 1 : 0, me.pitch, me.speed, me.h, me.view, me.x, me.y, me.z + me.up, me.far], STATE >> 2); return STATE; },
    _on_crowd() {}, _on_tags() { let n = 0; if (me.far) { const s = seen({ x: me.x, y: me.y, z: me.z + me.up }, 2.05); if (s) HEAPF32.set([0, s.x, s.y, s.ppm, 1, s.d, 0], (TAGS >> 2) + 1 + 7 * n++); } for (const [id, p] of people) { const s = seen(p, 2.05); if (!s) continue; HEAPF32.set([id, s.x, s.y, s.ppm, Math.min(1, Math.max(0, (90 - s.d) / 30)), s.d, p.away ? 1 : 0], (TAGS >> 2) + 1 + 7 * n++); } HEAPF32[TAGS >> 2] = n; return TAGS; },
  };
  const eye = () => ({ x: me.x - Math.cos(me.view) * me.far, y: me.y - Math.sin(me.view) * me.far, z: me.z + 1.6 + (me.far ? .35 : 0) + me.up * .5 });
  function seen(p, up) { const e = eye(), c = Math.cos(me.view), s = Math.sin(me.view), dx = p.x - e.x, dy = p.y - e.y, a = dx * c + dy * s, r = dx * s - dy * c; if (a < .6) return null; const W = canvas.width, H = canvas.height, f = .9 * Math.max(H, W * .6), ppm = f / a; return { x: .5 + r * ppm / W, y: .46 - (p.z + up - e.z - Math.tan(me.pitch) * a) * ppm / H, ppm: ppm / (devicePixelRatio || 1), d: Math.hypot(dx, dy) }; }
  const swallow = e => { if (e.keyCode === 9 || e.keyCode === 8) e.preventDefault(); if (listen) keys.add(e.code); };
  addEventListener('keydown', swallow, true); addEventListener('keyup', e => keys.delete(e.code), true); canvas.addEventListener('mousedown', () => { if (listen) grabbed = true; }); canvas.addEventListener('mousemove', e => { if (e.buttons) { me.view -= e.movementX * .004; me.pitch -= e.movementY * .003; } }); canvas.addEventListener('wheel', e => M._on_zoom(-Math.sign(e.deltaY)));
  function body(p, look, h) { const s = seen(p, 0), t = seen(p, 1.78); if (!s) return; const W = canvas.width, H = canvas.height, x = s.x * W, y = s.y * H, k = y - t.y * H; const oval = (cx, cy, rx, ry, c) => { g.fillStyle = c; g.beginPath(); g.ellipse(x + cx * k, y - cy * k, rx * k, ry * k, 0, 0, 7); g.fill(); }; oval(0, 0, .2, .03, 'rgba(0,0,0,.35)'); g.fillStyle = '#' + (look?.legs || '333a45'); g.fillRect(x - .085 * k, y - .5 * k, .17 * k, .5 * k); g.fillStyle = '#' + (look?.top || '333333'); g.beginPath(); g.roundRect(x - .13 * k, y - .86 * k, .26 * k, .42 * k, .05 * k); g.fill(); oval(0, .93, .05, .07, '#' + (look?.skin || 'c08a6a')); oval(-.0, .965, .056, .045, '#' + (look?.hairC || '2a2422')); }
  let last = performance.now();
  function frame(t) {
    const dt = Math.min(.1, (t - last) / 1000), dpr = Math.min(2, devicePixelRatio || 1), r = canvas.getBoundingClientRect(), W = canvas.width = Math.round(r.width * dpr), H = canvas.height = Math.round(r.height * dpr); last = t; frames++;
    const k = c => keys.has(c) ? 1 : 0, a = k('KeyW') - k('KeyS') + pad[0], b = k('KeyD') - k('KeyA') + pad[1], fast = k('ShiftLeft') || pad[2] & 3 ? 3 : 1.4, m = Math.min(1, Math.hypot(a, b)); if (!pad[2] && !pad[0] && !pad[1]) pad = [0, 0, 0];
    me.speed = m * fast; if (m > .01) { const w = me.view + Math.atan2(-b, a); me.h = w; me.x += Math.cos(w) * me.speed * dt; me.y += Math.sin(w) * me.speed * dt; } if ((k('Space') || pad[2] & 4) && me.up === 0) me.vz = 3.2; me.up = Math.max(0, me.up + me.vz * dt); me.vz = me.up > 0 ? me.vz - 9.8 * dt : 0;
    for (const p of people.values()) if (p.away) { const u = (now() - p.since) * .12 + p.x0; p.x = p.x0 + Math.sin(u) * 6; p.y = p.y0 + 3 + Math.cos(u) * 5; }
    if (back.naturalWidth) { const s = Math.max(W / back.naturalWidth, H / back.naturalHeight) * 1.5, w = back.naturalWidth * s, h = back.naturalHeight * s; let x = (me.view - Math.PI / 2) * W * .6 + (W - w) / 2; x = ((x % w) - w) % w; for (; x < W; x += w) g.drawImage(back, x, (H - h) * .45 + Math.tan(me.pitch) * H * .8, w, h); } else { g.fillStyle = '#8f9aa1'; g.fillRect(0, 0, W, H); }
    for (const p of [...people.values()].sort((a, b) => (seen(b, 0)?.d || 0) - (seen(a, 0)?.d || 0))) body(p, p.look); if (me.far) body({ x: me.x, y: me.y, z: me.z + me.up }, me.look);
    requestAnimationFrame(frame);
  }
  await back.decode().catch(() => {}); requestAnimationFrame(frame); return M;
}
