// Whole heads (docs/OWNHEADS.md): what is taken, what is refused, and the way through the real server. The heads are made of numbers (web/ownhead/test/sample.mjs), nobody's.
import test, { after, before } from "node:test";
import assert from "node:assert/strict";
import { createHash } from "node:crypto";
import { deflateSync } from "node:zlib";
import { CORNERS, partsOf, readHead, writeHead } from "../../web/ownhead/file.js";
import { jpeg, sample, whole } from "../../web/ownhead/test/sample.mjs";
import { HEAD_MOST, checkHead, wholeJpeg } from "../src/head.js";
import { Server, faceFile } from "./help.mjs";

const all = sample({ noise: 24 }), good = Buffer.from(await writeHead(all, { body: 2 })), { parts } = partsOf(good), list = [...parts], b64 = b => Buffer.from(b).toString("base64");
const but = (name, f) => { const b = Buffer.from(parts.get(name)); return whole(...list.map(([k, p]) => [k, k === name ? f(b) || b : p])); }, without = name => whole(...list.filter(([k]) => k !== name)), zip = b => deflateSync(b), refused = (b, why) => assert.throws(() => checkHead(Buffer.from(b)), /not a head/, why);
const range = (n, m, at = 1.6) => ({ p: new Float32Array(n * 3).fill(0).map((_, i) => i % 3 === 2 ? at + i / n / 60 : 0), n: new Float32Array(n * 3).fill(1), uv: new Float32Array(n * 2), tri: new Uint16Array(m * 3).map((_, i) => i % n) }), grey = jpeg(8, 8, () => 9, { grey: true }), beard = async (ranges, more) => whole(...list.filter(([k]) => k !== "BEAR"), ["BEAR", partsOf(await writeHead({ BEAR: { ranges, colour: grey, cover: grey, ...more } }, { body: 2 })).parts.get("BEAR")]);

