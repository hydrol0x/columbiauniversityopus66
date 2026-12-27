// When nothing happens for ten seconds the object is taken out of memory while its sockets stay open. Nobody may notice.
import test, { before, after } from "node:test";
import assert from "node:assert/strict";
import { Server, pause } from "./help.mjs";

const server = new Server({}); before(() => server.start()); after(async () => { await server.stop(); server.clean(); });

test("sleeping with open sockets", async () => {
    const [a, b, c] = await Promise.all(["Anna", "Ben", "Cleo"].map(n => server.join(n))), quiet = { ping: false }, A = await server.enter(a.token, quiet), B = await server.enter(b.token, quiet);
    A.move({ x: 11, y: 22, z: 30, heading: 32768 }); for (let i = 0; i < 15; i++) B.send("?"); await pause(24000);      // the first look round, for sockets that do not say who they are, is after ten
    for (let i = 0; i < 15; i++) B.send("?"); B.move({ x: 1, y: 2 }); await pause(400);
    assert.equal(B.closed, null, "had it stayed awake, thirty pieces of nonsense would have been too many"); assert.equal(A.closed, null); assert.equal(A.moves.at(-1).list[0].x, 1);
    const C = await server.enter(c.token), p = C.hi.people.find(p => p.id === a.person.id); assert.equal(p.online, true); assert.equal(p.x, 11); assert.equal(p.y, 22);
    await A.close(); const out = await C.next(m => m.t === "out" && m.p.id === a.person.id); assert.deepEqual([out.p.x, out.p.y, out.p.z], [11, 22, 30]); assert.ok(!C.all.some(m => m.t === "out" && m.p.id === b.person.id));
    await Promise.all([B, C].map(s => s.close()));
});
