// The owner's emergency brake, the word that a report has come, and a database from before.
import test from "node:test";
import assert from "node:assert/strict";
import { mkdtempSync, rmSync } from "node:fs"; import { tmpdir } from "node:os"; import { join } from "node:path"; import { DatabaseSync } from "node:sqlite";
import { ADMIN, Town } from "./stand/town.mjs"; import { faceFile, pause } from "./face.mjs"; import { writeVoice } from "../../web/packet.js";
const using = async (vars, f) => { const t = new Town(vars); try { await f(t, body => t.ask(body ? "POST" : "GET", "/api/brake", { token: ADMIN, body })); } finally { t.end(); } }, face = () => faceFile().toString("base64");

test("only the owner may touch it, and only with words it knows", () => using({}, async (t, brake) => {
    assert.deepEqual((await brake()).json, { join: "open", chat: "open", voice: "open", photos: "open" }); const p = await t.join("Ada");
    for (const token of [undefined, p.token, "x".repeat(18)]) for (const [m, body] of [["GET"], ["POST", { chat: "closed" }]]) assert.equal((await t.ask(m, "/api/brake", { token, body })).status, 403);
    for (const body of [{}, { chat: false }, { walking: "closed" }, { chat: "closed", x: "open" }]) assert.equal((await brake(body)).status, 400); assert.equal((await brake()).json.chat, "open"); assert.ok(!("closed" in (await t.ask("GET", "/api/world")).json));
    let n = 0; while ((await t.ask("GET", "/api/brake", { token: "wrong", from: "192.0.2.5" })).status === 403) n++; assert.equal(n, 10, "keys cannot be tried without end"); assert.equal((await t.ask("GET", "/api/brake", { token: ADMIN, from: "192.0.2.5" })).status, 200, "the right one still gets in");
}));
test("sign-up closed: nobody new, kind words, and everybody who is known comes in", () => using({}, async (t, brake) => {
    const once = "ab".repeat(12), a = await t.join("Ada", { once }); await brake({ join: "closed" }); const r = await t.ask("POST", "/api/join", { body: { name: "Ben", school: "cc", look: {} } });
    assert.equal(r.status, 503); assert.match(r.json.error, /look around on your own/); assert.deepEqual((await t.ask("GET", "/api/world")).json.closed, ["join"]); assert.equal((await t.join("Ada", { once })).person.id, a.person.id, "whose answer got lost is no newcomer");
    const A = await t.enter(a.token); assert.ok(A.last("hi")); const { json: { code } } = await t.ask("POST", "/api/pair", { token: a.token }); assert.equal((await t.ask("POST", "/api/pair/claim", { body: { code } })).status, 200); await brake({ join: "open" }); assert.equal((await t.join("Ben")).person.name, "Ben");
}));
test("chat closed: told once to all, nothing gets through, silence is none of it, and it comes back", () => using({}, async (t, brake) => {
    const [a, b] = [await t.join("Ada"), await t.join("Ben")], A = await t.enter(a.token), B = await t.enter(b.token); await A.send({ t: "say", text: "hello all" }); assert.equal(B.last("line").text, "hello all"); await brake({ chat: "closed" }); for (const c of [A, B]) assert.equal(c.last("told").why, "closed");
    const n = B.all.length; await A.send({ t: "say", text: "anybody?", n: "abcdefgh1" }); await A.send({ t: "dm", to: b.person.id, text: "you?" }); assert.equal(B.all.length, n); assert.equal(A.last("told").why, "closed"); assert.match(A.last("told").words, /taking a break/);
    const C = await t.enter((await t.join("Cleo")).token); assert.equal(C.last("hi").chat, 1); assert.equal(C.last("past"), undefined); assert.equal(C.last("told").why, "closed"); await brake({ chat: "open" }); assert.equal(A.last("told").why, "open"); await A.send({ t: "say", text: "back" }); assert.equal(B.last("line").text, "back"); assert.equal(C.last("line").text, "back");
}));
test("voice closed: the microphone is told to stop, nobody is thrown out, and it comes back", () => using({}, async (t, brake) => {
    const [a, b] = [await t.join("Ada"), await t.join("Ben")], A = await t.enter(a.token), B = await t.enter(b.token), { moveBytes } = await import("./face.mjs"); let k = 0; for (const c of [A, B]) { await c.send(moveBytes({ x: 1 })); await c.send({ t: "voice", on: true, mute: [] }); }
    const speak = () => { const p = new Uint8Array(60); p[0] = 88; return A.send(writeVoice({ first: !k, last: false, number: k++, packets: [p] })); }, heard = () => B.all.filter(m => m instanceof Uint8Array && m[0] === 7).length; await speak(); assert.equal(heard(), 1);
    await brake({ voice: "closed" }); assert.equal(A.last("voice").why, "closed"); for (let i = 0; i < 30; i++) await speak(); assert.equal(heard(), 1); assert.equal(A.closed, null); await A.send({ t: "voice", on: false }); await A.send({ t: "voice", on: true, mute: [] }); assert.equal(A.closed, null); await pause(3100); await A.send({ t: "voice", on: false }); await A.send({ t: "voice", on: true, mute: [] }); assert.equal(A.last("voice").why, "closed");
    await brake({ voice: "open" }); assert.equal(A.last("voice").why, "free"); await speak(); assert.equal(heard(), 2);
}));
test("photos closed: a character without one gets in, those that are there stay and can still be taken back", () => using({}, async (t, brake) => {
    const a = await t.join("Ada", { face: face() }); await brake({ photos: "closed" }); const r = await t.ask("POST", "/api/join", { body: { name: "Ben", school: "cc", look: { body: 2 }, face: face() } }); assert.equal(r.status, 403); assert.match(r.json.error, /choose one of the others/); assert.ok(await t.join("Ben"));
    assert.equal((await t.ask("PUT", "/api/me", { token: a.token, body: { face: face() } })).status, 403); assert.equal((await t.ask("GET", `/api/face/${a.person.id}/${a.person.look.face}`)).status, 200); assert.equal((await t.ask("PUT", "/api/me", { token: a.token, body: { name: "Ada L" } })).json.person.look.face, a.person.look.face);
    assert.equal((await t.ask("PUT", "/api/me", { token: a.token, body: { face: null } })).json.person.look.face, null);
}));
test("whoever is silent cannot speak through their name", () => using({}, async t => {
    const a = await t.join("Ada"); await t.ask("POST", "/api/silence/" + a.person.id, { token: ADMIN, body: { minutes: 5 } }); assert.equal((await t.ask("PUT", "/api/me", { token: a.token, body: { name: "Ben is bad" } })).status, 403); assert.equal((await t.ask("PUT", "/api/me", { token: a.token, body: { name: "Ada", look: { body: 3 } } })).status, 200);
    await t.ask("DELETE", "/api/silence/" + a.person.id, { token: ADMIN }); assert.equal((await t.ask("PUT", "/api/me", { token: a.token, body: { name: "Ada B" } })).status, 200);
}));
test("what is closed outlives a sleep and a new start", async () => {
    const dir = mkdtempSync(join(tmpdir(), "brake-")), path = join(dir, "a.sqlite"); try { let t = new Town({}, { path, sleep: 50 }); await t.ask("POST", "/api/brake", { token: ADMIN, body: { chat: "closed", photos: "closed" } }); const was = t.campus; await pause(120); assert.notEqual(t.campus, was, "it has slept"); assert.ok(t.campus.brake.is("chat")); t.end(); t = new Town({}, { path }); assert.deepEqual([...t.campus.brake.closed].sort(), ["chat", "photos"]); t.end(); } finally { rmSync(dir, { recursive: true }); }
});

