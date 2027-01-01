// "wrangler dev" without wrangler, with the same words behind it: node serve.mjs dev --ip 127.0.0.1 --port 8787 --persist-to DIR --assets DIR --var NAME:VALUE [-c wrangler.kv.toml]. `kv key put NAME --path FILE --persist-to DIR` puts a file into its store.
import { createServer } from "node:http";
import { copyFileSync, existsSync, mkdirSync, readFileSync, statSync } from "node:fs";
import { join } from "node:path";
import { fileURLToPath } from "node:url";
import { Holder, cache, varsOf } from "./cloud.mjs";
import { answer } from "./wire.mjs";

const a = process.argv.slice(2), opt = k => { const i = a.indexOf(k); return i < 0 ? undefined : a[i + 1]; }, HOME = fileURLToPath(new URL("../..", import.meta.url)), dir = opt("--persist-to") || join(HOME, ".stand"), store = join(dir, "kv"), flat = n => encodeURIComponent(n);
mkdirSync(store, { recursive: true });
if (a[0] === "kv") { copyFileSync(opt("--path"), join(store, flat(a[3]))); process.exit(0); }

const config = opt("-c") || opt("--config") || "wrangler.toml", env = varsOf(join(HOME, config)); a.forEach((w, i) => { if (w === "--var") { const v = a[i + 1], k = v.indexOf(":"); env[v.slice(0, k)] = v.slice(k + 1); } });
globalThis.caches = cache(); const { default: worker, Campus } = await import("../../src/index.js"), one = new Holder(Campus, env, { path: join(dir, "campus.sqlite") });
env.CAMPUS = { idFromName: n => n, get: () => ({ fetch: r => one.call("fetch", r) }) };
if (config.includes("kv")) env.WORLD = { async get(name, { type }) { const p = join(store, flat(name)); if (!existsSync(p)) return null; const b = readFileSync(p); return type === "arrayBuffer" ? new Uint8Array(b).buffer : new Response(b).body; } };
const assets = opt("--assets"), TYPES = { js: "text/javascript; charset=utf-8", mjs: "text/javascript; charset=utf-8", json: "application/json", wasm: "application/wasm", webp: "image/webp" }, more = assets && existsSync(join(assets, "_headers")) ? readFileSync(join(assets, "_headers"), "utf8").split("\n").filter(l => /^\s+\S+:/.test(l)).map(l => l.trim().split(/:\s*(.*)/)).map(([k, v]) => [k, v]) : [];

// What is left unread flows away: an answer that comes before the whole question has arrived is to reach the one who asks
const body = req => new ReadableStream({ start(c) { req.on("data", d => { if (req.gone) return; c.enqueue(new Uint8Array(d)); if (c.desiredSize <= 0) req.pause(); }); req.on("end", () => { if (!req.gone) c.close(); }); req.on("error", e => { if (!req.gone) c.error(e); }); req.pause(); }, pull() { req.resume(); }, cancel() { req.gone = true; req.resume(); } });
function asked(req) {
    const headers = new Headers(); for (let i = 0; i < req.rawHeaders.length; i += 2) if (!/^(connection|keep-alive|transfer-encoding)$/i.test(req.rawHeaders[i])) headers.append(req.rawHeaders[i], req.rawHeaders[i + 1]); if (!headers.has("CF-Connecting-IP")) headers.set("CF-Connecting-IP", "127.0.0.1");
    return new Request(`http://${req.headers.host}${req.url}`, { method: req.method, headers, ...req.method === "GET" || req.method === "HEAD" ? {} : { body: body(req) } });
}
const ctx = { waitUntil(p) { Promise.resolve(p).catch(e => console.error(e)); } };
const server = createServer(async (req, res) => {
    try {
        const name = decodeURIComponent(new URL(req.url, "http://x").pathname.slice(1)), p = assets && name && !name.startsWith("_") && !name.includes("..") ? join(assets, name) : null;
        if (p && existsSync(p) && statSync(p).isFile()) { res.writeHead(200, { "Content-Type": TYPES[name.split(".").pop()] || "application/octet-stream", ...Object.fromEntries(more) }); return res.end(readFileSync(p)); }
        const r = await worker.fetch(asked(req), env, ctx); res.writeHead(r.status, Object.fromEntries(r.headers)); res.end(r.body ? Buffer.from(await r.arrayBuffer()) : undefined); req.gone = true; req.resume();
    } catch (e) { console.error(e); if (!res.headersSent) res.writeHead(500); res.end(); }
});
server.on("upgrade", async (req, line, head) => {
    line.on("error", () => { }); const r = await worker.fetch(asked(req), env, ctx); if (r.status !== 101) { line.end(`HTTP/1.1 ${r.status} No\r\nContent-Length: 0\r\nConnection: close\r\n\r\n`); return; }
    const ws = r.webSocket, w = answer(req, line, head); ws.out = m => w.send(m); ws.shut = (code, why) => { w.close(code ?? 1000, why ?? ""); }; w.on("message", (d, binary) => one.call("webSocketMessage", ws, binary ? new Uint8Array(d).buffer : d.toString())); w.on("close", (code, why) => one.gone(ws, code, why));
});
server.on("error", e => { console.error(e.message); process.exit(1); }); server.listen(+opt("--port") || 8787, opt("--ip") || "127.0.0.1", () => console.log("ready"));
