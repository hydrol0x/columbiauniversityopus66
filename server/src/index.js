// In front of the campus object: who may ask, what can be answered from a cache, and errors that a browser is allowed to read.
// The big files (the cooked world) lie beside this program as static assets (wrangler.toml): Cloudflare hands those out by itself, free of charge and without starting it. What is asked for here and is no /api/ is either
// in the key-value store WORLD, if there is one (docs/HOSTING.md: for an account that cannot take the assets), or it does not exist.
import { HEAD_MOST, LITE_MOST } from "./check.js";
import { household } from "./campus.js";
import { fits, locked } from "./key.js";
export { Campus } from "./campus.js";

const FOREVER = "public, max-age=31536000, immutable", A_DAY = "public, max-age=86400", KEEPS = 5000, FACE_KEEPS = 60000, FACES = 48 << 20;      // ms, ms, bytes
let world = null;      // {at, text}: the last answer of /api/world; every running copy of the worker has its own
const faces = new Map();      // path -> {at, bytes}: a lecture hall that comes in together asks for the same faces, and the object should hear of it once. Some 170 whole heads: a copy of the worker has 128 MB for everything. In the order in which they were last asked for: the first goes when there is no room
let held = 0;      // bytes in there
const drop = path => { held -= faces.get(path)?.bytes.byteLength || 0; faces.delete(path); };
// So many questions may one address have for the object: 1500 at once, then 25 a second. Only roughly, every copy of the worker counts for itself; but one machine that asks without end does not reach what everybody shares.
const asked = new Map();
// Faces have a count of their own, since whoever comes into a full hall asks for all of them: 4000 at once, then 100 a second, and what is not there counts five times. They must not use up what joining and walking need.
function tooOften(who, most = 1500, each = 25) {
    const now = Date.now() / 1000, g = asked.get(who), room = Math.min(most, g ? g.room + (now - g.at) * each : most);
    if (asked.size > 10000) for (const [k, a] of asked) if (now - a.at > 60) asked.delete(k); if (asked.size > 50000) asked.clear();
    asked.set(who, { room: Math.max(0, room - 1), at: now }); return room < 1;
}

function mayAsk(origin, list, own) {
    return origin === own || (list || "").split(",").some(o => (o = o.trim()) && (o.endsWith(":*") ? origin === o.slice(0, -2) || origin.startsWith(o.slice(0, -1)) && /^\d{1,5}$/.test(origin.slice(o.length - 1)) : origin === o));
}
const TYPES = { js: "text/javascript; charset=utf-8", mjs: "text/javascript; charset=utf-8", json: "application/json", wasm: "application/wasm", webp: "image/webp" };
// The same as the assets get from their _headers: every name says what is in the file, so any page may keep it for good. ?from= and ?size= ask for a stretch of a larger file (tools/publish.py --kv puts many small ones into one).
async function big(url, request, env) {
    const name = decodeURIComponent(url.pathname.slice(1)); if (!env.WORLD || !/^(w|p|world|vision|bodies)-[\w.\/-]+$/.test(name) || (request.method !== "GET" && request.method !== "HEAD")) return null;
    const from = url.searchParams.get("from"), size = url.searchParams.get("size"), cut = /^\d{1,9}$/.test(from ?? "") && /^\d{1,9}$/.test(size ?? "");
    let body = await env.WORLD.get(name, { type: cut ? "arrayBuffer" : "stream", cacheTtl: 86400 }); if (!body) return null;
    if (cut) { if (+from + +size > body.byteLength) return error(416, "That is not all there."); body = body.slice(+from, +from + +size); }
    const headers = { "Content-Type": TYPES[name.split(".").pop()] || "application/octet-stream", "Cache-Control": FOREVER, "Access-Control-Allow-Origin": "*", "Cross-Origin-Resource-Policy": "cross-origin", "X-Content-Type-Options": "nosniff" };
    return new Response(request.method === "HEAD" ? null : body, { headers });
}
const error = (status, words) => Response.json({ error: words }, { status, headers: { "Cache-Control": "no-store" } });