test("word of a report: nothing without the address; then kind, time and number, and never a name or what was said", async () => {
    const real = globalThis.fetch, sent = []; let status = 200; globalThis.fetch = async (url, o) => { sent.push({ url, ...o }); if (!status) throw new TypeError("no line"); return new Response(null, { status }); };
    try {
        const report = async (t, by, who, n = 1) => { for (let i = 0; i < n; i++) assert.equal((await t.ask("POST", "/api/report", { token: by.token, body: { who: who.person.id, about: "name" } })).status, 201); await pause(20); };
        await using({}, async t => { const [a, b] = [await t.join("Secretname"), await t.join("Badname")]; await report(t, a, b); assert.equal(sent.length, 0); assert.equal((await t.ask("POST", "/api/hook", { token: ADMIN })).json.sent, false); });
        await using({ REPORT_HOOK: "http://plain.example/x" }, async t => { await report(t, await t.join("Aa"), await t.join("Bb")); assert.equal(sent.length, 0, "not without a lock on the line"); });
        for (const [REPORT_HOOK, read] of [["https://discord.com/api/webhooks/1/abc", b => JSON.parse(b).content], ["https://hooks.slack.com/services/x", b => JSON.parse(b).text], ["https://ntfy.sh/some-long-word", b => b]]) await using({ REPORT_HOOK, HOOK_APART: 150 }, async t => {
            sent.length = 0; const [a, b] = [await t.join("Secretname"), await t.join("Badname")]; await report(t, a, b); assert.equal(sent.length, 1); assert.equal(sent[0].url, REPORT_HOOK); assert.match(read(sent[0].body), /^Campus: report 1, about a name, \d{4}-\d\d-\d\d \d\d:\d\d UTC\.$/); assert.doesNotMatch(JSON.stringify(sent[0]), /Secretname|Badname|seas/);
            await report(t, a, b, 3); assert.equal(sent.length, 1, "not one for each"); await pause(400); assert.equal(sent.length, 2); assert.match(read(sent[1].body), /^Campus: 3 new reports, 2 to 4, the last at /); await pause(300); assert.equal(sent.length, 2);
        });
        await using({ REPORT_HOOK: "https://ntfy.sh/x", HOOK_APART: 50 }, async t => { sent.length = 0; status = 0; const [a, b] = [await t.join("Aa"), await t.join("Bb")]; await report(t, a, b); await pause(1500); assert.equal(sent.length, 3, "three times, then no more"); status = 200; await report(t, a, b); assert.equal(sent.length, 4); assert.match(sent[3].body, /report 2/); assert.equal((await t.ask("GET", "/api/reports", { token: ADMIN })).json.reports.length, 2, "the reports are there all the same"); });
    } finally { globalThis.fetch = real; }
});

