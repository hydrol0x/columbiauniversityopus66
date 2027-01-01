// A rush on the opening day, in memory and without a network (stand/town.mjs): who gets in, what the 201st sees, and what two hundred people who all walk and speak cost the one object that carries them. CROWD=1 prints the numbers; those of Cloudflare's own machines are others.
// What it does not hold: the runtime's own work for taking in and sending a message, about half a millisecond each with wrangler dev (README.md, "Limits").
import test from "node:test";
import assert from "node:assert/strict";
import { Town } from "./stand/town.mjs"; import { moveBytes } from "./face.mjs"; import { writeVoice } from "../../web/packet.js";
const MOST = 200, say = (...a) => process.env.CROWD && console.log(...a), ms = v => v.toFixed(2) + " ms", mid = a => [...a].sort((x, y) => x - y)[a.length >> 1], most = a => Math.max(...a), name = i => "Guest " + String.fromCharCode(97 + i % 26, 97 + (i / 26 | 0) % 26, 97 + (i / 676 | 0));
const from = i => i % 5 < 2 ? "128.59.0.1" : `203.0.${i >> 8}.${i & 255}`;      // two of five sit behind one address, the network of the university

test("a rush: 200 get in, number 201 is told so kindly, and gets in when one leaves", { timeout: 120000 }, async () => {
    const t = new Town(), here = [], people = [], joins = [], comes = []; try {
        for (let i = 0; i < 260; i++) { let a = performance.now(); people.push(await t.join(name(i), {}, from(i))); joins.push(performance.now() - a); if (i >= MOST) continue; a = performance.now(); const c = await t.enter(people[i].token, { from: from(i), deaf: true }); comes.push(performance.now() - a); assert.equal(c.closed, null, `number ${i + 1} gets in`); here.push(c); }
        assert.equal(t.campus.here.size, MOST); const late = async i => t.enter(people[i].token, { from: from(i) }); const no = await late(201); assert.equal(no.last("no").why, "full"); assert.match(no.last("no").error, /^The campus is full: 200 people are here right now\. Please try again in a few minutes\.$/); assert.equal(no.closed.code, 4003); assert.equal(t.campus.here.size, MOST);
        assert.equal((await t.ask("GET", "/api/me", { token: people[201].token })).status, 200, "the character is kept meanwhile"); assert.ok((await t.enter(people[0].token, { from: from(0) })).last("hi"), "who is here may change windows all the same");
        await here[5].leave(); assert.ok((await late(203)).last("hi"), "one leaves, one comes"); assert.equal((await late(204)).last("no").why, "full"); await t.ask("DELETE", "/api/me", { token: people[7].token }); assert.ok((await late(208)).last("hi"), "a deleted character leaves its place too");
        say(`joining ${ms(mid(joins))}, coming in ${ms(mid(comes))} in the middle, ${ms(most(comes))} at most`);
    } finally { t.end(); }
});

test("four hundred from one address make a character in the same minute, and two hundred come back at once when the line broke", { timeout: 120000 }, async () => {
    const t = new Town(), one = "128.59.0.1", people = []; try {
        for (let i = 0; i < 400; i++) people.push(await t.join(name(i), {}, one)); const S = []; for (const p of people.slice(0, 200)) S.push(await t.enter(p.token, { from: one, deaf: true })); const n = S.filter(s => !s.closed).length; assert.equal(n, 180, "one address gets nine tenths of the places, the rest is for others"); assert.ok((await t.enter(people[300].token, { from: "203.0.113.4" })).last("hi"));
        for (const s of S) await s.leave(1006); const again = []; for (const p of people.slice(0, 179)) again.push(await t.enter(p.token, { from: one, hello: { again: true, seat: "s" }, deaf: true })); assert.ok(again.every(s => !s.closed));
    } finally { t.end(); }
});

