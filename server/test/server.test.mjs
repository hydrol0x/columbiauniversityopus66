// The whole server as players meet it: every test talks to a real one over HTTP and WebSockets, one after the other.
import test, { before, after } from "node:test";
import assert from "node:assert/strict";
import { createHash } from "node:crypto";
import { ADMIN, Client, ORIGIN, Server, faceFile, pause } from "./help.mjs";

const server = new Server({ BEAT: 1, SILENCE: 5, MOST_ONLINE: 70 }), ask = (...a) => server.ask(...a);
before(() => server.start()); after(async () => { await server.stop(); server.clean(); });
const near = (a, b, by = .002) => assert.ok(Math.abs(a - b) <= by, `${a} is not ${b}`);

test("joining, and what is refused", async () => {
    const face = faceFile(), { token, person } = await server.join("  Ada   Lovelace ", { face: face.toString("base64"), look: { body: 2, skin: "AABBCC", evil: 1 } });
    assert.match(token, /^[\w-]{43}$/); assert.equal(person.name, "Ada Lovelace"); assert.equal(person.online, false); assert.equal(person.look.skin, "aabbcc"); assert.ok(!("evil" in person.look));
    assert.equal(person.look.face, createHash("sha1").update(face).digest("hex").slice(0, 16));
    const me = await ask("GET", "/api/me", { token }); assert.deepEqual(me.json, { person }); assert.equal(me.headers.get("cache-control"), "no-store");

    const good = { name: "Bob", school: "cc", look: { body: 2 } }, b64 = f => Buffer.from(f).toString("base64"), broken = (at, v) => { const f = faceFile(); f[at] = v; return b64(f); };
    for (const [bad, status] of [
        [{ name: "B" }, 400], [{ name: "B\u202eob" }, 400], [{ name: null }, 400], [{ school: "yale" }, 400], [{ look: null }, 400], [{ look: [1] }, 400],
        [{ face: "not base64!" }, 400], [{ face: b64("FACE") }, 400], [{ face: broken(0, 0) }, 400], [{ face: broken(4, 2) }, 400], [{ face: broken(8, 7) }, 400], [{ face: broken(13, 0) }, 400], [{ face: broken(5, 3) }, 400],
        [{ face: b64(faceFile({ size: 4096 })) }, 400], [{ face: b64(faceFile({ scans: 3000 })) }, 400], [{ face: b64(faceFile({ bytes: 161 * 1024 })) }, 400], [{ face: "A".repeat(600000) }, 413]]) {
        const r = await ask("POST", "/api/join", { body: { ...good, ...bad } }); assert.equal(r.status, status, JSON.stringify(bad).slice(0, 80)); assert.ok(r.json.error.length > 5);
    }
    for (const body of ["", "{", "[]", "null", "7", "\u0000"]) assert.equal((await ask("POST", "/api/join", { body })).status, 400);
    assert.equal((await ask("GET", "/api/me")).status, 401); assert.equal((await ask("GET", "/api/me", { token: "x".repeat(43) })).status, 401); assert.equal((await ask("GET", "/api/me", { token: "' OR 1=1" })).status, 401);
    assert.equal((await ask("GET", "/api/nothing")).status, 404); { const r = await fetch(server.url + "/", { redirect: "manual" }); assert.equal(r.status, 302); assert.equal(r.headers.get("location"), "https://anish.bio/columbia/"); } assert.equal((await ask("PATCH", "/api/me", { token })).status, 404);
    assert.equal((await ask("GET", "/columbia/api/me", { token })).status, 200);
});

test("an answer that got lost does not make a second character", async () => {
    const body = { name: "Twice", school: "gs", look: { v: 1, body: 1 }, once: "00112233445566778899aabb" }, all = (await ask("GET", "/api/people", { token: ADMIN })).json.people.length;
    const a = await ask("POST", "/api/join", { body }), b = await ask("POST", "/api/join", { body }); assert.equal(a.status, 201); assert.equal(b.status, 201); assert.equal(a.json.person.id, b.json.person.id); assert.notEqual(a.json.token, b.json.token);
    for (const r of [a, b]) assert.equal((await ask("GET", "/api/me", { token: r.json.token })).status, 200); assert.equal((await ask("GET", "/api/people", { token: ADMIN })).json.people.length, all + 1);
    assert.equal((await ask("DELETE", "/api/me", { token: a.json.token })).status, 200); const c = await ask("POST", "/api/join", { body }); assert.notEqual(c.json.person.id, a.json.person.id, "who deleted themselves is new"); await ask("DELETE", "/api/me", { token: c.json.token });
    assert.equal((await ask("POST", "/api/join", { body: { ...body, once: 7 } })).status, 201, "without it, or with nonsense, as before");
});