// As server/src/campus.js of 27 December made it, before light copies of heads, chat, voice and the brake.
const OLD = `CREATE TABLE people(id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL, school TEXT NOT NULL, look TEXT NOT NULL, online INTEGER NOT NULL DEFAULT 0, x REAL, y REAL, z REAL, h REAL, since REAL NOT NULL);
CREATE TABLE faces(person INTEGER PRIMARY KEY, hash TEXT NOT NULL, data BLOB NOT NULL); CREATE TABLE tokens(hash TEXT PRIMARY KEY, person INTEGER NOT NULL, made REAL NOT NULL) WITHOUT ROWID; CREATE TABLE codes(hash TEXT PRIMARY KEY, person INTEGER NOT NULL, until REAL NOT NULL) WITHOUT ROWID;
CREATE TABLE counts(k TEXT PRIMARY KEY, n INTEGER NOT NULL) WITHOUT ROWID;`;
test("a database from before: every character, face and login is there as it was", async () => {
    const dir = mkdtempSync(join(tmpdir(), "old-")), path = join(dir, "a.sqlite"), { createHash } = await import("node:crypto"), tokens = [1, 2, 3].map(i => String(i).repeat(43)), since = Date.now() / 1000 - 5 * 86400; try {
        const d = new DatabaseSync(path); d.exec(OLD); tokens.forEach((t, i) => { const look = { v: 1, body: i, height: 1, wide: 1, wear: [], face: i ? null : "0123456789abcdef" }; d.prepare("INSERT INTO people(name, school, look, x, y, z, h, since) VALUES(?, 'cc', ?, ?, 5, 42, 1, ?)").run("Old " + "ABC"[i], JSON.stringify(look), i, since); d.prepare("INSERT INTO tokens VALUES(?, ?, ?)").run(createHash("sha256").update(t).digest("hex"), i + 1, since); });
        d.prepare("INSERT INTO faces VALUES(1, '0123456789abcdef', ?)").run(new Uint8Array([1, 2, 3])); d.exec("INSERT INTO counts VALUES('people', 3)"); const rows = d.prepare("SELECT * FROM people").all(); d.close();
        for (let k = 0; k < 2; k++) { const t = new Town({}, { path }); await t.campus.alarm(); for (const [i, token] of tokens.entries()) assert.equal((await t.ask("GET", "/api/me", { token })).json.person.name, "Old " + "ABC"[i]); assert.equal((await t.ask("GET", "/api/face/1/0123456789abcdef")).status, 200); assert.deepEqual(t.sql.db.prepare("SELECT * FROM people").all(), rows); assert.equal((await t.ask("GET", "/api/world")).json.all, 3); if (k) { const A = await t.enter(tokens[0]); assert.equal(A.last("hi").people.length, 2); } t.end(); }
    } finally { rmSync(dir, { recursive: true }); }
});