async function answer(request, env, ctx, path) {
    // One object for everybody, started near New York. The address goes along for the limits on how often somebody may join.
    const ip = request.headers.get("CF-Connecting-IP") || "local", often = () => tooOften("face " + household(ip), 4000, 100), campus = (face = false) => {
        const headers = new Headers(request.headers); headers.set("X-From", ip); if (face ? often() : tooOften(household(ip))) { const r = error(429, "That was too much at once. Please wait a moment."); r.headers.set("Retry-After", "5"); return r; }
        return env.CAMPUS.get(env.CAMPUS.idFromName("morningside"), { locationHint: "enam" }).fetch(new Request("https://campus" + path, { method: request.method, headers, body: request.body }));
    };
    if (+request.headers.get("Content-Length") > (HEAD_MOST + LITE_MOST) * 1.5 + 8192) return error(413, "That is too large.");
    if (path === "/api/world" && request.method === "GET") {
        if (!world || Date.now() - world.at > KEEPS) { const r = await campus(); if (!r.ok) return r; world = { text: await r.text(), at: Date.now() }; }
        return new Response(world.text, { headers: { "Content-Type": "application/json", "Cache-Control": locked(env) ? "no-store" : "public, max-age=5" } });
    }
    if ((path.startsWith("/api/face/") || path.startsWith("/api/lite/") /* its light copy */) && request.method === "GET") {
        // The name of a face is the hash of its bytes, so a copy is never wrong. But a deleted face is to be gone: from here at once, elsewhere at Cloudflare within minutes, from the browsers after a day. (On workers.dev there is no cache behind caches.default; put and match do nothing there.)
        const key = "https://campus" + path, near = faces.get(path); let bytes = near && Date.now() - near.at < FACE_KEEPS ? near.bytes : null; if (bytes) faces.delete(path), faces.set(path, near);
        if (!bytes) {
            let r = locked(env) ? null : await caches.default.match(key); const had = !!r; r ||= await campus(true); if (!r.ok) { if (r.status === 404) for (let k = 0; k < 4; k++) often(); return r; }
            bytes = await r.arrayBuffer(); drop(path); faces.set(path, { at: Date.now(), bytes }); held += bytes.byteLength; while (held > FACES) drop(faces.keys().next().value);
            if (!had && !locked(env)) ctx.waitUntil(caches.default.put(key, new Response(bytes, { headers: { "Cache-Control": "public, max-age=300" } })));
        }
        return new Response(bytes, { headers: { "Content-Type": "application/octet-stream", "Cache-Control": locked(env) ? "private, max-age=86400" : A_DAY } });
    }
    if (path === "/api/ws") {
        if (request.headers.get("Upgrade")?.toLowerCase() !== "websocket") return error(426, "This address is for WebSockets.");
        if (!request.headers.get("Origin")) return error(403, "This page may not use the campus server.");
    }
    const r = await campus(), old = r.headers.get("X-Old-Face"); if (!old) return r;      // somebody has deleted or changed their face
    for (const o of old.split(" ")) { drop(o); await caches.default.delete("https://campus" + o); } const q = new Response(r.body, r); q.headers.delete("X-Old-Face"); return q;
}

export default {
    async fetch(request, env, ctx) {
        const url = new URL(request.url), path = /\/api\/.*$/.exec(url.pathname)?.[0], origin = request.headers.get("Origin");      // anish.bio/columbia/api/... works as well as .../api/...
        if (!path) {
            if (url.pathname === "/" && env.PAGE) return Response.redirect(env.PAGE, 302);
            let r = null; try { r = await big(url, request, env); } catch (e) { console.error(e); r = error(503, "The campus cannot be reached at the moment. Please try again later."); }
            r ||= error(404, "There is nothing here."); if (!r.headers.has("Access-Control-Allow-Origin")) r.headers.set("Access-Control-Allow-Origin", "*"); return r;      // the page has to be able to read that a file is gone: it is from another version then
        }
        if (origin && !mayAsk(origin, env.ORIGINS, url.origin)) return error(403, "This page may not use the campus server.");
        let r;
        if (request.method === "OPTIONS") r = new Response(null, { status: 204, headers: { "Access-Control-Allow-Methods": "GET, POST, PUT, DELETE", "Access-Control-Allow-Headers": "Authorization, Content-Type" + (locked(env) ? ", X-Try-Key" : ""), "Access-Control-Max-Age": "86400" } });
        else if (!fits(env, request.headers.get("X-Try-Key")) && !(path === "/api/ws" && request.headers.get("Upgrade")?.toLowerCase() === "websocket" /* a browser cannot send a header with it: the key comes with the first word, campus.js */)) r = new Response(null, { status: 401, headers: { "Cache-Control": "no-store" } });
        else try { r = await answer(request, env, ctx, path); }
        catch (e) { console.error(e); r = error(503, "The campus cannot be reached at the moment. Please try again later."); }
        if (r.status === 101) return r;
        r = new Response(r.body, r); r.headers.set("X-Content-Type-Options", "nosniff"); r.headers.set("X-Robots-Tag", "noindex"); r.headers.append("Vary", "Origin");
        if (origin) { r.headers.set("Access-Control-Allow-Origin", origin); r.headers.set("Access-Control-Expose-Headers", "Retry-After"); }
        return r;
    }
};
