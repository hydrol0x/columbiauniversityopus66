// What somebody can do who means harm: one machine against everybody else.
import test, { before, after } from "node:test";
import assert from "node:assert/strict";
import { Client, Server, pause } from "./help.mjs";

const server = new Server({ BEAT: 2, MOST_ONLINE: 40 }), HERE = "198.51.100.7", THERE = "203.0.113.9"; before(() => server.start()); after(async () => { await server.stop(); server.clean(); });

test("sockets that never say who they are keep nobody out, whatever they send", async () => {
    const S = []; let refused = 0; for (let i = 0; i < 180; i++) { const c = new Client(server, { from: HERE }); try { await c.open(); S.push(c); } catch (e) { assert.match(e.message, /503/); refused++; } }
    assert.equal(S.length, 150, "one address has only so many of them"); assert.equal(refused, 30);
    const slow = new Client(server, { from: THERE }), opened = Date.now(); await slow.open();
    const p = await server.join("Real"), P = await server.enter(p.token, { from: THERE }); assert.ok(P.hi, "others get in meanwhile"); await P.close();
    const late = await server.join("Late"); await pause(20000 - (Date.now() - opened)); assert.equal(slow.closed, null); slow.send({ t: "hello", token: late.token }); assert.ok(await slow.next(m => m.t === "hi"), "a slow machine says hello after twenty seconds and gets in");
    await pause(34500 - (Date.now() - opened)); assert.equal(S.filter(c => !c.closed).length, 0, "their pings do not keep them"); assert.equal(slow.closed, null); await slow.close(); const Q = await server.enter(p.token, { from: HERE }); assert.ok(Q.hi); await Q.close();
});
test("one address alone cannot fill the campus", async () => {
    const people = await Promise.all(Array.from({ length: 42 }, (_, i) => server.join("Extra " + (i + 1)))), A = []; for (const p of people) A.push(await server.enter(p.token, { from: HERE }));
    assert.equal(A.filter(a => a.hi).length, 30); assert.equal(A.at(-1).all[0].why, "full"); assert.ok(A[0].hi && (await server.enter(people[0].token, { from: HERE })).hi, "who is here may change windows");
    const more = []; for (const p of people.slice(30)) more.push(await server.enter(p.token, { from: THERE })); assert.equal(more.filter(a => a.hi).length, 10); await Promise.all([...A, ...more].map(c => c.close()));
});
test("who asks without end is stopped before the object hears of it", async () => {
    const codes = {}, ask = async from => { const { status } = await server.ask("GET", "/api/face/1/" + "0".repeat(16), { headers: { "CF-Connecting-IP": from } }); codes[status] = (codes[status] || 0) + 1; return status; };
    for (let k = 0; k < 40; k++) await Promise.all(Array.from({ length: 50 }, (_, i) => ask(`2001:db8:7:9::${k}:${i}`)));      // one household of the newer kind of address
    assert.ok(codes[404] >= 750 && codes[404] < 1500 && codes[429] > 500, JSON.stringify(codes)); assert.equal(await ask(THERE), 404, "nobody else is");
});
test("codes cannot be guessed, and a room full of people who shout does not drown the others", async () => {
    const codes = []; for (let i = 0; i < 64; i++) codes.push((await server.ask("POST", "/api/pair/claim", { body: { code: "ABCDEFGH" }, headers: { "CF-Connecting-IP": "192.0.2.77" } })).status); assert.deepEqual([codes.filter(c => c === 404).length, codes.at(-1)], [60, 429]);
    const quiet = await server.enter((await server.join("Quiet")).token, { from: THERE }), S = []; for (let i = 0; i < 25; i++) S.push(await server.enter((await server.join("Shout " + (i + 1))).token, { from: HERE, ping: false }));
    for (let k = 0; k < 100; k++) { for (const s of S) s.move({ x: k, y: 5 }); await pause(25); }      // four times as often as the page
    const over = S.filter(s => s.closed?.code === 1008).length; assert.equal(quiet.closed, null); quiet.move({ x: 3, y: 3 }); for (let k = 0; k < 240 && !S.every(s => s.closed); k++) { for (const s of S) s.move({ x: k, y: 5 }); await pause(25); } assert.ok(S.every(s => s.closed?.code === 1008), `${over} at first, then ${S.filter(s => s.closed).length} of 25`); await quiet.close();
});
test("an account cannot come and go without end, and a huge message ends the talk at once", async () => {
    const p = await server.join("Restless"), other = await server.enter((await server.join("Other")).token); let n = 0, last; for (; n < 60; n++) { last = await server.enter(p.token, { ping: false }); last.ws.close(); if (!last.hi) break; } assert.equal(last.all[0].why, "flood");
    assert.ok(n >= 19 && n <= 24, n + " times"); assert.ok(other.all.filter(m => m.t === "in").length <= n);
    const H = await server.enter((await server.join("Huge")).token); H.send(new Uint8Array(2 << 20)); assert.equal((await H.gone()).code, 1009); await other.close();
});