test("a head is taken whole, with all its parts or only those that must be there", async () => {
    assert.ok(good.length > 350 * 1024 && good.length < HEAD_MOST, String(good.length)); assert.equal(checkHead(good), 2); const must = ["MOVE", "COLR", "FOLD", "TONE"]; assert.equal(checkHead(whole(...list.filter(([k]) => must.includes(k)))), 0); for (const k of must) refused(without(k), "without " + k);
    assert.equal(checkHead(but("COLR", () => Buffer.from(jpeg(512, 512, () => [9, 9, 9])))), 0); checkHead(await beard([range(9, 5)])); checkHead(whole(...[...list].reverse()));
});
test("quickly", () => { const took = []; for (let i = 0; i < 30; i++) { const t = performance.now(); checkHead(good); took.push(performance.now() - t); } took.sort((a, b) => a - b); console.log(`a head of ${(good.length / 1024).toFixed(0)} KB is looked through in ${took[15].toFixed(1)} ms`); assert.ok(took[15] < 40, String(took[15])); });
test("nothing that is not understood gets in with it", () => {
    refused(Buffer.concat([good, Buffer.from([0])]), "a byte more"); refused(good.subarray(0, -1), "a byte less"); refused(whole(...list, ["NOTE", Buffer.from("anything")]), "an unknown part"); refused(whole(...list, ["TONE", parts.get("TONE")]), "twice");
    { const b = Buffer.concat([good.subarray(0, 8 + 12 * list.length), Buffer.alloc(9), good.subarray(8 + 12 * list.length)]); for (let i = 0; i < list.length; i++) b.writeUInt32LE(b.readUInt32LE(12 + 12 * i) + 9, 12 + 12 * i); refused(b, "a gap"); }
    refused(but("MOVE", b => Buffer.concat([b, Buffer.from("more")])), "behind the stream"); refused(but("COLR", b => Buffer.concat([b, Buffer.from("more")])), "behind the picture"); refused(but("COLR", b => Buffer.concat([b.subarray(0, 2), Buffer.from([0xff, 0xfe, 0x30, 0]), Buffer.alloc(0x2ffe), b.subarray(2)])), "much beside the picture"); checkHead(but("COLR", b => Buffer.concat([b.subarray(0, 2), Buffer.from([0xff, 0xe2, 0x0c, 0]), Buffer.alloc(0x0bfe), b.subarray(2)])));
    refused(but("TONE", b => { b[18] = 1; }), "a byte that must be 0"); refused(but("KIND", b => { b[7] = 1; }), "another"); refused(but("HAIR", b => { b[3] = 1; }), "a third"); for (let n = 0; n < good.length; n += 9973) refused(good.subarray(0, n), "cut off at " + n);
});
test("bombs and numbers without sense are refused", async () => {
    const t = performance.now(); refused(but("MOVE", () => zip(Buffer.alloc(3e8))), "a bomb"); refused(but("LIDS", () => zip(Buffer.alloc(3e8))), "a bomb in the lids"); { const z = zip(Buffer.alloc(3e8)); refused(but("HAIR", b => { const c = b.readUInt32LE(48), r = Buffer.concat([b.subarray(0, 60), z, b.subarray(60 + c)]); r.writeUInt32LE(z.length, 48); return r; }), "a bomb in the hair"); } assert.ok(performance.now() - t < 5000);
    const raw = f => { const v = new Int16Array(CORNERS * 3); f(v); return v; }, moved = async f => { const h = await writeHead({ MOVE: raw(f) }, { body: 2 }); return but("MOVE", () => Buffer.from(partsOf(h).parts.get("MOVE"))); };
    checkHead(await moved(v => v.fill(1600))); refused(await moved(v => { v[CORNERS * 3 - 1] = 1601; }), "a corner that is pulled out"); refused(await moved(v => { v[0] = -1601; }), "the other way"); refused(but("MOVE", () => zip(Buffer.alloc(CORNERS * 6 + 6))), "a corner more"); refused(but("MOVE", () => Buffer.alloc(300, 5)), "no zlib");
    refused(await beard([range(9, 5, 2.5)]), "far away"); refused(await beard([range(300, 5)]), "corners that nothing uses"); refused(await beard([range(9, 5)], { kind: 1 }), "a beard of a kind"); refused(await beard([range(9, 5)], { cover: jpeg(16, 16, () => 9, { grey: true }) }), "pictures of two sizes"); refused(await beard([range(9, 5)], { colour: jpeg(1032, 8, () => 9, { grey: true }), cover: jpeg(1032, 8, () => 9, { grey: true }) }), "a large one");
    for (const [why, at, x] of [["no step", 16, 0], ["a wrong step", 16, NaN], ["a long step", 16, 1], ["another place", 12, 1e30], ["no place", 4, NaN]]) refused(but("HAIR", b => { b.writeFloatLE(x, at); }), why); for (const [why, at, x] of [["corners", 24, 4e9], ["triangles", 28, 22001], ["other counts", 28, 21000], ["lengths", 48, 4e9]]) refused(but("HAIR", b => { b.writeUInt32LE(x, at); }), why);
    refused(but("TONE", b => { b.writeFloatLE(3, 20); }), "eyes far away"); refused(but("TONE", b => { b.writeFloatLE(NaN, 40); }), "eyes nowhere"); refused(but("KIND", b => { b[2] = 8; }), "body 8"); refused(but("KIND", b => { b[4] = 0; }), "no height");
});
test("pictures are gone through to their last byte", () => {
    const p = Buffer.from(parts.get("COLR")), frame = p.indexOf(Buffer.from([0xff, 0xc0])), scan = p.indexOf(Buffer.from([0xff, 0xda])), change = f => { const b = Buffer.from(p); return f(b) || b; }, no = (f, why) => assert.throws(() => wholeJpeg(change(f)), /not a head/, why); assert.deepEqual(wholeJpeg(p), [1024, 1024]);
    no(b => { b[frame + 1] = 0xc3; }, "another way of packing"); no(b => { b[frame + 1] = 0xc9; }, "arithmetic"); no(b => { b[frame + 4] = 12; }, "12 bits"); no(b => { b[frame + 9] = 4; }, "four colours"); no(b => { b[frame + 11] = 0x44; }, "colours of a sixteenth"); no(b => b.subarray(0, -2), "no end"); no(b => Buffer.concat([b.subarray(0, scan), b.subarray(frame, frame + 19), b.subarray(scan)]), "two frames"); no(b => Buffer.concat([b.subarray(0, frame), b.subarray(scan)]), "no frame"); no(b => Buffer.concat([b.subarray(0, scan), Buffer.from([0xff, 0xd9])]), "no picture in it");
    const again = p.subarray(scan, scan + 40).filter((x, i) => i < 14 || x !== 0xff); no(b => Buffer.concat([b.subarray(0, -2), ...Array(24).fill(again), b.subarray(-2)]), "drawn over and over"); wholeJpeg(change(b => Buffer.concat([b.subarray(0, -2), ...Array(23).fill(again), b.subarray(-2)]))); refused(but("COLR", () => Buffer.from(jpeg(256, 256, () => [1, 2, 3]))), "a small one"); refused(but("FOLD", () => Buffer.from(jpeg(520, 520, () => [1, 2, 3]))), "a wrong one");
});

