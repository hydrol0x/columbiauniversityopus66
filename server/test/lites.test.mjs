// Light copies of whole heads (docs/OWNHEADS.md, "The light head"): what is taken, what is refused, and that one comes, changes and goes together with its head. The heads are made of numbers, nobody's.
import test, { after, before } from "node:test";
import assert from "node:assert/strict";
import { createHash } from "node:crypto";
import { partsOf, writeHead } from "../../web/ownhead/file.js";
import { hairs as hair, jpeg, moves, range, sample, whole, words, zip } from "../../web/ownhead/test/sample.mjs";
import { LITE_MOST, checkHead, checkLite } from "../src/head.js";
import { Server, faceFile } from "./help.mjs";
import { registerHooks } from "node:module";
registerHooks({ load(url, context, next) { return next(url, url.endsWith(".json") ? { ...context, importAttributes: { type: "json" } } : context); } }); const { liteOf } = await import("../src/check.js");

const N = 3485, b64 = b => Buffer.from(b).toString("base64"), name = b => createHash("sha1").update(b).digest("hex").slice(0, 16);
const parts = seed => sample({ side: 512, seed }), good = Buffer.from(await writeHead(parts(1), { body: 2 })), second = Buffer.from(await writeHead(parts(2), { body: 2 })), of = partsOf(good).parts;
const picture = s => Buffer.from(jpeg(s, s, () => [150, 110, 90])), list = [["MOV1", moves()], ["LEAN", zip(Array(30).fill(7))], ["TONE", of.get("TONE")], ["KIND", of.get("KIND")], ["HUNG", zip(Array(576).fill(9))], ["HAIR", hair()], ["BEAR", hair()], ["COLR", picture(256)]];
const lite = whole(...list), but = (n, b) => whole(...list.map(([k, p]) => [k, k === n ? b : p])), without = n => whole(...list.filter(([k]) => k !== n)), refused = (b, why) => assert.throws(() => checkLite(Buffer.from(b)), /not a head/, why);

test("a light copy is taken, with all its parts or only those that must be there", () => {
    assert.ok(lite.length < LITE_MOST); assert.ok(checkLite(lite).equals(lite), "nothing to leave out: the same file"); for (const k of ["LEAN", "HUNG", "HAIR", "BEAR", "KIND"]) checkLite(without(k)); for (const k of ["MOV1", "TONE", "COLR"]) refused(without(k), "without " + k);
    checkLite(but("MOV1", moves((k, c) => (k + c) % 2 ? 534 : -534))); checkLite(but("COLR", picture(64))); assert.ok(checkLite(whole(...list, ["NOTE", Buffer.from("anything")], ["MOVE", of.get("MOVE")])).equals(lite), "what does not belong into it is left out");
});
test("a head is no light copy, and the other way round", () => { refused(good, "a whole head"); assert.throws(() => checkHead(lite), /not a head/); });
test("numbers without sense are refused", () => {
    refused(but("MOV1", moves(k => k === 9 ? 535 : 0)), "a corner that is pulled out"); refused(but("MOV1", zip(Buffer.alloc(N * 6 - 6))), "a corner less"); refused(but("MOV1", zip(Buffer.alloc(3e7))), "a bomb"); refused(but("MOV1", Buffer.concat([moves(), Buffer.from("x")])), "behind the stream"); refused(but("LEAN", zip(Array(31).fill(7))), "a piece of a slope"); refused(but("LEAN", zip(Buffer.alloc(39800, 1))), "more slopes than corners"); refused(but("HUNG", zip(Array(575).fill(1))), "shade");
    refused(but("COLR", picture(512)), "a large picture"); refused(but("COLR", Buffer.concat([picture(256), Buffer.from("x")])), "behind the picture"); refused(Object.assign(Buffer.from(lite), { 5: 8 }), "body 8"); refused(lite.subarray(0, -1), "a byte less"); refused(whole(...list.slice(0, -1), ["THIN", Buffer.alloc(LITE_MOST)], list.at(-1)), "too large");
    for (const b of [lite, but("COLR", Buffer.from(jpeg(256, 256, (x, y) => [x * y % 251, x * 7 % 251, y * 5 % 251], { quality: 90 })))]) if (b.length <= LITE_MOST) { const o = checkLite(b); assert.ok(o.length <= LITE_MOST && checkLite(o).equals(o), "what goes on is taken again"); }
    for (const [why, b] of [["far away", hair([...range(6, [700, 0, 0]), ...range()])], ["a corner that there is not", hair([...range(6, [0, 0, 0], 6), ...range()])], ["one range", hair(range())], ["something behind", hair([...range(), ...range(), 0])], ["counts without end", hair([...words(4e9, 4e9)])], ["corners and no triangles", hair([...words(5, 0), ...Array(95).fill(0), ...range()])], ["another size", hair(undefined, { size: 9 })], ["a size without end", hair(undefined, { size: 4e9 })], ["guides", hair(undefined, { form: 2 })], ["a flag that is not known", hair(undefined, { flags: 8 })], ["a kind", hair(undefined, { kind: 5 })], ["a byte behind", hair(undefined, { behind: [1] })]]) refused(but("HAIR", b), why);
    refused(whole(...list, ["GLAS", hair()]), "glasses of hair"); for (let n = 0; n < lite.length; n += 97) refused(lite.subarray(0, n), "cut off at " + n);
});
test("a wrong one keeps nobody out, and none goes with an old face", () => {
    const face = { data: new Uint8Array(good).buffer }; assert.equal(liteOf(b64(lite), face).hash, name(lite)); for (const bad of [undefined, null, 5, {}, "", "no base64!", b64(good), b64(lite.subarray(0, 900)), "A".repeat(1e5)]) assert.equal(liteOf(bad, face), null); assert.equal(liteOf(b64(lite), null), null); assert.equal(liteOf(b64(lite), { data: new Uint8Array(faceFile()).buffer }), null);
});

