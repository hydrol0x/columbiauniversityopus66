// Hands and things (docs/ONLINE.md): seats that only one can have, door buttons, the high five, what the hands do, and pages of before beside new ones.
import test, { after, before } from "node:test"; import assert from "node:assert/strict";
import { Server, pause } from "./help.mjs"; import { codeOf, placeOf, PERSON, PLATE, SEAT } from "../src/use.js"; import { PLATES } from "../src/things.js";
const server = new Server({}); before(() => server.start()); after(async () => { await server.stop(); server.clean(); });
const NEW = { hello: { use: 1, find: true } }; let n = 0;
async function visitor(at, how = NEW) { const { token, person } = await server.join("Guest " + String.fromCharCode(65 + n / 26 | 0, 65 + n++ % 26)); const c = await server.enter(token, how); c.id = person.id; c.token = token; if (at) { c.move({ x: at[0], y: at[1], z: at[2] }); await pause(30); } return c; }
const code = p => codeOf(...p), bench = [10, -50, 41.9], here = [10.5, -50.5, 41.4];

test("a place survives being written down", () => { for (const p of [[-699.9, 899.9, 40.123], [0, 0, 0], [12.345, -67.89, 299]]) { const q = placeOf(...codeOf(...p)); p.forEach((v, i) => assert.ok(Math.abs(v - q[i]) < .014)); } });
test("one seat, two who want it in the same moment", async () => {
    const a = await visitor(here), b = await visitor(here), c = await visitor(here); const [q, r] = [code(bench), code([10.3, -50, 41.9])]; a.use(SEAT, 1, ...q); b.use(SEAT, 1, ...r);
    const won = await c.nextUse(u => u.kind === SEAT && u.state === 1), first = won.who === a.id ? a : b, other = first === a ? b : a; assert.equal(won.who, first.id);
    const no = await other.nextUse(u => u.kind === SEAT && u.who === first.id && u.a === (other === a ? q : r)[0]); assert.equal(no.state, 1); await pause(100); assert.ok(!c.uses.flat().some(u => u.who === other.id), "nobody else hears of the one who came second");
    other.use(SEAT, 1, ...code([11.2, -50, 41.9])); await c.nextUse(u => u.who === other.id && u.state === 1);      // beside them is room
    const late = await visitor(here); await late.nextUse(u => u.kind === SEAT && u.who === first.id); first.use(SEAT, 0, 0); await c.nextUse(u => u.who === first.id && u.state === 0); late.use(SEAT, 1, ...q); await c.nextUse(u => u.who === late.id && u.state === 1);
    await late.close(); await c.nextUse(u => u.who === late.id && u.state === 0); for (const v of [a, b, c]) await v.close();
});
test("a seat far away is refused, and one that somebody walked away from is free", async () => {
    const a = await visitor([60, 60, 41]), b = await visitor(here); a.use(SEAT, 1, ...code(bench)); assert.equal((await a.nextUse(u => u.kind === SEAT)).who, 0); a.move({ x: 10.4, y: -50.6, z: 41.4 }); await pause(30); a.use(SEAT, 1, ...code(bench)); await b.nextUse(u => u.who === a.id && u.state === 1);
    a.move({ x: 10, y: -50, z: 41.9, state: 16 }); await pause(4200); a.move({ x: 11, y: -51, z: 41.4 }); await b.nextUse(u => u.who === a.id && u.state === 0); await a.close(); await b.close();
});
test("a slow device takes long to sit down: the seat stays theirs, and is given back when they leave", async () => {
    const a = await visitor(here), b = await visitor(here); a.use(SEAT, 1, ...code(bench)); await b.nextUse(u => u.who === a.id && u.state === 1); await pause(4300); a.move({ x: 10, y: -50.1, z: 41.4 }); await pause(300); b.use(SEAT, 1, ...code(bench)); const no = await b.nextUse(u => u.kind === SEAT && u.who === a.id); assert.equal(no.state, 1, "still taken");
    await a.close(); await b.nextUse(u => u.who === a.id && u.state === 0); b.uses = []; b.use(SEAT, 1, ...code(bench)); const c = await visitor(here); await c.nextUse(u => u.who === b.id && u.state === 1); b.move({ x: 14, y: -50, z: 41.4 }); await c.nextUse(u => u.who === b.id && u.state === 0); await b.close(); await c.close();      // who walks off without a word has it no longer
});
test("pages of before: they hear nothing new, stay, and their seats count", async () => {
    const old = await visitor(null, {}), a = await visitor(here); assert.equal(old.hi.use, 1); old.move({ x: 10, y: -50, z: 41.9, state: 16 }); await pause(50); a.use(SEAT, 1, ...code([10.2, -50, 41.9])); assert.equal((await a.nextUse(u => u.kind === SEAT)).who, old.id);
    a.hands(1); a.hands(0); a.use(PERSON, 1, old.id); a.send({ t: "find", on: false }); await pause(200); assert.equal(old.uses.length, 0); assert.ok(!old.all.some(m => m.t === "find")); assert.equal(old.closed, null); assert.ok(old.moves.length); await a.close(); await old.close();
});
test("what the hands do reaches the others and who comes later", async () => {
    const a = await visitor(here), b = await visitor(here); a.hands(1); assert.equal((await b.nextUse(u => u.id === a.id)).hands, 1); await pause(400); const c = await visitor(here), h = await c.nextUse(u => u.id === a.id); assert.equal(h.hands, 1); assert.ok(h.age >= 3 && h.age < 30); a.hands(0); assert.equal((await b.nextUse(u => u.id === a.id)).hands, 0); await pause(100); assert.ok(!a.uses.flat().some(u => u.id === a.id), "nobody is told of their own");
    for (let k = 0; k < 25; k++) a.send(new Uint8Array([3, 1, 1])), await pause(70); assert.equal((await a.gone())?.code, 1008); await b.close(); await c.close();      // nonsense is shown out like any other
});
test("a high five needs both", async () => {
    const a = await visitor(here), b = await visitor([11, -50.5, 41.4]), c = await visitor([40, 40, 41]); a.use(PERSON, 1, b.id); assert.equal((await b.nextUse(u => u.kind === PERSON)).who, a.id); await pause(60); assert.equal(c.uses.length, 0); b.use(PERSON, 1, a.id);
    for (const v of [a, b, c]) { const m = await v.nextUse(u => u.kind === PERSON && u.state === 2); assert.equal(m.who, b.id); assert.equal(m.a + m.b * 65536, a.id); }
    c.use(PERSON, 1, a.id); a.use(PERSON, 1, c.id); a.use(PERSON, 1, 999999); a.use(PERSON, 1, a.id); await pause(150); assert.equal(a.uses.length + c.uses.length, 0, "not over the whole campus"); a.use(PERSON, 1, b.id); await b.nextUse(u => u.state === 1); a.use(PERSON, 0, 0); await pause(30); b.use(PERSON, 1, a.id); await a.nextUse(u => u.state === 1); assert.ok(![...a.uses, ...b.uses].flat().some(u => u.state === 2), "who has taken the hand down does not get one"); for (const v of [a, b, c]) await v.close();
});
test("door buttons: only those there are, only from near, not without end", { skip: !PLATES.length }, async () => {
    const [x, y, z] = PLATES[0], a = await visitor([x + 1, y, z - 1]), b = await visitor([x + 1, y, z - 1]); a.use(PLATE, 1, ...code([x, y, z])); assert.equal((await b.nextUse(u => u.kind === PLATE)).who, a.id); await a.nextUse(u => u.kind === PLATE); a.use(PLATE, 1, ...code([x + .5, y, z])); a.use(PLATE, 1, ...code(PLATES[1])); await pause(150); assert.equal(b.uses.length, 0);
    const c = await visitor([x, y, z]), u = await c.nextUse(u => u.kind === PLATE); assert.ok(u.age >= 1 && u.age < 60); for (let k = 0; k < 9; k++) a.use(PLATE, 1, ...code([x, y, z])); await pause(200); assert.ok(b.uses.length >= 1 && b.uses.length <= 4, `${b.uses.length} of nine`); await pause(9900); const d = await visitor(here); await pause(100); assert.equal(d.uses.length, 0, "it has fallen shut"); for (const v of [a, b, c, d]) await v.close();
});
test("what is held goes on, and a window taken over lets the hands sink", async () => {
    const a = await visitor(here), b = await visitor(here); a.hands(2); await b.nextUse(u => u.id === a.id); await pause(150); a.hands(2); await pause(150); assert.equal(b.uses.length, 0); const again = await server.enter(a.token, NEW); assert.equal((await b.nextUse(u => u.id === a.id)).hands, 0); for (let k = 0; k < 40; k++) { again.send({ t: "find", on: k % 2 > 0 }); await pause(70); } assert.ok(b.all.filter(m => m.t === "find").length < 20); await again.close(); await b.close();
});
test("who may be found", async () => {
    const a = await visitor(here), b = await visitor(here, { hello: { use: 1, find: false } }), c = await visitor(here, {}); assert.equal(b.hi.people.find(p => p.id === a.id).find, true); const d = await visitor(here); assert.equal(d.hi.people.find(p => p.id === b.id).find, undefined); assert.equal(d.hi.people.find(p => p.id === c.id).find, undefined, "who has had no switch is not shown");
    a.send({ t: "find", on: false }); await b.next(m => m.t === "find" && m.id === a.id && m.on === false); a.send({ t: "find", on: true }); await b.next(m => m.t === "find" && m.id === a.id && m.on === true); await a.close(); const out = await b.next(m => m.t === "out" && m.p.id === a.id); assert.equal(out.p.find, undefined); for (const v of [b, c, d]) await v.close();
});
