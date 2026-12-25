// "Test this device": what is taken, what is refused, who may read it.
import test, { before, after } from "node:test";
import assert from "node:assert/strict";
import { ADMIN, Server } from "./help.mjs";

const server = new Server({ RESULTS: 4 }), ask = (...a) => server.ask(...a); before(() => server.start()); after(async () => { await server.stop(); server.clean(); });
const row = [17.1, 16.7, 18.2, 33.4], good = { v: 1, gpu: "ANGLE (Apple, ANGLE Metal Renderer: Apple M2, Unspecified Version)", screen: [1440, 900, 2], browser: "Safari 18 on macOS", tier: 1, drawn: [1360, 850], lines: 0.94, left: 0, places: { way: row, avery: row, low: row, lawn: row, broadway: row }, load: 21.4, mb: 88.2, kept: false, trial: [2100.5, 850, 41.2] };
const send = body => ask("POST", "/api/check", { body });

test("a result is kept with the day, without anything about who sent it, and only the administrator reads it", async () => {
    assert.equal((await send(good)).status, 201); assert.equal((await send({ ...good, trial: null, gpu: "x", load: 21.44444 })).status, 201);
    for (const token of [undefined, "wrong"]) assert.equal((await ask("GET", "/api/checks", { token })).status, 403);
    const r = await ask("GET", "/api/checks", { token: ADMIN }); assert.equal(r.status, 200); assert.equal(r.headers.get("cache-control"), "no-store"); assert.equal(r.json.checks.length, 2);
    const [second, first] = r.json.checks; assert.deepEqual(first, { id: 1, day: new Date().toISOString().slice(0, 10), ...good }); assert.equal(second.trial, null); assert.equal(second.load, 21.4);
    assert.ok(!/127\.0\.0\.1|local/.test(r.text));
});
test("anything else is refused", async () => {
    const without = { ...good }; delete without.kept;
    for (const bad of [{}, without, { ...good, name: "Ada" }, { ...good, v: 2 }, { ...good, gpu: "" }, { ...good, gpu: "x".repeat(161) }, { ...good, gpu: "a\nb" }, { ...good, gpu: 7 }, { ...good, browser: "Mozilla/5.0 (Macintosh)" }, { ...good, screen: [1440, 900] }, { ...good, screen: "900" }, { ...good, screen: [1440, 900, 1e9] }, { ...good, tier: 3 }, { ...good, tier: 1.5 }, { ...good, tier: "1" }, { ...good, lines: 2 }, { ...good, left: 8 },
        { ...good, places: { ...good.places, way: [1, 2, 3] } }, { ...good, places: { ...good.places, home: row } }, { ...good, places: { ...good.places, low: [1, 2, 3, null] } }, { ...good, places: null }, { ...good, load: -1 }, { ...good, mb: null }, { ...good, kept: 1 }, { ...good, trial: [1, 2] }, { ...good, trial: {} }]) { const r = await send(bad); assert.equal(r.status, 400, JSON.stringify(bad).slice(0, 200)); assert.ok(r.json.error); }
    assert.equal((await send({ ...good, gpu: "x".repeat(5000) })).status, 413); assert.equal((await send("[")).status, 400); assert.equal((await ask("GET", "/api/check")).status, 404);
    assert.equal((await ask("GET", "/api/checks", { token: ADMIN })).json.checks.length, 2);
});
test("the newest are kept, and nobody sends without end", async () => {
    for (let i = 0; i < 6; i++) assert.equal((await send({ ...good, load: i })).status, 201); assert.deepEqual((await ask("GET", "/api/checks", { token: ADMIN })).json.checks.map(c => c.load), [5, 4, 3, 2]);
    let last; for (let i = 0; i < 20 && last?.status !== 429; i++) last = await send(good); assert.equal(last.status, 429); assert.ok(+last.headers.get("retry-after") >= 1);
});
