// In front of the campus object: who may ask, what can be answered from a cache, and errors that a browser is allowed to read.
import { FACE_MOST } from "./check.js";
import { household } from "./campus.js";
export { Campus } from "./campus.js";

const A_DAY = "public, max-age=86400", WORLD_KEEPS = 5000, FACE_KEEPS = 60000, FACES = 300;      // ms, ms, how many
let world = null;      // {at, text}: the last answer of /api/world; every running copy of the worker has its own
const faces = new Map();      // path -> {at, bytes}: a lecture hall that comes in together asks for the same faces, and the object should hear of it once. At most 300 of 160 KB
// So many questions may one address have for the object: 1500 at once, then 25 a second. Only roughly, every copy of the worker counts for itself; but one machine that asks without end does not reach what everybody shares.
const asked = new Map();
function tooOften(ip) {
    const now = Date.now() / 1000, g = asked.get(ip), room = Math.min(1500, g ? g.room + (now - g.at) * 25 : 1500);
    if (asked.size > 10000) for (const [k, a] of asked) if (now - a.at > 60) asked.delete(k); if (asked.size > 50000) asked.clear();
    asked.set(ip, { room: Math.max(0, room - 1), at: now }); return room < 1;
}

function mayAsk(origin, list, own) {
    return origin === own || (list || "").split(",").some(o => (o = o.trim()) && (o.endsWith(":*") ? origin === o.slice(0, -2) || origin.startsWith(o.slice(0, -1)) && /^\d{1,5}$/.test(origin.slice(o.length - 1)) : origin === o));
}
const error = (status, words) => Response.json({ error: words }, { status, headers: { "Cache-Control": "no-store" } });

async function answer(request, env, ctx, path) {
    // One object for everybody, started near New York. The address goes along for the limits on how often somebody may join.
    const campus = () => {
        const ip = request.headers.get("CF-Connecting-IP") || "local", headers = new Headers(request.headers); headers.set("X-From", ip); if (tooOften(household(ip))) { const r = error(429, "That was too much at once. Please wait a moment."); r.headers.set("Retry-After", "5"); return r; }
        return env.CAMPUS.get(env.CAMPUS.idFromName("morningside"), { locationHint: "enam" }).fetch(new Request("https://campus" + path, { method: request.method, headers, body: request.body }));
    };
    if (+request.headers.get("Content-Length") > FACE_MOST * 1.5 + 8192) return error(413, "That is too large.");
    if (path === "/api/world" && request.method === "GET") {
        if (!world || Date.now() - world.at > WORLD_KEEPS) { const r = await campus(); if (!r.ok) return r; world = { text: await r.text(), at: Date.now() }; }
        return new Response(world.text, { headers: { "Content-Type": "application/json", "Cache-Control": "public, max-age=5" } });
    }
    if (path.startsWith("/api/face/") && request.method === "GET") {
        // The name of a face is the hash of its bytes, so a copy is never wrong. But a deleted face is to be gone: from here at once, elsewhere at Cloudflare within minutes, from the browsers after a day. (On workers.dev there is no cache behind caches.default; put and match do nothing there.)
        const key = "https://campus" + path, near = faces.get(path); let bytes = near && Date.now() - near.at < FACE_KEEPS ? near.bytes : null;
        if (!bytes) {
            let r = await caches.default.match(key); const had = !!r; r ||= await campus(); if (!r.ok) return r;
            bytes = await r.arrayBuffer(); faces.delete(path); faces.set(path, { at: Date.now(), bytes }); if (faces.size > FACES) faces.delete(faces.keys().next().value);
            if (!had) ctx.waitUntil(caches.default.put(key, new Response(bytes, { headers: { "Cache-Control": "public, max-age=300" } })));
        }
        return new Response(bytes, { headers: { "Content-Type": "application/octet-stream", "Cache-Control": A_DAY } });
    }
    if (path === "/api/ws") {
        if (request.headers.get("Upgrade")?.toLowerCase() !== "websocket") return error(426, "This address is for WebSockets.");
        if (!request.headers.get("Origin")) return error(403, "This page may not use the campus server.");
    }
    const r = await campus(), old = r.headers.get("X-Old-Face"); if (!old) return r;      // somebody has deleted or changed their face
    faces.delete(old); await caches.default.delete("https://campus" + old); const q = new Response(r.body, r); q.headers.delete("X-Old-Face"); return q;
}

export default {
    async fetch(request, env, ctx) {
        const url = new URL(request.url), path = /\/api\/.*$/.exec(url.pathname)?.[0], origin = request.headers.get("Origin");      // anish.bio/columbia/api/... works as well as .../api/...
        if (!path) return error(404, "There is nothing here.");
        if (origin && !mayAsk(origin, env.ORIGINS, url.origin)) return error(403, "This page may not use the campus server.");
        let r;
        if (request.method === "OPTIONS") r = new Response(null, { status: 204, headers: { "Access-Control-Allow-Methods": "GET, POST, PUT, DELETE", "Access-Control-Allow-Headers": "Authorization, Content-Type", "Access-Control-Max-Age": "86400" } });
        else try { r = await answer(request, env, ctx, path); }
        catch (e) { console.error(e); r = error(503, "The campus cannot be reached at the moment. Please try again later."); }
        if (r.status === 101) return r;
        r = new Response(r.body, r); r.headers.set("X-Content-Type-Options", "nosniff"); r.headers.set("X-Robots-Tag", "noindex"); r.headers.append("Vary", "Origin");
        if (origin) { r.headers.set("Access-Control-Allow-Origin", origin); r.headers.set("Access-Control-Expose-Headers", "Retry-After"); }
        return r;
    }
};