test("what a tick costs with two hundred who all walk, and with as many voices as may speak", { timeout: 120000 }, async () => {
    const t = new Town(), S = []; try {
        for (let i = 0; i < MOST; i++) S.push(await t.enter((await t.join(name(i), {}, from(i))).token, { from: from(i), deaf: true })); const { campus } = t; clearTimeout(campus.timer);
        const place = (i, k) => ({ x: -60 + i % 20 * 6 + Math.sin(k / 9 + i), y: -130 + (i / 20 | 0) * 6 + Math.cos(k / 9 + i), z: 42, speed: 28, heading: k * 99 & 65535 });
        const run = async (ticks, speakers) => {      // 200 people send three times a second each, what has come goes out five times a second
            const moves = [], passes = [], voices = []; let n = 0; for (const c of S) c.bytes = c.got = 0; for (let k = 0; k < ticks; k++) {
                let a = performance.now(); for (let j = 0; j < MOST * .6; j++) { const i = n++ % MOST; campus.sockets.get(S[i].ws).room = 20; campus.webSocketMessage(S[i].ws, moveBytes(place(i, k)).buffer); } moves.push(performance.now() - a);
                a = performance.now(); campus.pass(); passes.push(performance.now() - a); if (speakers) { a = performance.now(); for (let q = 0; q < 3.4; q++) for (let i = 0; i < speakers; i++) { const s = S[i * 7 % MOST], p = new Uint8Array(120); p[0] = 88; campus.sockets.get(s.ws).breath = 20; campus.webSocketMessage(s.ws, writeVoice({ first: !k && !q, last: false, number: k * 4 + q & 65535, packets: [p] }).buffer); } voices.push(performance.now() - a); }
                if (k % 10 === 9) await new Promise(r => setTimeout(r)); clearTimeout(campus.timer); campus.timer = null; }
            return { moves, passes, voices, bytes: S.reduce((q, c) => q + c.bytes, 0) / MOST / ticks * 5, got: S.reduce((q, c) => q + c.got, 0) / ticks * 5 };
        };
        await run(50); const walk = await run(200), all = v => mid(v.moves) + mid(v.passes) + (v.voices.length ? mid(v.voices) : 0);
        say(`a tick of 200 ms: 120 places taken in ${ms(mid(walk.moves))}, passed on to 200 ${ms(mid(walk.passes))} (at most ${ms(most(walk.passes))}); ${Math.round(walk.bytes / 1024)} KB a second to each, ${Math.round(walk.got)} messages a second go out`); assert.ok(all(walk) < 40, "a fifth of the time at most: " + ms(all(walk)));
        for (const s of S) await s.send({ t: "voice", on: true, mute: [] }); const limit = campus.voice.most, talk = await run(100, limit); say(`and ${limit} voices: ${ms(mid(talk.voices))} (at most ${ms(most(talk.voices))}); ${Math.round(talk.bytes / 1024)} KB a second to each, ${Math.round(talk.got)} messages a second go out`); assert.ok(all(talk) < 100, "half of the time at most: " + ms(all(talk)));
        const rows = t.sql.written, a = performance.now(); await campus.alarm(); say(`every half minute: ${ms(performance.now() - a)}, ${t.sql.written - rows} rows`); assert.ok(t.sql.written - rows <= MOST + 10);
    } finally { t.end(); }
});

test("a rush in numbers: what one newcomer asks for and has written down", async () => {
    const t = new Town(); try {
        const { person } = await t.join("First"), look = JSON.stringify(person.look); for (let i = 0; i < 1600; i++) t.sql.exec("INSERT INTO people(name, school, look, x, y, z, h, since) VALUES(?, 'cc', ?, 1, 2, 42, 0, ?)", "Person " + i, look, Date.now() / 1000 - i);
        const was = t.sql.written, p = await t.join("Ada"), c = await t.enter(p.token); await c.send(moveBytes({ x: 1 })); await c.leave(); const rows = t.sql.written - was, b = performance.now(); for (let k = 0; k < 20; k++) await t.enter((await t.join(name(k))).token); const each = (performance.now() - b) / 20; say(`joining, coming in and leaving: about ${rows} rows without their indexes; with 1,600 characters ${ms(each)} each, the list has ${Math.round(JSON.stringify(c.last("hi")).length / 1024)} KB`); assert.ok(each < 60);
    } finally { t.end(); }
});
