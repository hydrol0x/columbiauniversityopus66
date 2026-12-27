// The big files beside the server: any page may read them, browsers keep them for good, and the server itself is not started for them. Once as static assets, once out of a key-value store.
import assert from "node:assert/strict";
import { test } from "node:test";
import { randomBytes } from "node:crypto";
import { ORIGIN, Server } from "./help.mjs";

const noise = randomBytes(300000), names = { "w-0123456789ab.bin": noise, "world-0123456789.json": JSON.stringify({ v: 1, filler: "x".repeat(5000) }), "vision-0123456789/vision_bundle.mjs": "export const a = 1;\n".repeat(300), "vision-0123456789/a.wasm": Buffer.concat([Buffer.from([0, 97, 115, 109, 1, 0, 0, 0]), Buffer.alloc(4000)]), "bodies-0123456789/a.webp": noise.subarray(0, 900) };
for (const kv of [false, true]) test(kv ? "big files out of the store" : "big files as assets", async t => {
    const server = new Server({}, { files: names, kv }); await server.start(); t.after(async () => { await server.stop(); server.clean(); }); const url = server.url + "/";
    for (const [name, type] of [["w-0123456789ab.bin", /octet-stream/], ["world-0123456789.json", /application\/json/], ["vision-0123456789/vision_bundle.mjs", /javascript/], ["vision-0123456789/a.wasm", /application\/wasm/], ["bodies-0123456789/a.webp", /image\/webp/]]) {
        const r = await fetch(url + name, { headers: { Origin: "https://anish.bio" } }), b = Buffer.from(await r.arrayBuffer()); assert.equal(r.status, 200, name); assert.ok(b.equals(Buffer.from(names[name])), name); assert.match(r.headers.get("content-type"), type, name);
        assert.equal(r.headers.get("cache-control"), "public, max-age=31536000, immutable"); assert.equal(r.headers.get("access-control-allow-origin"), "*"); assert.equal(r.headers.get("x-content-type-options"), "nosniff"); assert.equal(r.headers.get("cross-origin-resource-policy"), "cross-origin");
    }
    const gone = await fetch(url + "w-ffffffffffff.bin", { headers: { Origin: ORIGIN } }); assert.equal(gone.status, 404); assert.equal(gone.headers.get("access-control-allow-origin"), "*", "the page may read that it is gone"); assert.doesNotMatch(gone.headers.get("cache-control") || "", /immutable/);
    assert.equal((await fetch(url + "_headers")).status, 404); assert.equal((await fetch(url + "wrangler.toml")).status, 404); assert.equal((await fetch(url + "api/world", { headers: { Origin: ORIGIN } })).status, 200);
    if (kv) { const r = await fetch(url + "w-0123456789ab.bin?from=1000&size=5000"), b = Buffer.from(await r.arrayBuffer()); assert.ok(b.equals(noise.subarray(1000, 6000)), "a stretch of a file"); assert.equal((await fetch(url + "w-0123456789ab.bin?from=299999&size=2")).status, 416); }
});