const server = new Server({}), ask = (...a) => server.ask(...a); before(() => server.start()); after(async () => { await server.stop(); server.clean(); });
test("through the server: up, down, kept with other clothes, changed for an old face and back, gone with another body", async () => {
    const { token, person } = await server.join("Ada", { face: b64(good) }), id = person.id, hash = createHash("sha1").update(good).digest("hex").slice(0, 16), get = async h => { const r = await fetch(`${server.url}/api/face/${id}/${h}`); return r.ok ? Buffer.from(await r.arrayBuffer()) : r.status; }, put = async body => { const r = await ask("PUT", "/api/me", { token, body }); assert.equal(r.status, 200, r.text); return r.json.person.look.face; };
    assert.equal(person.look.face, hash); const came = await get(hash); assert.ok(came.equals(good)); assert.deepEqual((await readHead(came)).HAIR.ranges[0].tri, all.HAIR.ranges[0].tri); const watcher = await server.enter((await server.join("Watcher")).token);
    assert.equal(await put({ look: { body: 2, top: "ff0000" } }), hash); assert.ok((await get(hash)).equals(good)); const old = faceFile(), other = await put({ face: b64(old) }); assert.notEqual(other, hash); assert.equal(await get(hash), 404); assert.ok((await get(other)).equals(old)); assert.equal((await watcher.next(m => m.t === "look" && m.p.look.face === other)).p.id, id);
    assert.equal(await put({ face: b64(good) }), hash); assert.equal(await get(other), 404); assert.equal(await put({ look: { body: 3 } }), null); assert.equal(await get(hash), 404); await watcher.close();
});
test("through the server: what is refused", async () => {
    const send = face => ask("POST", "/api/join", { body: { name: "Bob", school: "cc", look: { body: 2 }, face: b64(face) } }), large = Buffer.concat([good, Buffer.alloc(HEAD_MOST + 1 - good.length)]);
    for (const [why, b] of [["another body", Object.assign(Buffer.from(good), { 5: 3 })], ["too large", large], ["an unknown part", whole(...list, ["NOTE", Buffer.from("x")])], ["a bomb", but("MOVE", () => zip(Buffer.alloc(1e8)))], ["behind the stream", but("MOVE", b => Buffer.concat([b, Buffer.from("more")]))], ["version 3", Object.assign(Buffer.from(good), { 4: 3 })], ["an old one that is too large", faceFile({ bytes: 161 * 1024 })]]) { const r = await send(b); assert.equal(r.status, 400, why); assert.match(r.json.error, /picture/); }
    assert.equal((await ask("POST", "/api/join", { body: "x".repeat(HEAD_MOST * 1.5 + 8200) })).status, 413); assert.equal((await send(good)).status, 201);
});
