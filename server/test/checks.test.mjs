// "Test this device": what is taken, what is refused, who may read it.
import test, { before, after } from "node:test";
import assert from "node:assert/strict";
import { ADMIN, Server } from "./help.mjs";

const server = new Server({ RESULTS: 4 }), ask = (...a) => server.ask(...a); before(() => server.start()); after(async () => { await server.stop(); server.clean(); });
const row = [17.1, 16.7, 18.2, 33.4], good = { v: 1, gpu: "ANGLE (Apple, ANGLE Metal Renderer: Apple M2, Unspecified Version)", screen: [1440, 900, 2], browser: "Safari 18 on macOS", tier: 1, drawn: [1360, 850], lines: 0.94, left: 0, places: { way: row, avery: row, low: row, lawn: row, broadway: row }, load: 21.4, mb: 88.2, kept: false, trial: [2100.5, 850, 41.2] };
// what pages say since 27 December: beside the times what the page and the card worked at each place, how much was drawn, and the same with nothing left out
const wide = [...row, 13.2, null, .94, 1, 30, 612, 2140], all = [33.4, 34.1, 27.3, 9.2, 640, 2300], more = { ...good, v: 2, places: { way: wide, avery: wide, low: wide, lawn: wide, broadway: [...row, 13.2, 8.1, 1, 0, 60, 612, 2140] }, full: { avery: all, low: all, lawn: [33.4, 34.1, 27.3, null, 640, 2300], broadway: all }, few: ["low", 33.4] };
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
const fault = { v: 1, gpu: "ANGLE (NVIDIA, NVIDIA GeForce RTX 3060 (0x00002504) Direct3D11 vs_5_0 ps_5_0, D3D11)", browser: "Edge 143 on Windows", faults: [{ words: "context lost", stage: "programs", tier: 2, share: 1, took: 48.3 }, { words: "Aborted(). Build with -sASSERTIONS for more info.", stage: "world", tier: 1, share: 0.75, took: 21 }] };
test("the longer result is taken as well, and nothing beside it", async () => {
    const heads = { heads0: row, heads8: row, heads20: row }, withHeads = h => ({ ...more, places: { ...more.places, ...h } }); for (const ok of [more, { ...more, few: null }, withHeads(heads)]) { assert.equal((await send(ok)).status, 201); const { id, day, ...kept } = (await ask("GET", "/api/checks", { token: ADMIN })).json.checks[0]; assert.deepEqual(kept, ok); assert.ok(id && day); }
    const at = (k, v) => ({ ...more, places: { ...more.places, low: wide.map((x, i) => i === k ? v : x) } }), of = (k, v) => ({ ...more, full: { ...more.full, low: all.map((x, i) => i === k ? v : x) } }), { few, ...none } = more;
    for (const bad of [withHeads({ heads0: row }), withHeads({ ...heads, heads8: wide }), withHeads({ ...heads, heads9: row }), { ...good, places: { ...good.places, ...heads } }, none, { ...good, v: 2 }, { ...more, v: 1 }, { ...more, v: 3 }, { ...good, full: more.full, few }, { ...more, name: "Ada" }, { ...more, places: good.places }, at(4, null), at(5, "9"), at(6, 1.2), at(7, 7), at(8, 0), at(9, 1.5), at(10, -1), of(0, null), of(3, -1), of(4, 2.5), { ...more, full: { ...more.full, way: all } }, { ...more, full: null }, { ...more, few: ["home", 3] }, { ...more, few: ["way", 3] }, { ...more, few: ["low", null] }, { ...more, few: [["low"], 3] }, { ...more, few: ["low"] }]) assert.equal((await send(bad)).status, 400, JSON.stringify(bad).slice(-300));
    assert.ok(JSON.stringify({ ...more, gpu: "x".repeat(160) }).length < 2048);
});
test("what went wrong is taken the same way, kept beside the results, and nothing else gets in with it", async () => {
    assert.equal((await send(fault)).status, 201); assert.equal((await ask("GET", "/api/checks", { token: "wrong" })).status, 403); const r = await ask("GET", "/api/checks", { token: ADMIN }); assert.deepEqual(r.json.faults, [{ id: 1, day: new Date().toISOString().slice(0, 10), ...fault }]);
    const one = f => ({ ...fault, faults: [{ ...fault.faults[0], ...f }] });
    for (const bad of [{ ...fault, name: "Ada" }, { ...fault, v: 2 }, { ...fault, faults: [] }, { ...fault, faults: Array(4).fill(fault.faults[0]) }, { ...fault, faults: {} }, { ...fault, faults: [null] }, { ...fault, browser: "Mozilla/5.0 (Windows NT 10.0)" }, { ...fault, gpu: "" }, { ...fault, gpu: "a\nb" }, one({ name: "Ada" }), one({ words: "" }), one({ words: "x".repeat(201) }), one({ words: "\u00e9" }), one({ words: 7 }), one({ stage: "home" }), one({ tier: 3 }), one({ tier: "1" }), one({ share: 0 }), one({ took: -1 }), one({ took: null })]) { const r = await send(bad); assert.equal(r.status, 400, JSON.stringify(bad).slice(0, 200)); assert.ok(r.json.error); }
    assert.equal((await ask("GET", "/api/checks", { token: ADMIN })).json.faults.length, 1);
});
test("the newest are kept, and nobody sends without end", async () => {
    for (let i = 0; i < 6; i++) assert.equal((await send({ ...good, load: i })).status, 201); assert.deepEqual((await ask("GET", "/api/checks", { token: ADMIN })).json.checks.map(c => c.load), [5, 4, 3, 2]);
    for (let i = 0; i < 6; i++) assert.equal((await send({ ...fault, faults: [{ ...fault.faults[0], took: i }] })).status, 201); { const { checks, faults } = (await ask("GET", "/api/checks", { token: ADMIN })).json; assert.deepEqual(faults.map(f => f.faults[0].took), [5, 4, 3, 2]); assert.deepEqual(checks.map(c => c.load), [5, 4, 3, 2], "many of the one do not push out the other"); }
    let last; for (let i = 0; i < 20 && last?.status !== 429; i++) last = await send(good); assert.equal(last.status, 429); assert.ok(+last.headers.get("retry-after") >= 1);
});
