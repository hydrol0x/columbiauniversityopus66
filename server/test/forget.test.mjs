// What is kept, for how long, and that what is deleted is gone. A day of these servers has a second or less.
import test from "node:test";
import assert from "node:assert/strict";
import { ADMIN, Server, faceFile, pause } from "./help.mjs";
const using = async (vars, f) => { const s = await new Server(vars).start(); try { await f(s, (...a) => s.ask(...a)); } finally { await s.stop(); s.clean(); } };

test("a deleted or changed face is gone from the caches too", () => using({}, async (server, ask) => {
    const face = seed => faceFile({ seed }).toString("base64"), at = p => `${server.url}/api/face/${p.id}/${p.look.face}`, status = async u => (await fetch(u)).status;
    const a = await server.join("Anna", { face: face(1) }), b = await server.join("Ben", { face: face(2) }), c = await server.join("Cleo", { face: face(3) });
    for (const p of [a, b, c]) { const r = await fetch(at(p.person)); assert.equal(r.status, 200); assert.equal(r.headers.get("cache-control"), "public, max-age=86400"); assert.equal(await status(at(p.person)), 200); }
    const r = await ask("DELETE", "/api/me", { token: a.token }); assert.equal(r.status, 200); assert.equal(r.headers.get("x-old-face"), null); assert.equal(await status(at(a.person)), 404);
    const { json: { person: now } } = await ask("PUT", "/api/me", { token: b.token, body: { face: face(4) } }); assert.equal(await status(at(b.person)), 404); assert.equal(await status(at(now)), 200);
    assert.equal((await ask("PUT", "/api/me", { token: b.token, body: { look: { body: 3 } } })).json.person.look.face, null); assert.equal(await status(at(now)), 404);
    assert.equal((await ask("DELETE", "/api/person/" + c.person.id, { token: ADMIN })).status, 200); assert.equal(await status(at(c.person)), 404);
}));
test("who never came is forgotten soon, who left long ago later, who is here never", () => using({ DAY: 1, KEEP_DAYS: 6, BEAT: 1 }, async (server, ask) => {
    const [never, left, here] = await Promise.all(["Never", "Left", "Here"].map(n => server.join(n, { face: faceFile().toString("base64") }))), H = await server.enter(here.token), L = await server.enter(left.token); await L.close(); const was = async p => (await ask("GET", "/api/me", { token: p.token })).status;
    await H.next(m => m.t === "gone" && m.id === never.person.id, 6000); assert.deepEqual([await was(never), await was(left), await was(here)], [401, 200, 200]);
    await H.next(m => m.t === "gone" && m.id === left.person.id, 9000); assert.deepEqual([await was(left), await was(here)], [401, 200]); assert.equal((await fetch(`${server.url}/api/face/${left.person.id}/${left.person.look.face}`)).status, 404); await H.close();
}));
test("a full disk: nobody of the last month has to go, those who left before that make room", () => using({ DAY: .2, KEEP_DAYS: 9999, ROOM: 1.6e6 }, async (server, ask) => {
    const face = i => faceFile({ seed: i, bytes: 150000 }).toString("base64"), all = []; let last; for (let i = 0; i < 20; i++) { last = await ask("POST", "/api/join", { body: { name: "Person " + i, school: "cc", look: { body: 2 }, face: face(i) } }); if (last.status !== 201) break; all.push(last.json); await (await server.enter(last.json.token)).close(); }
    assert.equal(last.status, 503); assert.ok(all.length >= 6 && all.length <= 11, all.length + " fitted"); assert.equal((await ask("GET", "/api/me", { token: all[0].token })).status, 200);
    await pause(6500); assert.equal((await server.join("Late", { face: face(99) })).person.name, "Late"); assert.equal((await ask("GET", "/api/me", { token: all[0].token })).status, 401);
}));