test("only our own pages may ask", async () => {
    const pre = await ask("OPTIONS", "/api/me"); assert.equal(pre.status, 204); assert.equal(pre.headers.get("access-control-allow-origin"), ORIGIN); assert.match(pre.headers.get("access-control-allow-headers"), /Authorization/); assert.match(pre.headers.get("access-control-allow-methods"), /DELETE/);
    for (const Origin of ["https://anish.bio", "https://www.anish.bio", "http://localhost:5173", "http://localhost"]) { const r = await ask("GET", "/api/me", { headers: { Origin } }); assert.equal(r.status, 401, Origin); assert.equal(r.headers.get("access-control-allow-origin"), Origin); }
    for (const Origin of ["https://evil.example", "http://anish.bio", "https://anish.bio.evil.example", "http://localhost.evil.example", "http://localhost:80.evil.example", "null"]) { const r = await ask("GET", "/api/world", { headers: { Origin } }); assert.equal(r.status, 403, Origin); assert.equal(r.headers.get("access-control-allow-origin"), null); }
    for (const origin of ["https://evil.example", null]) await assert.rejects(new Client(server, { origin }).open(), /403/);
});

test("faces: up, down, kept by browsers, changed, taken away", async () => {
    const face = faceFile({ seed: 7 }), { token, person: { id } } = await server.join("Grace"), watcher = await server.enter((await server.join("Watcher")).token);
    let r = await ask("PUT", "/api/me", { token, body: { face: face.toString("base64") } }); assert.equal(r.status, 200); const hash = r.json.person.look.face;
    const bytes = await fetch(`${server.url}/api/face/${id}/${hash}`); assert.equal(bytes.status, 200); assert.match(bytes.headers.get("cache-control"), /max-age=86400$/); assert.equal(bytes.headers.get("x-content-type-options"), "nosniff");
    assert.ok(Buffer.from(await bytes.arrayBuffer()).equals(face));
    assert.ok(Buffer.from(await (await fetch(`${server.url}/api/face/${id}/${hash}`)).arrayBuffer()).equals(face), "from the cache");
    assert.equal((await ask("GET", `/api/face/${id}/0123456789abcdef`)).status, 404); assert.equal((await ask("GET", `/api/face/${id}/..`)).status, 404);
    assert.equal((await watcher.next(m => m.t === "look" && m.p.id === id)).p.look.face, hash);
    r = await ask("PUT", "/api/me", { token, body: { name: "Grace H.", school: "gs", look: { body: 2, top: "ff0000" } } }); assert.deepEqual([r.json.person.name, r.json.person.school, r.json.person.look.top, r.json.person.look.face], ["Grace H.", "gs", "ff0000", hash]);
    assert.equal((await ask("PUT", "/api/me", { token, body: { name: "!" } })).status, 400);
    r = await ask("PUT", "/api/me", { token, body: { look: { body: 3 } } }); assert.equal(r.json.person.look.face, null, "a face fits one body only");
    r = await ask("PUT", "/api/me", { token, body: { face: faceFile({ body: 3 }).toString("base64") } }); assert.ok(r.json.person.look.face);
    r = await ask("PUT", "/api/me", { token, body: { face: null } }); assert.equal(r.json.person.look.face, null);
    await watcher.close();
});

