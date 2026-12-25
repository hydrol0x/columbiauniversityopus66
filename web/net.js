// The way to the server (docs/ONLINE.md): accounts over HTTP, everybody else's whereabouts over one WebSocket, their faces when they come near.
import { SERVER } from './config.js';

const TURN = 65536 / (2 * Math.PI), DEG90 = Math.PI / 2;

// An error whose words are meant for the player. `status` 0: the server did not answer at all.
export class Refusal extends Error { constructor(words, status) { super(words); this.status = status; } }

export const store = {      // private windows and strict settings throw on every access
  get(k) { try { return localStorage.getItem('morningside.' + k); } catch { return null; } },
  set(k, v) { try { v == null ? localStorage.removeItem('morningside.' + k) : localStorage.setItem('morningside.' + k, v); } catch { /* it is only not remembered */ } },
  json(k) { try { return JSON.parse(this.get(k)); } catch { return null; } },
};

export function base64(bytes) { let s = ''; for (let i = 0; i < bytes.length; i += 32768) s += String.fromCharCode.apply(null, bytes.subarray(i, i + 32768)); return btoa(s); }

export function createNet() {
  const heard = {}, people = new Map();      // people: id -> person as the server last described them, with the last known place
  const net = { people, me: store.get('token') && store.json('me'), token: store.get('token'), keep: 90 /* faces that the engine holds at a time, a megabyte each */, state: 'off', on(k, f) { (heard[k] ||= []).push(f); return net; } };
  const tell = (k, ...a) => { for (const f of heard[k] || []) f(...a); };
  const setState = s => { if (net.state !== s) { net.state = s; tell('state', s); } };

  // ---- HTTP
  async function api(method, path, body, wait = 12000) {
    const head = {}; if (net.token) head.Authorization = 'Bearer ' + net.token; if (body) head['Content-Type'] = 'application/json';
    const stop = new AbortController(), t = setTimeout(() => stop.abort(), wait); let r, j = null;
    try { r = await fetch(SERVER + 'api/' + path, { method, headers: head, body: body && JSON.stringify(body), signal: stop.signal, cache: 'no-store', priority: 'high' }); try { j = await r.json(); } catch { /* no words came with it */ } }
    catch { throw new Refusal('The server cannot be reached.', 0); } finally { clearTimeout(t); }
    // a refusal without words is not from our server: a host without it behind the page, or Cloudflare when the free allowance of the day is used up. Then one goes on alone, as when nothing answers
    if (!r.ok) throw new Refusal(j?.error || 'The server cannot be reached.', r.status >= 500 || !j?.error ? 0 : r.status);
    if (!j && r.status !== 204) throw new Refusal('The server cannot be reached.', 0);
    return j;
  }
  const mine = p => { net.me = p; store.set('me', JSON.stringify({ id: p.id, name: p.name, school: p.school, look: p.look })); tell('me', p); return p; };
  const keep = ({ token, person }) => { net.token = token; store.set('token', token); return mine(person); };
  net.world = () => api('GET', 'world', null, 6000);
  net.join = who => api('POST', 'join', { once: who.once ||= [...crypto.getRandomValues(new Uint8Array(12))].map(b => b.toString(16).padStart(2, '0')).join('') /* asked again after an answer that got lost, the same character comes back and not a second one */, name: who.name, school: who.school, look: who.look, ...(who.face ? { face: base64(who.face) } : {}) }, who.face ? 20000 : 10000).then(keep);
  net.whoAmI = () => api('GET', 'me', null, 8000).then(j => mine(j.person));
  net.change = what => api('PUT', 'me', 'face' in what && what.face ? { ...what, face: base64(what.face) } : what, 20000).then(j => mine(j.person));
  net.pair = () => api('POST', 'pair').then(j => j.code);
  net.claim = code => api('POST', 'pair/claim', { code }).then(keep);
  net.forget = () => { net.leave(); net.token = null; net.me = null; people.clear(); store.set('token', null); store.set('me', null); store.set('picture', null); };
  net.erase = () => api('DELETE', 'me').then(() => net.forget());
  net.face = async p => { const r = await fetch(`${SERVER}api/face/${p.id}/${p.look.face}`); if (!r.ok) throw new Refusal('That face is not there.', r.status); return new Uint8Array(await r.arrayBuffer()); };

  // ---- the clock of the server: the answer that travelled the shortest is the most exact
  let offset = 0, best = 1e9; const local = () => (performance.timeOrigin + performance.now()) / 1000;
  net.now = () => local() + offset;
  const clock = (now, trip) => { best *= 1.1; if (trip <= best) { best = trip; offset = now + trip / 2 - local(); engine?._on_clock(net.now()); } };

  // ---- the engine
  let engine = null, decode = null; const given = new Map(), broken = new Set(); let fetching = 0;
  const bare = id => { given.delete(id); engine?._on_face(id, 0, 0); };
  const words = (f, id, look) => engine.ccall(f, null, ['number', 'string'], [id, JSON.stringify(look)]);
  const put = p => {      // one other person into the world, with all that is known
    if (!engine || p.id === net.me?.id) return; words('on_person', p.id, p.look);
    if (p.online) engine._on_move(p.id, net.now(), 0, 0, 0, p.h || 0, p.h || 0, p.x, p.y, p.z); else engine._on_away(p.id, p.since || net.now(), p.x, p.y, p.z, p.h || 0);
  };
  net.giveFace = (id, f) => {      // f: {rgba, shape} of avatar.js
    if (!engine) return; const a = engine._malloc(f.rgba.length) >>> 0, b = engine._malloc(f.shape.length) >>> 0;
    if (a && b) { engine.HEAPU8.set(f.rgba, a); engine.HEAPU8.set(new Uint8Array(f.shape.buffer, f.shape.byteOffset, f.shape.length), b); engine._on_face(id, a, b); }
    engine._free(a); engine._free(b);
  };
  const far = p => { const s = net.here; return s ? Math.hypot(p.x - s.x, p.y - s.y) : 0; };
  net.near = null;      // set by the page: ids that have a name tag at the moment, with their distances (Map), so that wanderers count where they are now and not where they were left
  async function faces() {      // the nearest first and one after the other: each is a picture to be unpacked
    if (!engine || !decode || fetching) return; const seen = net.near?.() || new Map(); if (given.size >= net.keep) for (const id of [...given.keys()]) { if (!seen.has(id)) bare(id); if (given.size < net.keep * .8) break; }
    let who = null, d0 = given.size < net.keep * .6 ? 140 : given.size < net.keep ? 60 : 0;
    for (const p of people.values()) { const f = p.look?.face; if (!f || given.get(p.id) === f || broken.has(f)) continue; const d = seen.get(p.id) ?? (p.online ? far(p) : Infinity); if (d < d0) d0 = d, who = p; }
    if (!who) return; fetching = 1; const f = who.look.face;
    try { const got = await decode(await net.face(who)); if (people.get(who.id)?.look.face === f) { net.giveFace(who.id, got); given.set(who.id, f); } } catch (e) { if (e.status !== 0) broken.add(f); } finally { fetching = 0; }
  }
  net.attach = (eng, decodeFace) => {      // from here on the world shows who is here; may be called before or after the connection stands
    engine = eng; decode = decodeFace; engine._on_clock(net.now()); for (const p of people.values()) put(p);
    setInterval(() => engine._on_clock(net.now()), 5000); setInterval(faces, 150); setInterval(move, 100);
  };

  // ---- the WebSocket
  let full = ''; Object.defineProperty(net, 'full', { get: () => full });      // the server's words while there is no room
  let ws = null, want = false, tries = 0, again = 0, heardAt = 0;
  const gone = id => { people.delete(id); given.delete(id); engine?._on_gone(id); };
  const learn = p => { if (p.id === net.me?.id) return mine({ ...net.me, ...p }); const old = people.get(p.id); if (old && old.look?.face !== p.look?.face) bare(p.id); people.set(p.id, p); put(p); };
  const on = {
    hi(m) {
      clock(m.now, .1); mine(m.you); tries = 0; full = ''; const now = new Set(m.people.map(p => p.id)); for (const id of [...people.keys()]) if (!now.has(id)) gone(id);
      for (const p of m.people) if (p.id !== m.you.id) learn(p); people.delete(m.you.id); sent = null; setState('on'); tell('people'); ping(); setTimeout(ping, 1500);
    },
    in(m) { learn(m.p); tell('people'); }, out(m) { learn(m.p); tell('people'); },
    look(m) { const p = m.p; if (p.id === net.me?.id) return void mine({ ...net.me, ...p }); const old = people.get(p.id); if (old?.look?.face !== p.look?.face) bare(p.id); people.set(p.id, { ...old, ...p }); if (engine) words('on_person', p.id, p.look); tell('people'); },
    gone(m) { gone(m.id); tell('people'); },
    pong(m) { clock(m.now, Math.max(.001, local() - m.c)); },
    bye(m) { if (m.why === 'elsewhere' || m.why === 'deleted') { want = false; setState(m.why === 'deleted' ? 'refused' : m.why); } },      // for any other reason the page connects again by itself
    no(m) { if (m.why === 'full') { full = m.error || 'The campus is full at the moment.'; tries = 5; } else { want = false; setState('refused'); } },
  };
  function moved(d) {      // where the others are now
    const n = d.getUint16(2, true), t = d.getFloat64(4, true);
    for (let i = 0, o = 12; i < n && o + 24 <= d.byteLength; i++, o += 24) {
      const id = d.getUint32(o, true), p = people.get(id); if (!p) continue; p.x = d.getFloat32(o + 12, true); p.y = d.getFloat32(o + 16, true); p.z = d.getFloat32(o + 20, true); p.h = d.getUint16(o + 6, true) / TURN;
      engine?._on_move(id, t - d.getUint8(o + 11) / 1000, d.getUint8(o + 4), d.getInt8(o + 5) / 127 * DEG90, d.getUint8(o + 10) / 20, p.h, d.getUint16(o + 8, true) / TURN, p.x, p.y, p.z);
    }
  }
  function open() {
    clearTimeout(again); if (!want || !net.token || ws) return; setState('trying'); let s; try { s = ws = new WebSocket(SERVER.replace(/^http/, 'ws') + 'api/ws'); } catch { return later(); } s.binaryType = 'arraybuffer';
    const slow = setTimeout(() => s.close(), 9000);
    s.onopen = () => s.send(JSON.stringify({ t: 'hello', token: net.token }));
    s.onmessage = e => { if (s !== ws) return; heardAt = performance.now(); if (typeof e.data === 'string') { clearTimeout(slow); let m; try { m = JSON.parse(e.data); } catch { return; } on[m.t]?.(m); } else { const d = new DataView(e.data); if (d.byteLength >= 12 && d.getUint8(0) === 2) moved(d); } };
    s.onclose = () => { clearTimeout(slow); if (s !== ws) return; ws = null; if (want) { setState('trying'); later(); } };
  }
  const later = () => { clearTimeout(again); again = setTimeout(open, Math.min(30000, 700 * 2 ** tries++) * (.7 + Math.random() * .6)); };      // not everybody at the same moment after the server was away
  const soon = () => { if (want && !ws) { tries = 0; open(); } };
  net.enter = () => { want = true; tries = 0; soon(); };
  net.leave = () => { want = false; clearTimeout(again); const s = ws; ws = null; s?.close(1000); setState('off'); };
  addEventListener('online', soon); addEventListener('pagehide', () => { ws?.close(1000); }); addEventListener('pageshow', e => { if (e.persisted) soon(); }); document.addEventListener('visibilitychange', () => { if (!document.hidden) soon(); });
  const ping = () => { if (ws?.readyState === 1) ws.send(JSON.stringify({ t: 'ping', c: local() })); };
  setInterval(() => { if (ws?.readyState === 1 && performance.now() - heardAt > 65000) { const s = ws; ws = null; s.close(); setState('trying'); later(); } else ping(); }, 20000);

  // ---- my own movement: at most ten a second and only what is new
  let sent = null, sentAt = 0; const out = new DataView(new ArrayBuffer(20)), wrap = a => ((Math.round(a * TURN) % 65536) + 65536) % 65536;
  function move() {
    const p = engine._on_state() >>> 2; if (!p) return; const h = engine.HEAPF32, x = h[p + 5], y = h[p + 6], z = h[p + 7]; net.here = { x, y, z, heading: h[p + 3], view: h[p + 4], camera: h[p + 8], seat: h[p + 9] };
    if (ws?.readyState !== 1 || net.state !== 'on') return;
    const now = [h[p] & 31, Math.max(-127, Math.min(127, Math.round(h[p + 1] / DEG90 * 127))), Math.max(0, Math.min(255, Math.round(h[p + 2] * 20))), wrap(h[p + 3]), wrap(h[p + 4]), x, y, z];
    if (!now.every(Number.isFinite) || sent && now.every((v, i) => i < 5 ? Math.abs(v - sent[i]) <= (i === 1 ? 1 : i > 2 ? 90 : 0) : Math.abs(v - sent[i]) < .01)) return;
    if (sent && performance.now() - sentAt < 5000 && ![...people.values()].some(p => p.online)) return;      // nobody is looking: the server only needs to know where I was
    out.setUint8(0, 1); out.setUint8(1, now[0]); out.setInt8(2, now[1]); out.setUint8(3, now[2]); out.setUint16(4, now[3], true); out.setUint16(6, now[4], true); out.setFloat32(8, x, true); out.setFloat32(12, y, true); out.setFloat32(16, z, true);
    ws.send(out.buffer); sent = now; sentAt = performance.now();
  }
  return net;
}
