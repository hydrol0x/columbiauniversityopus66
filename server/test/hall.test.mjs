// The limits against abuse are not to hurt a lecture hall that comes in together: 150 people behind one address.
import test, { before, after } from "node:test";
import assert from "node:assert/strict";
import { Server, faceFile, pause } from "./help.mjs";
const server = new Server({}), from = "192.0.2.150", headers = { "CF-Connecting-IP": from }; before(() => server.start()); after(async () => { await server.stop(); server.clean(); });

test("a hundred and fifty from one address join, come in, see faces, and come back after the line broke", async () => {
    const people = await Promise.all(Array.from({ length: 150 }, (_, i) => server.ask("POST", "/api/join", { headers, body: { name: "Student " + (i + 1), school: "cc", look: { body: 2 }, face: faceFile({ seed: i + 1, bytes: 30000 }).toString("base64") } }))); assert.ok(people.every(r => r.status === 201));
    const enter = again => Promise.all(people.map(async ({ json }, i) => { await pause(Math.random() * 400); return server.enter(json.token, { from, hello: { seat: "s" + i, again } }); })); let S = await enter(false); assert.ok(S.every(s => s.hi));
    await Promise.all(S.slice(0, 30).map(async s => { for (const p of s.hi.people.slice(0, 40)) assert.equal((await server.ask("GET", `/api/face/${p.id}/${p.look.face}`, { headers })).status, 200); }));
    for (let k = 0; k < 2; k++) { for (const s of S) s.ws.terminate(); await pause(1000); S = await enter(true); assert.ok(S.every(s => s.hi)); }
    const other = await server.enter((await server.join("Elsewhere")).token, { from: "203.0.113.5" }); assert.equal(other.hi.people.filter(p => p.online).length, 150); await Promise.all([...S, other].map(s => s.close()));
});
