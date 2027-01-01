// The lock of a server for trying (src/key.js): every address with the right key, a wrong one and none; one on which the key was forgotten; and the live server, which knows nothing of it.
import test, { after } from "node:test";
import assert from "node:assert/strict";
import { ADMIN, Client, Server, faceFile, pause } from "./help.mjs";
const KEY = "a-key-only-for-the-tests-1", up = []; const start = async vars => { const s = new Server(vars); up.push(s); await s.start(); return s; }; after(async () => { for (const s of up) { await s.stop(); s.clean(); } });
const EVERY = [["GET", "/api/world"], ["POST", "/api/join"], ["GET", "/api/me"], ["PUT", "/api/me"], ["DELETE", "/api/me"], ["POST", "/api/pair"], ["POST", "/api/pair/claim"], ["POST", "/api/check"], ["GET", "/api/checks"], ["GET", "/api/people"], ["GET", "/api/ws"], ["GET", "/api/face/1/0123456789abcdef"], ["GET", "/api/nothing"], ["GET", "/columbia/api/world"]];
const socket = async (s, first) => { const c = new Client(s, { ping: false }); await c.open(); for (const m of first) c.send(m); await pause(600); const r = { said: c.all.map(m => m.t), closed: c.closed?.code }; c.ws.terminate(); return r; };

test("with a lock", async () => {
    const s = await start({ TRY: "1", TRY_KEY: KEY }), right = { "X-Try-Key": KEY }, admin = "Bearer " + ADMIN;
    const ada = await s.ask("POST", "/api/join", { headers: right, body: { name: "Ada", school: "seas", look: { v: 1, body: 2 }, face: faceFile().toString("base64") } }); assert.equal(ada.status, 201, ada.text); const { token, person } = ada.json, face = `/api/face/${person.id}/${person.look.face}`;
    assert.equal((await s.ask("GET", face, { headers: right })).status, 200, "the face is there, and now in the worker's memory too"); assert.equal((await s.ask("GET", "/api/world", { headers: right })).json.all, 1);
    for (const wrong of [{}, { "X-Try-Key": "" }, { "X-Try-Key": KEY + "x" }, { "X-Try-Key": KEY.slice(0, -1) }, { "X-Try-Key": KEY.toUpperCase() }, { Authorization: "Bearer " + KEY }]) for (const [method, path] of [...EVERY, ["GET", face], ["GET", face + "?key=" + KEY]]) for (const Authorization of [undefined, "Bearer " + token, admin]) {
        const r = await s.ask(method, path, { headers: { ...Authorization && { Authorization }, ...wrong }, ...method === "POST" || method === "PUT" ? { body: { name: "Eve", school: "seas", look: { v: 1, body: 2 } } } : {} }); assert.equal(r.status, 401, `${method} ${path}`); assert.equal(r.text, "", "not a word about why"); assert.equal(r.headers.get("cache-control"), "no-store");
    }
    assert.equal((await s.ask("GET", "/api/me", { token, headers: right })).json.person.name, "Ada", "nobody was changed or deleted meanwhile"); assert.equal((await s.ask("GET", "/api/world", { headers: right })).json.all, 1); assert.match((await s.ask("GET", face, { headers: right })).headers.get("cache-control"), /private/);
    for (const [method, path] of EVERY) assert.notEqual((await s.ask(method, path, { headers: right, token: "x", ...method === "POST" || method === "PUT" ? { body: {} } : {} })).headers.get("content-type"), null, `${method} ${path} answers with the key`);
    const hello = { t: "hello", token }; for (const first of [[hello], [{ ...hello, key: "wrong" }], [{ ...hello, key: [KEY] }], [{ t: "ping", c: 1 }], [{ ...hello, key: "wrong" }, { ...hello, key: KEY }]]) assert.deepEqual((await socket(s, first)).said, [], "a socket without the key hears nothing: " + JSON.stringify(first));
    assert.equal((await socket(s, [hello])).closed, 4003); assert.deepEqual((await socket(s, [{ ...hello, key: KEY }])).said, ["hi"]);
    const pre = await s.ask("OPTIONS", "/api/me"); assert.equal(pre.status, 204); assert.match(pre.headers.get("access-control-allow-headers"), /X-Try-Key/);
});
test("where the key was forgotten, or is a short one, nobody comes in", async () => {
    const [a, b] = await Promise.all([start({ TRY: "1" }), start({ TRY: "1", TRY_KEY: "short" })]); for (const [s, k] of [[a, ""], [a, "x".repeat(24)], [b, "short"]]) for (const [method, path] of EVERY) assert.equal((await s.ask(method, path, { headers: { "X-Try-Key": k } })).status, 401, `${method} ${path}`);
});
test("the live server is as it was", async () => {
    const s = await start({}), { token } = await s.join("Bob"); assert.equal((await s.ask("GET", "/api/world")).status, 200); assert.deepEqual((await socket(s, [{ t: "ping", c: 1 }, { t: "hello", token }])).said, ["pong", "hi"]); assert.equal((await s.ask("OPTIONS", "/api/me")).headers.get("access-control-allow-headers"), "Authorization, Content-Type"); assert.match((await s.ask("GET", "/api/world")).headers.get("cache-control"), /public/);
});
