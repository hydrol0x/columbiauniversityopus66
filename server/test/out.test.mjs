// What flies or rolls beside its owner (docs/ONLINE.md, "What is out"): who hears of it, how often, and when it goes.
import test, { after, before } from "node:test"; import assert from "node:assert/strict";
import { Server, pause } from "./help.mjs";
const server = new Server({}); before(() => server.start()); after(async () => { await server.stop(); server.clean(); });
const KNOWS = { hello: { use: 1, out: 1 } }; let n = 0;
async function visitor(at, how = KNOWS) { const { token, person } = await server.join("Flyer " + String.fromCharCode(65 + n++)); const c = await server.enter(token, how); c.id = person.id; c.token = token; c.outs = []; c.move({ x: at[0], y: at[1], z: 41 }); await pause(150); return c; }
const drone = { kind: 1, state: 7, speed: 42, yaw: 50000, pitch: -3000, roll: 1200, x: 5, y: -60, z: 70.5 };

test("those near by see it, with everything it says; not oneself, not who is far away, not a page of packet 1", async () => {
    const a = await visitor([0, -60]), b = await visitor([20, -60]), far = await visitor([0, 400]), old = await visitor([20, -61], { hello: { use: 1 } }); assert.equal(a.hi.out, 1);
    a.out(drone); await pause(300); assert.equal(b.outs.length, 1); assert.deepEqual(b.outs[0], { id: a.id, ...drone }); assert.equal(a.outs.length + far.outs.length + old.outs.length, 0);
    a.out({ kind: 0 }); await pause(150); assert.equal(b.outs.at(-1).kind, 0); a.out(drone); await pause(250); await a.close(); await pause(200); assert.equal(b.outs.at(-1).kind, 0, "it goes with its owner"); assert.equal(old.closed, null); for (const v of [b, far, old]) await v.close();
});
test("ten a second beside walking are no flood; far more are dropped, then shown out", async () => {
    const a = await visitor([0, -60]), b = await visitor([20, -60]); for (let k = 0; k < 40; k++) { a.out({ ...drone, x: k }); a.move({ x: k / 10, y: -60, z: 41 }); await pause(100); }
    assert.equal(a.closed, null); assert.ok(b.outs.length >= 30 && b.outs.length <= 41, `${b.outs.length} of 40`); assert.equal(b.outs.at(-1).x, 39, "the last one came"); for (let k = 0; k < 200; k++) a.out(drone); assert.equal((await a.gone())?.code, 1008); await b.close();
});
test("a kind that nobody knows yet passes, nonsense and what is too far from its owner does not", async () => {
    const a = await visitor([0, -60]), b = await visitor([20, -60]); a.out({ ...drone, kind: 15 }); await pause(250); assert.equal(b.outs.at(-1)?.kind, 15); b.outs = [];
    a.out({ ...drone, kind: 16 }); a.out({ ...drone, x: NaN }); a.out({ ...drone, y: 300 }); await pause(300); assert.equal(b.outs.length, 0); a.hands(0x31); assert.equal((await b.nextUse(u => u.id === a.id && u.hands >> 4 === 3)).hands, 0x31, "what is in the hand is passed on"); a.hands(11); assert.ok(await b.nextUse(u => u.id === a.id && u.hands === 11), "and a gesture that came later"); await a.close(); await b.close();
});