test("three players see each other come, move and leave", async () => {
    const [a, b, c] = await Promise.all(["Anna", "Ben", "Cleo"].map(n => server.join(n)));
    const A = await server.enter(a.token); assert.equal(A.hi.you.id, a.person.id); assert.equal(A.hi.you.online, true); near(A.hi.now, Date.now() / 1000, 2);
    assert.ok(A.hi.people.some(p => p.id === b.person.id && !p.online)); assert.ok(!A.hi.people.some(p => p.id === a.person.id));
    const B = await server.enter(b.token); assert.equal((await A.next(m => m.t === "in" && m.p.id === b.person.id)).p.name, "Ben"); assert.ok(B.hi.people.some(p => p.id === a.person.id && p.online));
    const C = await server.enter(c.token); await Promise.all([A, B].map(s => s.next(m => m.t === "in" && m.p.id === c.person.id)));

    A.move({ state: 4 | 8 | 1, pitch: -30, speed: 28, heading: 16384, view: 40000, x: 12.5, y: -101.25, z: 29.5 }); await pause(300);
    for (const s of [B, C]) { const m = s.moves.at(-1); near(m.time, Date.now() / 1000, 2); assert.ok(m.list[0].age <= 200); assert.deepEqual({ ...m.list[0], age: 0 }, { id: a.person.id, state: 13, pitch: -30, speed: 28, age: 0, heading: 16384, view: 40000, x: 12.5, y: -101.25, z: 29.5 }); }
    assert.equal(A.moves.length, 0, "nobody is told of themselves");
    for (let i = 0; i < 20; i++) { A.move({ x: i, y: 1 }); B.move({ x: i, y: 2 }); await pause(50); } await pause(200);      // twice as often as allowed: put together
    assert.ok(C.moves.length >= 8 && C.moves.length <= 14, `${C.moves.length} messages in a second`); assert.ok(C.moves.some(m => m.list.length === 2));
    assert.ok(A.moves.length > 5 && A.moves.every(m => m.list.every(p => p.id === b.person.id))); assert.ok(B.moves.slice(1).every(m => m.list.every(p => p.id === a.person.id)));
    const before = C.moves.length; for (const bad of [{ x: NaN }, { x: 700 }, { y: -901 }, { z: 301 }, { z: Infinity }, { z: -20 }]) A.move(bad); await pause(250); assert.equal(C.moves.length, before, "places off the map are not passed on");
    B.send({ t: "ping", c: 42.5 }); const pong = await B.next(m => m.t === "pong" && m.c === 42.5); near(pong.now, Date.now() / 1000, 2);

    A.move({ x: 30.123, y: -60.5, z: 29.25, heading: 32768 }); await A.close(); const at = Date.now() / 1000;
    for (const s of [B, C]) { const { p } = await s.next(m => m.t === "out" && m.p.id === a.person.id); assert.equal(p.online, false); near(p.x, 30.123); near(p.y, -60.5); near(p.z, 29.25); near(p.h, Math.PI); near(p.since, at, 1); }
    const again = await server.enter(a.token); near(again.hi.you.x, 30.123); assert.equal(again.hi.you.name, "Anna");      // the token brings them back to where they left
    const { p } = await B.next(m => m.t === "in" && m.p.id === a.person.id); assert.equal(p.online, true);
    const out = again.hi.people.find(p => p.id === c.person.id); assert.equal(out.online, true);
    await Promise.all([again, B, C].map(s => s.close()));
});

test("a second window takes over without logging out", async () => {
    const { token, person: { id } } = await server.join("Twice"), watcher = await server.enter((await server.join("Watcher")).token), one = await server.enter(token);
    one.move({ x: 55, y: 66 }); await pause(150); const two = await server.enter(token);
    assert.equal((await one.next(m => m.t === "bye")).why, "elsewhere"); assert.equal((await one.gone()).code, 4001); near(two.hi.you.x, 55); assert.equal(two.hi.you.online, true);
    await pause(400); assert.ok(!watcher.all.some(m => m.t === "out" && m.p.id === id)); assert.equal(watcher.all.filter(m => m.t === "in" && m.p.id === id).length, 1);
    two.move({ x: 57, y: 66 }); await pause(250); near(watcher.moves.at(-1).list[0].x, 57);
    await two.close(); await watcher.next(m => m.t === "out" && m.p.id === id); await watcher.close();
});

test("a window that connects again by itself does not throw out the one in use", async () => {
    const { token } = await server.join("Sleeper"), laptop = { seat: "laptop" }, phone = { seat: "phone" }; let L = await server.enter(token, { hello: laptop }); const P = await server.enter(token, { hello: phone }); assert.equal((await L.gone()).code, 4001);
    L = await server.enter(token, { hello: { ...laptop, again: true } }); assert.equal(L.all[0].why, "elsewhere"); assert.equal((await L.gone()).code, 4001); assert.equal(P.closed, null);
    const Q = await server.enter(token, { hello: { ...phone, again: true } }); assert.ok(Q.hi, "the same window after its line broke"); await P.gone(); L = await server.enter(token, { hello: laptop }); assert.ok(L.hi, "and by hand from anywhere"); await Q.gone(); await L.close(); await pause(200);
    const R = await server.enter(token, { hello: { ...phone, again: true } }); assert.ok(R.hi, "nobody is there"); await R.close();
});

