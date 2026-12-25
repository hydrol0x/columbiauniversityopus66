// In front of the campus object: who may ask, what can be answered from a cache, and errors that a browser is allowed to read.
import { FACE_MOST } from "./check.js";
export { Campus } from "./campus.js";

const FOREVER = "public, max-age=31536000, immutable", WORLD_KEEPS = 5000;      // ms
let world = null;      // {at, text}: the last answer of /api/world; every running copy of the worker has its own

function mayAsk(origin, list, own) {
    return origin === own || (list || "").split(",").some(o => (o = o.trim()) && (o.endsWith(":*") ? origin === o.slice(0, -2) || origin.startsWith(o.slice(0, -1)) && /^\d{1,5}$/.test(origin.slice(o.length - 1)) : origin === o));
}
const error = (status, words) => Response.json({ error: words }, { status, headers: { "Cache-Control": "no-store" } });

async function answer(request, env, ctx, path) {
    // One object for everybody, started near New York. The address goes along for the limits on how often somebody may join.
    const campus = () => {
        const headers = new Headers(request.headers); headers.set("X-From", request.headers.get("CF-Connecting-IP") || "local");
        return env.CAMPUS.get(env.CAMPUS.idFromName("morningside"), { locationHint: "enam" }).fetch(new Request("https://campus" + path, { method: request.method, headers, body: request.body }));
    };
    if (+request.headers.get("Content-Length") > FACE_MOST * 1.5 + 8192) return error(413, "That is too large.");
    if (path === "/api/world" && request.method === "GET") {
        if (!world || Date.now() - world.at > WORLD_KEEPS) { const r = await campus(); if (!r.ok) return r; world = { text: await r.text(), at: Date.now() }; }
        return new Response(world.text, { headers: { "Content-Type": "application/json", "Cache-Control": "public, max-age=5" } });
    }
    if (path.startsWith("/api/face/") && request.method === "GET") {
        // The name of a face is the hash of its bytes, so browsers keep it for good; Cloudflare only for an hour, so that a deleted one is soon gone there too.
        const key = "https://campus" + path; let r = await caches.default.match(key);
        if (!r) {
            r = await campus(); if (!r.ok) return r;
            const keep = new Response(r.clone().body, r); keep.headers.set("Cache-Control", "public, max-age=3600"); ctx.waitUntil(caches.default.put(key, keep));
        }
        r = new Response(r.body, r); r.headers.set("Cache-Control", FOREVER); return r;
    }
    if (path === "/api/ws") {
        if (request.headers.get("Upgrade")?.toLowerCase() !== "websocket") return error(426, "This address is for WebSockets.");
        if (!request.headers.get("Origin")) return error(403, "This page may not use the campus server.");
    }
    return campus();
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
        r = new Response(r.body, r); r.headers.set("X-Content-Type-Options", "nosniff"); r.headers.append("Vary", "Origin");
        if (origin) { r.headers.set("Access-Control-Allow-Origin", origin); r.headers.set("Access-Control-Expose-Headers", "Retry-After"); }
        return r;
    }
};