const server = new Server({ ADMIN_KEY: "only-for-these-light-tests" }), ask = (...a) => server.ask(...a); before(() => server.start()); after(async () => { await server.stop(); server.clean(); });
const get = async (kind, id, h) => { const r = await fetch(`${server.url}/api/${kind}/${id}/${h}`); return r.ok ? Buffer.from(await r.arrayBuffer()) : r.status; }, other = without("HUNG"), join = body => ask("POST", "/api/join", { body: { name: "Ada", school: "cc", look: { body: 2 }, ...body } }), put = async (token, body) => { const r = await ask("PUT", "/api/me", { token, body }); assert.equal(r.status, 200, r.text); return r.json.person.look; };
test("through the server: it comes with the head, is told to all, and is gone at once whenever the head goes or changes", async () => {
    const r = await join({ face: b64(good), lite: b64(lite) }); assert.equal(r.status, 201, r.text); const { token, person: { id, look } } = r.json, h = name(lite), watcher = await server.enter((await server.join("Watcher")).token); assert.equal(look.face, name(good)); assert.equal(look.lite, h);
    assert.equal(watcher.hi.people.find(p => p.id === id).look.lite, h); assert.ok((await get("lite", id, h)).equals(lite)); assert.ok((await get("face", id, look.face)).equals(good)); for (const [k, x] of [["lite", look.face], ["face", h], ["lite", "0".repeat(16)]]) assert.equal(await get(k, id, x), 404); assert.equal(await get("lite", id + 1, h), 404, "somebody else's number");
    assert.deepEqual([(await put(token, { look: { body: 3, top: "ff0000" } })).lite, (await put(token, { name: "Ida" })).lite], [h, h], "other clothes, another name"); assert.ok((await get("lite", id, h)).equals(lite)); assert.equal((await put(token, { look: { body: 3, lite: "f".repeat(16) } })).lite, h, "only the server says which"); 
    { const l = await put(token, { face: b64(good), lite: b64(other) }); assert.equal(l.lite, name(other)); assert.equal(await get("lite", id, h), 404, "the same head with another light copy"); assert.ok((await get("face", id, l.face)).equals(good)); assert.equal((await watcher.next(m => m.t === "look" && m.p.look.lite === name(other))).p.id, id); }
    { const l = await put(token, { face: b64(second) }); assert.equal(l.face, name(second)); assert.ok(!("lite" in l), "a new head without one: that of the old head goes"); assert.equal(await get("lite", id, name(other)), 404); }
    await put(token, { face: b64(second), lite: b64(lite) }); assert.ok((await get("lite", id, h)).equals(lite)); assert.ok(!("lite" in await put(token, { face: null }))); assert.equal(await get("lite", id, h), 404, "the face taken off");
    await put(token, { face: b64(good), lite: b64(lite) }); assert.ok((await get("lite", id, h)).equals(lite)); assert.ok(!("lite" in await put(token, { face: b64(faceFile({ body: 3 })), lite: b64(lite) })), "an old face has none"); assert.equal(await get("lite", id, h), 404); await watcher.close();
});
test("through the server: deleted with the character, by themselves and by the owner", async () => {
    assert.equal((await ask("GET", "/api/world")).json.lite, 1); for (const by of ["themselves", "the owner"]) {
        const { token, person: { id, look } } = (await join({ face: b64(good), lite: b64(lite) })).json; assert.ok((await get("lite", id, look.lite)).equals(lite)); assert.ok((await get("face", id, look.face)).equals(good)); /* both lie in the cache now */ for (const [k, h] of [["lite", look.lite], ["face", look.face]]) assert.equal(await get(k, "000" + id, h), 404, "one spelling only");
        const r = by === "themselves" ? await ask("DELETE", "/api/me", { token }) : await ask("DELETE", "/api/person/" + id, { token: "only-for-these-light-tests" }); assert.equal(r.status, 200, r.text); assert.equal(await get("lite", id, look.lite), 404, by); assert.equal(await get("face", id, look.face), 404, by);
    }
});
test("through the server: a wrong one is left out and its owner comes in; without one all is as before", async () => {
    for (const x of [b64(good), "no", 7, undefined]) { const r = await join({ face: b64(good), lite: x }); assert.equal(r.status, 201, r.text); assert.ok(!("lite" in r.json.person.look)); assert.equal(r.json.person.look.face, name(good)); } const r = await join({ lite: b64(lite) }); assert.equal(r.status, 201); assert.ok(!("lite" in r.json.person.look), "none without a head");
});