test("a code brings the account to another device, once", async () => {
    const { token, person } = await server.join("Pairing"), { json: { code } } = await ask("POST", "/api/pair", { token }); assert.match(code, /^[A-Z]{8}$/);
    const claimed = await ask("POST", "/api/pair/claim", { body: { code: ` ${code.slice(0, 4).toLowerCase()}-${code.slice(4)} ` } }); assert.equal(claimed.status, 200); assert.equal(claimed.json.person.id, person.id); assert.notEqual(claimed.json.token, token);
    for (const t of [token, claimed.json.token]) assert.equal((await ask("GET", "/api/me", { token: t })).json.person.id, person.id);
    assert.equal((await ask("POST", "/api/pair/claim", { body: { code } })).status, 404); assert.equal((await ask("POST", "/api/pair/claim", { body: { code: 7 } })).status, 404); assert.equal((await ask("POST", "/api/pair")).status, 401);
    const old = (await ask("POST", "/api/pair", { token })).json.code; await ask("POST", "/api/pair", { token }); assert.equal((await ask("POST", "/api/pair/claim", { body: { code: old } })).status, 404, "a new code replaces the old one");
});

test("deleting removes everything, and only an administrator deletes others", async () => {
    const face = faceFile({ seed: 9 }), a = await server.join("Leaver", { face: face.toString("base64") }), b = await server.join("Target"), watcher = await server.enter((await server.join("Watcher")).token), A = await server.enter(a.token), B = await server.enter(b.token);
    assert.equal((await ask("DELETE", "/api/me", { token: a.token })).status, 200);
    await watcher.next(m => m.t === "gone" && m.id === a.person.id); assert.equal((await A.next(m => m.t === "bye")).why, "deleted"); await A.gone();
    assert.equal((await ask("GET", "/api/me", { token: a.token })).status, 401); assert.equal((await ask("GET", `/api/face/${a.person.id}/${a.person.look.face}`)).status, 404);
    for (const token of [undefined, "wrong", a.token, b.token]) assert.equal((await ask("DELETE", "/api/person/" + b.person.id, { token })).status, 403);
    assert.equal((await ask("DELETE", "/api/person/" + b.person.id, { token: ADMIN })).status, 200); await watcher.next(m => m.t === "gone" && m.id === b.person.id); await B.gone(); assert.equal((await ask("DELETE", "/api/person/" + b.person.id, { token: ADMIN })).status, 404);
    await pause(200); assert.ok(!watcher.all.some(m => m.t === "out" && [a, b].some(o => o.person.id === m.p.id)), "gone, not logged out"); const again = await server.enter(a.token); assert.equal(again.all[0].t, "no"); assert.equal(again.all[0].why, "account"); assert.ok(again.all[0].error); await again.gone();
    assert.ok((await server.join("Next")).person.id > b.person.id, "numbers are not used again"); await watcher.close();
});

test("nonsense harms nobody", async () => {
    const watcher = await server.enter((await server.join("Watcher")).token), { token, person: { id } } = await server.join("Noise"), N = await server.enter(token);
    for (const bad of ["", "{", "null", "[]", "7", '{"t":7}', '{"t":"hello","token":{}}', "x".repeat(5000), new Uint8Array(0), new Uint8Array(19), new Uint8Array(21), new Uint8Array(20).fill(255), new Uint8Array(60000)]) N.send(bad);
    N.move({ x: 5, y: 5 }); await pause(300); near(watcher.moves.at(-1).list[0].x, 5); assert.equal(N.closed, null);
    for (let i = 0; i < 12; i++) N.send("?"); assert.equal((await N.gone()).code, 1008); await watcher.next(m => m.t === "out" && m.p.id === id);
    const F = await server.enter(token); for (let i = 0; i < 1000; i++) F.move({ x: i % 50 }); assert.equal((await F.gone()).code, 1008, "a flood is shown out");
    const S = new Client(server, { ping: false }); await S.open(); S.move({ x: 1 }); S.send({ t: "ping", c: 1 }); assert.equal((await ask("GET", "/api/me", { token })).json.person.online, false);
    const L = new Client(server); await L.open(); L.send({ t: "hello", token: "wrong" }); assert.equal((await L.next(m => m.t === "no")).why, "account"); assert.equal((await L.gone()).code, 4003);
    await S.close(); await watcher.close();
});

test("a socket that falls silent is logged out", async () => {
    const watcher = await server.enter((await server.join("Watcher")).token), { token, person: { id } } = await server.join("Silent"), S = await server.enter(token, { ping: false });
    S.move({ x: 77, y: 7 }); const began = Date.now(), { p } = await watcher.next(m => m.t === "out" && m.p.id === id, 9000); assert.ok(Date.now() - began > 4500); near(p.x, 77); assert.equal((await S.gone()).code, 4004); assert.equal(watcher.closed, null); await watcher.close();
});

