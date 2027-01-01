// The owner's command against a server of the tests, never the live one: CAMPUS is always set here.
import test, { before, after } from "node:test";
import assert from "node:assert/strict";
import { execFile } from "node:child_process"; import { fileURLToPath } from "node:url";
import { ADMIN, Server, faceFile } from "./help.mjs";
const server = new Server({}), FILE = fileURLToPath(new URL("../owner.mjs", import.meta.url)); before(() => server.start()); after(async () => { await server.stop(); server.clean(); });
const run = (args, key = ADMIN) => new Promise(r => execFile(process.execPath, [FILE, ...args], { env: { PATH: process.env.PATH, CAMPUS: server.url, ADMIN_KEY: key } }, (e, out, err) => r({ code: e?.code ?? 0, out, err })));

test("reports are read and closed, the brake is pulled, somebody is silenced and deleted", async () => {
    const a = await server.join("Ada"), b = await server.join("Ben", { face: faceFile().toString("base64") }), A = await server.enter(a.token, { hello: { chat: 1 } }), B = await server.enter(b.token, { hello: { chat: 1 } }); assert.match((await run(["reports"])).out, /No reports/); B.send({ t: "say", text: "something nasty" }); const line = await A.next(m => m.t === "line");
    for (const body of [{ about: "line", line: line.id }, { about: "face" }, { about: "private", words: [{ mine: false, text: "psst" }] }]) assert.equal((await server.ask("POST", "/api/report", { token: a.token, body: { who: b.person.id, ...body } })).status, 201);
    const { out } = await run(["reports"]); for (const w of [/#3 .*private messages/, /them {2}psst/, /#2 .*the face/, /#1 .*a public line/, /the line: something nasty/, /reported: Ben \(2, seas\) {3}by: Ada/, /3 open/]) assert.match(out, w);
    assert.match((await run(["close", "2"])).out, /1 closed/); assert.match((await run(["close", "2"])).out, /no such/); assert.match((await run(["close", "all"])).out, /2 closed/); assert.match((await run(["close"])).err, /Which number/);
    assert.match((await run(["brake", "chat", "closed", "join", "closed"])).out, /join +closed\nchat +closed\nvoice +open/); await A.next(m => m.t === "told" && m.why === "closed"); assert.match((await run(["brake", "chat", "open", "join", "open"])).out, /chat +open/); assert.equal((await run(["brake", "chat", "maybe"])).code, 1);
    assert.match((await run(["lines"])).out, /Ben \(2\): something nasty/); assert.match((await run(["unsay", String(line.id)])).out, /Taken/); await A.next(m => m.t === "unsay"); assert.match((await run(["silence", "2", "10"])).out, /silent until/); assert.match((await run(["unsilence", "2"])).out, /again/); assert.match((await run(["hook"])).out, /Not sent: REPORT_HOOK/); assert.match((await run(["usage"])).out, /requests/); assert.match((await run(["people", "be"])).out, /here {2}Ben \(2, seas\) {2}own face\n1 of 2/);
    const ask = await run(["delete", "2"]); assert.equal(ask.code, 1); assert.match(ask.err, /deletes Ben/); assert.equal((await server.ask("GET", "/api/me", { token: b.token })).status, 200); assert.match((await run(["delete", "2", "--yes"])).out, /Deleted/); assert.equal((await B.gone()).code, 4005); await A.close();
});
test("without the right key nothing", async () => { assert.match((await run(["reports"], "x".repeat(20))).err, /403/); assert.match((await run(["reports"], "short")).err, /ADMIN_KEY/); });