test("a restart keeps the accounts and logs out who was cut off", async () => {
    const { token, person: { id } } = await server.join("Survivor", { face: faceFile({ seed: 5 }).toString("base64") }), S = await server.enter(token); S.move({ x: -40, y: 80, z: 25, heading: 16384 }); await pause(1600);      // longer than one beat: written down
    await server.stop("SIGKILL"); await S.gone(); await server.start();
    const { person } = (await ask("GET", "/api/me", { token })).json; assert.equal(person.name, "Survivor"); assert.equal(person.online, false); near(person.x, -40); near(person.y, 80); near(person.h, Math.PI / 2); near(person.since, Date.now() / 1000, 15);
    assert.equal((await ask("GET", `/api/face/${id}/${person.look.face}`)).status, 200); const again = await server.enter(token); assert.equal(again.hi.you.online, true); await again.close();
});

test("sixty players moving ten times a second; a full campus; too many joins", async t => {
    const people = await Promise.all(Array.from({ length: 60 }, (_, i) => server.join("Runner " + (i + 1)))), sockets = await Promise.all(people.map((p, i) => server.enter(p.token, { from: "192.0.2." + i % 6 }))), sent = new Map(people.map(p => [p.person.id, []])), late = [], waits = [];
    let hellos = Math.max(...sockets.map(s => s.bytes)); for (const s of sockets) { s.bytes = 0; s.onMoves = m => { const now = performance.now(); for (const e of m.list) { const at = sent.get(e.id)[e.view]; late.push(now - at); waits.push(e.age); } }; }
    const seconds = 6; for (let k = 0; k < seconds * 10; k++) { const next = performance.now() + 100; sockets.forEach((s, i) => { sent.get(people[i].person.id)[k] = performance.now(); s.move({ view: k, speed: 30, x: k / 10, y: i, z: 29 }); }); await pause(Math.max(0, next - performance.now())); }
    await pause(300); late.sort((a, b) => a - b); const got = sockets.reduce((n, s) => n + s.moves.reduce((n, m) => n + m.list.length, 0), 0), all = 60 * 59 * seconds * 10, kb = sockets.reduce((n, s) => n + s.bytes, 0) / 60 / seconds / 1024;
    t.diagnostic(`${(got / all * 100).toFixed(1)} % of the moves arrived; delay ${late[late.length >> 1].toFixed(0)} ms in the middle, ${late[late.length * .99 | 0].toFixed(0)} ms for 99 %; ${kb.toFixed(1)} KB a second to each player; hi of at most ${(hellos / 1024).toFixed(1)} KB; people waited ${(waits.reduce((a, b) => a + b) / waits.length).toFixed(0)} ms in the server`);
    assert.ok(got / all > .5 && got <= all); assert.ok(late[late.length * .95 | 0] < 1000);      // a busy machine puts more of them together; the line above tells how it really was
    assert.ok(kb < 16); assert.ok(sockets.every(s => !s.closed && s.moves.length <= seconds * 10 + 5));

    const more = await Promise.all(Array.from({ length: 11 }, (_, i) => server.join("Guest " + (i + 1)))), extra = []; for (const p of more) extra.push(await server.enter(p.token, { from: "192.0.2.9" }));
    assert.ok(extra.slice(0, 10).every(s => s.hi)); assert.equal(extra[10].all[0].why, "full"); assert.match(extra[10].all[0].error, /full/); assert.equal((await extra[10].gone()).code, 4003);
    const back = await server.enter(people[0].token, { from: "192.0.2.0" }); assert.ok(back.hi, "who is already here may change windows");
    await pause(5100); const w = await ask("GET", "/api/world"); assert.equal(w.json.online, 70); assert.ok(w.json.all >= 71); assert.ok(w.text.length < 60, "only two numbers for the door");
    const list = await ask("GET", "/api/people", { token: ADMIN }); assert.equal(list.json.people.length, w.json.all, "counted right"); assert.equal((await ask("GET", "/api/people")).status, 403); assert.match(w.headers.get("cache-control"), /max-age=5/); assert.ok(!/token|hash/.test(list.text));
    await Promise.all([...sockets, ...extra, back].map(s => s.close())); assert.equal((await ask("GET", "/api/world")).json.online, 70, "from the cache for some seconds");
    let last; for (let i = 0; i < 160 && last?.status !== 429; i++) last = await ask("POST", "/api/join", { body: { name: "Many", school: "gs", look: {} } }); assert.equal(last.status, 429); assert.ok(+last.headers.get("retry-after") >= 1); assert.ok(last.json.error);
});
