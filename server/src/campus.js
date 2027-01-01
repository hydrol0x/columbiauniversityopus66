// The one object that knows everybody: accounts, faces and last places in its SQLite database, who is here now in its memory.
// Sockets are accepted so that the object can sleep while they stay open ("hibernation"). It then forgets all of its memory, so what is needed
// about a socket is also written on the socket itself (its attachment), and the constructor puts the rest together again.
import { DurableObject } from "cloudflare:workers";
import { createHash, randomBytes, randomInt, timingSafeEqual } from "node:crypto";
import { fits, locked } from "./key.js";
import { HEAD_MOST, LITE_MOST, Refusal, RESULT_MOST, checkFace, checkFault, checkLook, checkName, checkResult, checkSchool, isFault, isHead, liteOf, readMove, withoutMove, writeMoves } from "./check.js";
import { readOut, writeOuts } from "./out.js";
import { PERSON, placeOf, PLATE, readHands, readUse, SEAT, writeHands, writeUses } from "./use.js";
import { PLATES } from "./things.js";
import { Chat } from "./chat.js";
import { Voice } from "./voice.js";
import { Brake } from "./brake.js";
import { KIND as VOICE } from "../../web/packet.js";

const OTHERS = 1500;                  // how many of those who are not here a newcomer is told of
const WAITING = 500, WAITING_EACH = 150;     // sockets that have not said who they are, and how many of them from one address
const HELLO = 30;      // seconds they have for it. A slow machine that is still at its first pictures, of seconds each, comes to it late; with 9 it was thrown out again and again
const BODY_MOST = (HEAD_MOST + LITE_MOST) * 4 / 3 + 8192 /* a whole head and its light copy in base64 */, TEXT_MOST = 2048, ANY_MOST = 65536;
const START = [0, -98, 41.6, 1.5708];      // College Walk, looking at Low Library: where somebody is who never set foot on the campus
const ROOM = 4.5e9;                   // bytes; the free plan has 5 GB in all
const REACH = 4, APART = .5, OPENS = 10000, WAITS = 5000, FROM_ME = 300, SEEN = 250;      // metres: from how far a thing may be used, and how near to each other two may sit; ms: how long a door button holds its door, and a raised hand waits for the other one
const DAY = 86400, STRANGERS = 2, A_WHILE = 30;      // days: after how many an account is forgotten that never came to the campus, and how long everybody is kept even when there is no room left

const SCHEMA = `
CREATE TABLE IF NOT EXISTS people(id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL, school TEXT NOT NULL, look TEXT NOT NULL, online INTEGER NOT NULL DEFAULT 0, x REAL, y REAL, z REAL, h REAL, since REAL NOT NULL);
CREATE INDEX IF NOT EXISTS people_online ON people(id) WHERE online = 1;
CREATE INDEX IF NOT EXISTS people_since ON people(since);
CREATE INDEX IF NOT EXISTS people_never ON people(since) WHERE x IS NULL;
CREATE TABLE IF NOT EXISTS faces(person INTEGER PRIMARY KEY, hash TEXT NOT NULL, data BLOB NOT NULL);
CREATE TABLE IF NOT EXISTS tokens(hash TEXT PRIMARY KEY, person INTEGER NOT NULL, made REAL NOT NULL) WITHOUT ROWID;
CREATE INDEX IF NOT EXISTS tokens_person ON tokens(person);
CREATE TABLE IF NOT EXISTS codes(hash TEXT PRIMARY KEY, person INTEGER NOT NULL, until REAL NOT NULL) WITHOUT ROWID;
CREATE TABLE IF NOT EXISTS gates(k TEXT PRIMARY KEY, room REAL NOT NULL, at REAL NOT NULL) WITHOUT ROWID;
CREATE TABLE IF NOT EXISTS counts(k TEXT PRIMARY KEY, n INTEGER NOT NULL) WITHOUT ROWID;
CREATE TABLE IF NOT EXISTS joins(once TEXT PRIMARY KEY, person INTEGER NOT NULL, at REAL NOT NULL) WITHOUT ROWID;
CREATE TABLE IF NOT EXISTS salts(day INTEGER PRIMARY KEY, salt TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS checks(id INTEGER PRIMARY KEY AUTOINCREMENT, day INTEGER NOT NULL, data TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS faults(id INTEGER PRIMARY KEY AUTOINCREMENT, day INTEGER NOT NULL, data TEXT NOT NULL);`;

const sha = text => createHash("sha256").update(text).digest("hex");
export const same = (a, b) => timingSafeEqual(createHash("sha256").update(a).digest(), createHash("sha256").update(b).digest());
const json = (status, body, headers) => Response.json(body, { status, headers: { "Cache-Control": "no-store", ...headers } });
const oldFace = (id, { face, lite }, now = {}) => { const gone = [face && face !== now.face && `/api/face/${id}/${face}`, lite && lite !== now.lite && `/api/lite/${id}/${lite}`].filter(Boolean); return gone.length ? { "X-Old-Face": gone.join(" ") } : undefined; };      // for src/index.js, which takes them out of the caches
const round = v => Math.round(v * 1000) / 1000, seconds = () => Date.now() / 1000;
// The part of an address that says whose it is: one household has a whole /64 of the newer kind.
export function household(ip) { if (!ip.includes(":")) return ip; const [a, b] = ip.split("::"), head = a.split(":"); if (b !== undefined) while (head.length < 4) head.push("0"); return head.slice(0, 4).join(":"); }
const bearer = request => /^Bearer (\S{1,200})$/.exec(request.headers.get("Authorization") || "")?.[1] || "";

const UNDER_WAY = 24 << 20, OF_ONE = 16 << 20, STILL = 20e3, IN_ALL = 90e3;      // bytes, bytes, ms, ms
let underWay = 0;      // of all bodies that are being read: many that begin and never end must not fill the memory of this one object
const underWayOf = new Map();      // the same for each address, so that one alone cannot take the room of all the others
async function readJson(request, most = BODY_MOST) {
    const parts = [], who = household(request.headers.get("X-From") || "local"); let n = 0; const from = request.body?.getReader(), until = Date.now() + IN_ALL;
    if (from) try {
        for (;;) {
            let t; const wait = Math.min(STILL, until - Date.now()), late = new Promise((_, no) => { t = setTimeout(() => no(new Refusal(408, "That took too long to arrive. Please try again.")), Math.max(0, wait)); });
            let r; try { r = await Promise.race([from.read(), late]); } finally { clearTimeout(t); } if (r.done) break;
            n += r.value.length; underWay += r.value.length; const mine = (underWayOf.get(who) || 0) + r.value.length; underWayOf.set(who, mine); if (n > most) throw new Refusal(413, "That is too large."); if (underWay > UNDER_WAY || mine > OF_ONE) throw new Refusal(503, "Many people are coming in at this moment. Please try again in a few seconds.", { "Retry-After": "5" }); parts.push(r.value);
        }
    } catch (e) { from.cancel().catch(() => { }); throw e; } finally { underWay -= n; const left = (underWayOf.get(who) || 0) - n; if (left > 0) underWayOf.set(who, left); else underWayOf.delete(who); }
    try { const v = JSON.parse(Buffer.concat(parts).toString("utf8")); if (v && typeof v === "object" && !Array.isArray(v)) return v; } catch { }
    throw new Refusal(400, "The server did not understand that. Please reload the page.");
}

export class Campus extends DurableObject {
    constructor(ctx, env) {
        super(ctx, env); this.sql = ctx.storage.sql;
        this.most = +env.MOST_ONLINE || 200; this.beat = +env.BEAT || 30; this.silence = +env.SILENCE || 75; this.results = +env.RESULTS || 5000;      // seconds, and how many results of "Test this device" are kept, the newest; only the tests set these and the next two. 75: a page in a hidden tab gets to send its ping only once a minute
        this.room = +env.ROOM || ROOM; this.day = +env.DAY || DAY; this.keep = +env.KEEP_DAYS || 365;      // KEEP_DAYS (wrangler.toml): who has not been here for so long is forgotten
        this.sockets = new Map();      // socket -> {ws, id: 0 until it said hello, heard, ...}
        this.here = new Map();         // id -> the same, of those who are online
        this.people = new Map();       // id -> person as in docs/ONLINE.md; all who are online, the others once somebody asks
        this.complete = false;         // whether the others are in there
        this.moved = new Set(); this.outs = new Set(); this.timer = null; this.sent = 0; this.quicks = new Map(); this.pressed = new Map();      // pressed: what has been pressed and runs out by itself, by kind and place -> {kind, state, a, b, c, who, since}
        this.handed = new Set(); this.hander = null;
        this.sql.exec(SCHEMA); this.widen(); this.chat = new Chat(this); this.voice = new Voice(this); this.brake = new Brake(this); this.all = this.sql.exec("SELECT n FROM counts WHERE k = 'people'").toArray()[0]?.n ?? this.count();      // counted once in the life of the database: reading rows is what the free plan is strict about
        for (const ws of ctx.getWebSockets()) { const s = this.follow(ws, ws.deserializeAttachment()); if (s.id) this.here.set(s.id, s); }
        // Whoever is written down as online but has no socket was cut off when the object stopped: they are logged out now.
        for (const p of this.load("WHERE online = 1")) { const s = this.here.get(p.id); if (!s) this.leave(p.id); else { if (s.place) [p.x, p.y, p.z, p.h] = s.place; if (s.find) p.find = true; } }
    }

    // ---- people ----

    count(more) {      // how many characters there are, those who are not here included
        this.all = more ? this.all + more : this.sql.exec("SELECT count(*) AS n FROM people").one().n;
        this.sql.exec("INSERT OR REPLACE INTO counts(k, n) VALUES('people', ?)", this.all); return this.all;
    }

    load(where, ...args) {
        return this.sql.exec(`SELECT id, name, school, look, online, x, y, z, h, since FROM people ${where}`, ...args).toArray().map(r => {
            const had = this.people.get(r.id); if (had) return had;
            const p = { ...r, look: JSON.parse(r.look), online: !!r.online }; if (r.x === null) [p.x, p.y, p.z, p.h] = START; this.people.set(p.id, p); return p;      // no place: has never been here
        });
    }
    person(id) { return this.people.get(id) || this.load("WHERE id = ?", id)[0]; }
    everybody() {
        if (!this.complete) { this.load("ORDER BY since DESC LIMIT ?", OTHERS + this.most); this.complete = true; }
        const on = [], off = []; for (const p of this.people.values()) (p.online ? on : off).push(p);
        off.sort((a, b) => b.since - a.since); for (const p of off.splice(OTHERS)) this.people.delete(p.id);
        return [...on, ...off];
    }
    whose(token) {      // -> person, or undefined
        if (typeof token !== "string" || !/^[A-Za-z0-9_-]{43}$/.test(token)) return;
        const hash = sha(token), [row] = this.sql.exec("SELECT hash, person FROM tokens WHERE hash = ?", hash).toArray();
        return row && same(row.hash, hash) ? this.person(row.person) : undefined;
    }
    me(request) { const p = this.whose(bearer(request)); if (!p) throw new Refusal(401, "This character no longer exists. Please make a new one."); return p; }
    newToken(id) {
        const token = randomBytes(32).toString("base64url");
        this.sql.exec("INSERT INTO tokens(hash, person, made) VALUES(?, ?, ?)", sha(token), id, seconds());
        this.sql.exec("DELETE FROM tokens WHERE person = ?1 AND hash NOT IN (SELECT hash FROM tokens WHERE person = ?1 ORDER BY made DESC LIMIT 10)", id);      // ten devices are enough
        return token;
    }
    // The light copy lies in the same row as its head: there is no way to change or delete the one without the other, not even for a server from before that knows nothing of it. A table from before gets the two columns, and nothing in it changes
    widen() { if (!this.sql.exec("SELECT 1 FROM pragma_table_info('faces') WHERE name = 'lite'").toArray().length) this.ctx.storage.transactionSync(() => { this.sql.exec("ALTER TABLE faces ADD COLUMN liteHash TEXT"); this.sql.exec("ALTER TABLE faces ADD COLUMN lite BLOB"); }); }
    liteHash(id) { return this.sql.exec("SELECT liteHash FROM faces WHERE person = ?", id).toArray()[0]?.liteHash ?? null; }      // what the row says and not what the look says: a server from before may have written the one without the other
    keepFace(id, face, lite) {
        if (face) this.sql.exec("INSERT OR REPLACE INTO faces(person, hash, data, liteHash, lite) VALUES(?, ?, ?, ?, ?)", id, face.hash, face.data, lite?.hash ?? null, lite?.data ?? null); else this.sql.exec("DELETE FROM faces WHERE person = ?", id);
    }
    remove(id) {
        this.ctx.storage.transactionSync(() => {
            for (const t of ["tokens", "codes", "faces", "joins"]) this.sql.exec(`DELETE FROM ${t} WHERE person = ?`, id);
            if (this.sql.exec("DELETE FROM people WHERE id = ? RETURNING id", id).toArray().length) this.count(-1); this.sql.exec("DELETE FROM gates WHERE k IN (?, ?, ?)", "me:" + id, "pair:" + id, "report:" + id); this.chat.remove(id);
        });
        const s = this.here.get(id); this.here.delete(id); this.people.delete(id); this.moved.delete(id);
        if (s) this.end(s, 4005, { t: "bye", why: "deleted" });
        this.tell({ t: "gone", id });
    }

    // Once an hour. The disk is not for ever, and nobody should find their face on a campus that they left years ago. When nearly everything is full those who left longest ago make room.
    forget(now = seconds()) {
        const some = (which, days) => this.sql.exec(`SELECT id FROM people WHERE ${which} AND online = 0 AND since < ? ORDER BY since LIMIT 200`, now - days * this.day).toArray().map(r => r.id);
        this.forgot = now; for (const id of new Set([...some("x IS NULL", STRANGERS), ...some("true", this.keep), ...(this.sql.databaseSize > this.room * .95 ? some("true", A_WHILE) : [])])) this.remove(id);
    }

    // ---- how often ----

    // A bucket that holds `most` tries and fills up again at `each` seconds a try. Kept in the database: memory is gone after a short sleep.
    gate(k, most, each, words) {
        const now = seconds(), [g] = this.sql.exec("SELECT room, at FROM gates WHERE k = ?", k).toArray(), room = Math.min(most, g ? g.room + (now - g.at) / each : most);
        if (room < 1) throw new Refusal(429, words, { "Retry-After": String(Math.ceil((1 - room) * each)) });
        this.sql.exec("INSERT OR REPLACE INTO gates(k, room, at) VALUES(?, ?, ?)", k, room - 1, now);
    }
    // The same for what happens so often that writing it down would cost more than it saves: in memory only, and gone after a sleep, but nobody sleeps while somebody keeps knocking. True when it was too often.
    quick(k, most, each) {
        const now = seconds(), g = this.quicks.get(k), room = Math.min(most, g ? g.room + (now - g.at) / each : most); if (room < 1) return true;
        this.quicks.set(k, { room: room - 1, at: now, full: now + (most - room + 1) * each }); return false;
    }
    // Addresses are never written down, only a hash that is another one every day.
    from(request) {
        return sha(this.salt() + household(request.headers.get("X-From") || "local")).slice(0, 24);
    }
    salt() {      // of today. With yesterday's go all the gates: nobody could find their own again
        const day = Math.floor(seconds() / DAY), [row] = this.sql.exec("SELECT salt FROM salts WHERE day = ?", day).toArray(); if (row) return row.salt;
        const salt = randomBytes(16).toString("hex"); this.sql.exec("DELETE FROM gates"); this.sql.exec("DELETE FROM salts"); this.sql.exec("INSERT INTO salts(day, salt) VALUES(?, ?)", day, salt); return salt;
    }

    // ---- HTTP ----

    async fetch(request) {
        this.voice.count(false); try { return await this.answer(request, new URL(request.url).pathname); }
        catch (e) {
            if (e instanceof Refusal) return json(e.status, { error: e.message }, e.headers);
            console.error(e); return json(500, { error: "Something went wrong on our side. Please try again." });
        }
    }
    async answer(request, path) {
        const what = request.method + " " + path; let m;
        switch (what) {
            case "GET /api/ws": return this.accept(request);
            case "POST /api/join": return this.join(request);
            case "GET /api/me": return json(200, { person: this.me(request) });
            case "PUT /api/me": return this.change(request);
            case "DELETE /api/me": return this.delete(this.me(request));
            case "POST /api/pair": return this.pair(request);
            case "POST /api/pair/claim": return this.claim(request);
            case "POST /api/check": return this.result(request);
            case "GET /api/checks": this.admin(request); return json(200, { checks: this.received("checks"), faults: this.received("faults") });
            case "GET /api/world": return json(200, { online: this.here.size, all: this.all, lite: 1 /* it takes light copies of heads */, ...this.brake.closed.size ? { closed: [...this.brake.closed] } : {} });      // for the door: a few bytes, and no row is read
            case "POST /api/report": return json(201, await this.chat.report(this.me(request), () => readJson(request, 32768)));
            case "GET /api/reports": this.admin(request); return json(200, { reports: this.chat.reports() });
            case "DELETE /api/reports": this.admin(request); return json(200, this.chat.dropReports());
            case "GET /api/brake": this.admin(request); return json(200, this.brake.state());
            case "POST /api/brake": this.admin(request); return json(200, this.brake.set(await readJson(request, 1024)));
            case "POST /api/hook": this.admin(request); return json(200, await this.brake.send("Campus: this is a test. Word of new reports will come here."));
            case "GET /api/usage": this.admin(request); return json(200, { limit: this.voice.day, days: this.voice.days() });
            case "GET /api/lines": this.admin(request); return json(200, { lines: this.chat.kept() });
            case "GET /api/people": this.admin(request); return json(200, { online: this.here.size, people: this.everybody() });
        }
        if (request.method === "GET" && (m = /^\/api\/(face|lite)\/([1-9]\d{0,11})\/([0-9a-f]{16})$/.exec(path))) {      /* one spelling for each: with noughts in front it would lie in the caches a second time, where nobody clears it */
            const [row] = this.sql.exec(m[1] === "lite" ? "SELECT lite AS data FROM faces WHERE person = ? AND liteHash = ?" : "SELECT data FROM faces WHERE person = ? AND hash = ?", +m[2], m[3]).toArray();
            if (!row) throw new Refusal(404, "There is no such picture.");
            return new Response(row.data, { headers: { "Content-Type": "application/octet-stream" } });
        }
        if (request.method === "DELETE" && (m = /^\/api\/person\/(\d{1,12})$/.exec(path))) {
            this.admin(request); const p = this.person(+m[1]); if (!p) throw new Refusal(404, "There is nobody with this number."); return this.delete(p);
        }
        if ((m = /^(DELETE|POST) \/api\/(reports|lines|silence)\/(\d{1,16})$/.exec(what)) && (m[1] === "DELETE" || m[2] === "silence")) {      // the owner's tools
            this.admin(request); const n = +m[3]; if (m[2] === "reports") return json(200, this.chat.dropReports(n)); if (m[2] === "lines") return json(200, this.chat.unsay(n));
            if (!this.person(n)) throw new Refusal(404, "There is nobody with this number."); return json(200, m[1] === "POST" ? this.chat.silence(n, (await readJson(request, 1024)).minutes) : this.chat.unsilence(n));
        }
        throw new Refusal(404, "There is nothing here.");
    }
    delete({ id, look }) { const lite = this.liteHash(id); this.remove(id); return json(200, { gone: id }, oldFace(id, { face: look.face, lite })); }
    admin(request) {      // ten wrong keys from one address, then one a minute: the right one still gets in
        const key = this.env.ADMIN_KEY || ""; if (key.length >= 16 && same(bearer(request), key)) return; if (this.quick("admin:" + this.from(request), 10, 60)) throw new Refusal(429, "Too many wrong keys. Please wait a minute.", { "Retry-After": "60" }); throw new Refusal(403, "That is not allowed.");
    }
    // How it ran on somebody's device, or what went wrong there: only what checkResult and checkFault let through, and the day. Nothing says who sent it. Each has a table of its own, so that many of the one never push out the other.
    received(table) { return this.sql.exec(`SELECT id, day, data FROM ${table} ORDER BY id DESC`).toArray().map(r => ({ id: r.id, day: new Date(r.day * 86400000).toISOString().slice(0, 10), ...JSON.parse(r.data) })); }
    async result(request) {
        const from = this.from(request), b = await readJson(request, RESULT_MOST), table = isFault(b) ? "faults" : "checks", data = JSON.stringify(isFault(b) ? checkFault(b) : checkResult(b));
        this.gate("check:" + from, 20, 60, "Many results have just come from where you are. Please try again in a minute.");
        this.ctx.storage.transactionSync(() => { const { id } = this.sql.exec(`INSERT INTO ${table}(day, data) VALUES(?, ?) RETURNING id`, Math.floor(seconds() / 86400), data).one(); this.sql.exec(`DELETE FROM ${table} WHERE id <= ?`, id - this.results); });
        return json(201, { ok: true });
    }
    // To look through a head takes this one object, in which everybody walks, some 3 ms, at worst 10. How long it took cannot be measured here (the clock stands still while a program works), so they are counted:
    // a hundred and fifty at once from one address, a lecture hall, then two a second; a few more from all together, then twenty a second, at worst a fifth of the time.
    lookThrough(face, body, from) {
        if (typeof face === "string" && face.startsWith("SEVBRA" /* HEAD; the older kind is a glance */) && (this.quick("face:" + from, 150, .5) || this.quick("faces", 160, .05))) throw new Refusal(429, "Many new characters are coming in at this moment. Please try again in a few seconds.", { "Retry-After": "5" });
        return checkFace(face, body);
    }
    async join(request) {
        const from = this.from(request), b = await readJson(request);
        const name = checkName(b.name), school = checkSchool(b.school), look = checkLook(b.look);
        // The page asks again when an answer got lost on the way: the same `once` is the same character.
        const once = typeof b.once === "string" && /^[0-9a-f]{16,64}$/.test(b.once) ? sha(b.once) : null, [had] = once ? this.sql.exec("SELECT person FROM joins WHERE once = ?", once).toArray() : [];
        if (had && this.person(had.person)) return json(201, { token: this.newToken(had.person), person: this.person(had.person) });
        this.brake.joining(); if (b.face != null) this.brake.photo();
        this.gate("join:" + from, 400, 3, "Many people have just joined from where you are. Please try again in a minute.");      // a whole dormitory, or the network of a university, shares one address
        this.gate("joins:" + from, 3000, this.day / 3000, "Very many people have joined from where you are today. Please try again tomorrow.");
        if (b.face != null) this.gate("heads:" + from, 1200, this.day / 1200, "Very many photos have come from where you are today. Please choose another character for now, and add your photo tomorrow.");      // these are what fills the disk: half a megabyte each
        if (this.sql.databaseSize > this.room) this.forget(); if (this.sql.databaseSize > this.room) throw new Refusal(503, "The campus has no room for new people at the moment.");
        const face = b.face == null ? null : this.lookThrough(b.face, look.body, from), lite = liteOf(b.lite, face); if (face) look.face = face.hash; if (lite) look.lite = lite.hash;
        const { id, token } = this.ctx.storage.transactionSync(() => {
            const { id } = this.sql.exec("INSERT INTO people(name, school, look, since) VALUES(?, ?, ?, ?) RETURNING id", name, school, JSON.stringify(look), seconds()).one();
            if (face) this.keepFace(id, face, lite); if (once) this.sql.exec("INSERT INTO joins(once, person, at) VALUES(?, ?, ?)", once, id, seconds());
            return { id, token: this.newToken(id) };
        }); this.count(1); this.chat.joined(id, b.mark);
        return json(201, { token, person: this.person(id) });
    }
    async change(request) {
        const { id } = this.me(request); if (this.quick("change:" + this.from(request), 300, 1)) throw new Refusal(429, "Many changes have just come from where you are. Please wait a moment.", { "Retry-After": "5" });      // everybody is told of each
        const b = await readJson(request), p = this.person(id);      // again: they may have been deleted while the rest was on its way
        if (!p) throw new Refusal(401, "This character no longer exists. Please make a new one.");
        const name = "name" in b && b.name !== p.name ? checkName(b.name) : p.name /* one they have already stays theirs, whatever the rules are today */, school = "school" in b ? checkSchool(b.school) : p.school, look = "look" in b ? checkLook(b.look) : { ...p.look };
        if (b.face != null) this.brake.photo();
        if (name !== p.name && this.chat.hush(id)?.until > Date.now()) throw new Refusal(403, "You cannot change your name while you cannot write.");
        this.gate("me:" + id, 30, 20, "That was a lot of changes. Please wait a moment.");
        if (b.face != null && this.sql.databaseSize > this.room) throw new Refusal(503, "The campus has no room for new pictures at the moment.");
        const face = b.face == null ? null : this.lookThrough(b.face, look.body, this.from(request)), lite = liteOf(b.lite, face);
        // An old face fits one body only: with another body and no new face it goes. A whole head sits on all of them.
        const keep = !("face" in b) && (look.body === p.look.body || !!p.look.face && this.sql.exec("SELECT substr(data, 1, 5) AS kind FROM faces WHERE person = ?", id).toArray().some(r => isHead(r.kind)));
        const old = { face: p.look.face, lite: this.liteHash(id) }; look.face = face ? face.hash : keep ? old.face : null; delete look.lite; const has = face ? lite?.hash : keep ? old.lite : null; if (has) look.lite = has;
        this.ctx.storage.transactionSync(() => {
            if (!keep) this.keepFace(id, face, lite);
            this.sql.exec("UPDATE people SET name = ?, school = ?, look = ? WHERE id = ?", name, school, JSON.stringify(look), id);
        });
        Object.assign(p, { name, school, look }); this.tell({ t: "look", p }, id);
        return json(200, { person: p }, oldFace(id, old, look));
    }
    pair(request) {
        const { id } = this.me(request); this.gate("pair:" + id, 10, 60, "Please wait a minute before you ask for another code.");
        const code = Array.from({ length: 8 }, () => "ABCDEFGHJKLMNPQRSTUVWXYZ"[randomInt(24)]).join("");      // without I and O, which look like digits
        this.sql.exec("DELETE FROM codes WHERE person = ? OR until < ?", id, seconds());
        this.sql.exec("INSERT INTO codes(hash, person, until) VALUES(?, ?, ?)", sha(code), id, seconds() + 600);
        return json(200, { code });
    }
    async claim(request) {
        this.gate("claim:" + this.from(request), 60, 30, "Too many codes were tried from where you are. Please wait a minute.");
        const b = await readJson(request), code = typeof b.code === "string" ? b.code.slice(0, 40).toUpperCase().replace(/[^A-Z]/g, "") : "";
        const [row] = this.sql.exec("DELETE FROM codes WHERE hash = ? RETURNING person, until", sha(code)).toArray(), p = row && row.until > seconds() && this.person(row.person);
        if (!p) throw new Refusal(404, "This code is not right, or it is older than ten minutes.");
        return json(200, { token: this.newToken(p.id), person: p });
    }

    // ---- sockets ----

    follow(ws, attached) {
        const s = { ws, id: 0, from: "", seat: "", heard: Date.now(), place: null, dirty: false, use: false, out: false, hands: 0, since: 0, hold: null, find: false, chat: false, voice: false, ears: [], ...attached, deaf: null, thing: null, turns: 12, turned: Date.now(), room: 40, filled: Date.now(), over: 0, bad: 0, move: null, at: 0, presses: 5, pressed: Date.now(), offer: null };
        this.sockets.set(ws, s); return s;
    }
    note(s) { try { s.ws.serializeAttachment({ id: s.id, from: s.from, seat: s.seat, heard: s.heard, place: s.place, dirty: s.dirty, use: s.use, out: s.out, hands: s.hands, since: s.since, hold: s.hold, find: s.find, chat: s.chat, voice: s.voice, ears: s.ears }); } catch { } }
    say(s, message) { try { s.ws.send(typeof message === "string" || message instanceof Uint8Array ? message : JSON.stringify(message)); } catch { } }      // a dead one is noticed by its close or its silence
    tell(message, except) { message = JSON.stringify(message); for (const [id, s] of this.here) if (id !== except) this.say(s, message); }
    // Forgets the socket first, so that its closing is not taken for somebody logging out.
    end(s, code, message) { if (message) this.say(s, message); s.id = 0; this.note(s); this.sockets.delete(s.ws); try { s.ws.close(code, message?.why); } catch { } }
    async wake(after) { const at = Date.now() + after * 1000, set = await this.ctx.storage.getAlarm(); if (set === null || set > at) await this.ctx.storage.setAlarm(at); }

    async accept(request) {
        const from = this.from(request); if (this.quick("ws:" + from, 600, .33)) throw new Refusal(429, "Too many connections have just come from where you are. Please try again in a minute.", { "Retry-After": "10" });
        const waiting = [...this.sockets.values()].filter(s => !s.id);
        if (waiting.length >= WAITING || waiting.filter(s => s.from === from).length >= WAITING_EACH) throw new Refusal(503, "The campus is very busy. Please try again in a moment.");
        const { 0: theirs, 1: ours } = new WebSocketPair(); this.ctx.acceptWebSocket(ours); this.note(this.follow(ours, { from }));
        await this.wake(HELLO + .5); return new Response(null, { status: 101, webSocket: theirs });
    }
    async webSocketMessage(ws, data) {
        const s = this.sockets.get(ws), now = Date.now(); if (!s) return;
        this.voice.count(true); if ((typeof data === "string" ? data.length : data.byteLength) > ANY_MOST) return this.shut(s, 1009, "nonsense");
        if (s.id && this.voice.on && typeof data !== "string" && data.byteLength > 1 && new Uint8Array(data, 0, 1)[0] === VOICE) return this.voice.packet(s, data, now);      // has a measure of its own: who speaks can still walk and write. Before the next line, which goes by the length alone
        if (s.id && s.out && typeof data !== "string" && data.byteLength === 24) return this.outside(s, data, now);      // has a measure of its own: ten a second beside those of walking
        // Half as much again as the page sends at most, which is less in a crowd (docs/ONLINE.md): 15 a second, 5 with 200 online. What is over is dropped, and who goes on with it is shown out.
        s.room = Math.min(40, s.room + (now - s.filled) * Math.min(15, 900 / this.here.size + 1) / 1000); s.filled = now;
        if (s.room < 1) { if (++s.over > 100) this.shut(s, 1008, "flood"); return; }
        s.room--; if (s.room > 30) s.over = 0;
        if (typeof data !== "string") {
            const m = s.id && data.byteLength === 20 ? readMove(data) : null;
            if (m) return this.move(s, m, now); if (m === false) return;
            const hands = s.id && s.use ? readHands(data) : null, use = s.id && s.use && hands === null ? readUse(data) : null;
            if (hands !== null) this.hands(s, hands, now); else if (use) this.uses(s, use, now); else this.bad(s);
            return;
        }
        let m; if (data.length <= TEXT_MOST) try { m = JSON.parse(data); } catch { }
        if (m?.t === "hello" && !s.id) await this.hello(s, m);
        else if (m?.t === "ping" && (s.id || !locked(this.env))) {
            if (s.id) { s.heard = now; this.note(s); }      // who has not said who they are does not stay by it
            this.say(s, { t: "pong", c: Number.isFinite(m.c) ? m.c : 0, now: now / 1000 });
        } else if (m?.t === "find" && s.id && s.use) this.find(s, m.on === true); else if (s.id && (m?.t === "say" || m?.t === "dm") && s.chat) this.chat.say(s, m, now); else if (s.id && m?.t === "chat") this.chat.turn(s, m.on === true); else if (s.id && m?.t === "voice") this.voice.turn(s, m, now); else this.bad(s);
    }
    bad(s) { if (++s.bad > 20) this.shut(s, 1008, "nonsense"); }
    shut(s, code, why) { const id = s.id; this.end(s, code, { t: "bye", why }); if (id) this.leave(id, s); }
    webSocketClose(ws, code) { this.closed(ws); try { ws.close(code === 1005 || code === 1006 || code === 1015 ? 1000 : code); } catch { } }
    webSocketError(ws) { this.closed(ws); }
    closed(ws) { const s = this.sockets.get(ws); this.sockets.delete(ws); if (s?.id && this.here.get(s.id) === s) this.leave(s.id, s); }

    async hello(s, { token, seat, again, use, find, out, chat, key }) {
        if (!fits(this.env, key)) return this.end(s, 4003);
        const p = this.whose(token), old = p && this.here.get(p.id);
        if (!p) return this.end(s, 4003, { t: "no", why: "account", error: "This character no longer exists. Please make a new one." });
        if (this.quick("hello:" + p.id, 20, 3)) return this.end(s, 4004, { t: "bye", why: "flood" });      // each time costs a list of everybody
        // The last tenth of the places is not for those who come from an address that has half of them already: one machine alone cannot fill the campus, and a university behind one address gets nearly all of it.
        const crowd = this.here.size >= this.most * .9 && [...this.here.values()].filter(o => o.from === s.from).length >= this.most / 2;
        if (!old && (this.here.size >= this.most || crowd)) return this.end(s, 4003, { t: "no", why: "full", error: `The campus is full: ${this.here.size} people are here right now. Please try again in a few minutes.` });
        s.seat = typeof seat === "string" ? seat.slice(0, 16) : "";      // which window it is. One that connects again by itself, after a sleep perhaps, does not throw out the one that its player uses now
        if (old && again === true && s.seat && old.seat && old.seat !== s.seat) return this.end(s, 4001, { t: "bye", why: "elsewhere" });
        if (old) { this.letGo(old); this.putAway(old, p.id); if (old.voice) this.voice.off(old); s.ears = old.ears; s.place = old.place; s.dirty = old.dirty; this.moved.delete(p.id); this.end(old, 4001, { t: "bye", why: "elsewhere" }); }      // another window: they never left
        s.id = p.id; s.use = use === 1; s.out = s.use && out === 1; s.chat = chat === 1; s.heard = Date.now(); s.find = s.use && find === true; if (s.find) p.find = true; else delete p.find; if (old?.hands) { s.hands = old.hands; this.hands(s, 0, Date.now()); } this.here.set(p.id, s); this.note(s);
        if (!old) { p.online = true; p.since = seconds(); this.sql.exec("UPDATE people SET online = 1, since = ? WHERE id = ?", p.since, p.id); }
        this.say(s, { t: "hi", you: p, now: seconds(), people: this.everybody().filter(o => o !== p), use: 1, out: 1, chat: 1, ...this.voice.on ? { voice: 1 } : {} }); if (s.use) this.catchUp(s); if (s.chat) this.chat.past(s);
        if (!old) this.tell({ t: "in", p }, p.id); else this.tellUsers(JSON.stringify({ t: "find", id: p.id, on: !!p.find }), p.id);
        await this.wake(this.beat);
    }
    leave(id, s) {
        const p = this.person(id); this.here.delete(id); this.moved.delete(id); this.voice.speaking.delete(id); if (s) this.letGo(s, id), this.putAway(s, id); if (!p) return; delete p.find;
        if (s?.place) [p.x, p.y, p.z, p.h] = s.place;
        p.online = false; p.since = seconds();
        this.sql.exec("UPDATE people SET online = 0, since = ?, x = ?, y = ?, z = ?, h = ? WHERE id = ?", p.since, p.x, p.y, p.z, p.h, id);
        this.tell({ t: "out", p });
    }

    // ---- movement ----

    // ms between two messages about who moved: everybody gets each of them, so a crowd gets fewer
    get every() { return Math.max(100, this.here.size); }
    move(s, m, now) {
        const p = this.person(s.id); if (!p) return;
        s.move = m; s.at = s.heard = now; s.dirty = true;
        s.place = [p.x, p.y, p.z, p.h] = [round(m.x), round(m.y), round(m.z), round(m.heading / 65536 * 2 * Math.PI)];
        if (s.hold) {      // the word that they got up was lost: who was seen seated and is not any more, or is somewhere else. How long sitting down takes says nothing: a very slow device needs a minute for it
            const [x, y] = placeOf(s.hold.a, s.hold.b, s.hold.c); if (m.state & 16) s.hold.sat = true; else if (Math.hypot(m.x - x, m.y - y) > 2 || (s.hold.sat && now - s.hold.since > 4000)) this.letGo(s);
        }
        this.note(s);
        this.moved.add(s.id); const wait = this.sent + this.every - now;
        if (this.timer === null) this.timer = setTimeout(() => this.pass(), Math.max(0, wait)); else if (wait < -50) this.pass();      // under load a timer comes late
    }
    // What flies or rolls beside its owner, at most ten times a second; it goes to who is near it, with the next message about who moved. Whoever hears nothing of it for six seconds takes it away: so its page says every two seconds that it still stands there.
    outside(s, data, now) {
        s.turns = Math.min(12, s.turns + (now - s.turned) * Math.min(11, 700 / this.here.size + 1) / 1000); s.turned = now; if (s.turns < 1) { if (++s.over > 100) this.shut(s, 1008, "flood"); return; } s.turns--;
        const t = readOut(data); if (t === null) return this.bad(s); if (t === false) return; if (!t.kind) return this.putAway(s);
        if (!s.place || Math.hypot(t.x - s.place[0], t.y - s.place[1]) > FROM_ME) return; s.thing = { ...t, id: s.id }; this.outs.add(s.id);
        const wait = this.sent + this.every - now; if (this.timer === null) this.timer = setTimeout(() => this.pass(), Math.max(0, wait)); else if (wait < -50) this.pass();
    }
    putAway(s, id = s.id) { if (!s.thing) return; s.thing = null; this.outs.delete(id); const gone = writeOuts([{ id, kind: 0 }]); for (const [o, r] of this.here) if (r.out && o !== id) this.say(r, gone); }
    passOuts() {
        if (!this.outs.size) return; const list = [...this.outs].map(id => this.here.get(id)?.thing).filter(Boolean); this.outs.clear();
        for (const [id, r] of this.here) if (r.out && r.place) { const near = list.filter(t => t.id !== id && Math.hypot(t.x - r.place[0], t.y - r.place[1]) < SEEN); if (near.length) this.say(r, writeOuts(near)); }
    }
    pass() {      // everything that came in since the last time, in one message to everybody
        clearTimeout(this.timer); this.timer = null; this.sent = Date.now(); this.passOuts();
        const list = [...this.moved].map(id => this.here.get(id)).filter(s => s?.move), at = new Map(list.map((s, i) => [s.id, i])); this.moved.clear();
        if (!list.length) return;
        const all = writeMoves(list, this.sent);
        for (const [id, s] of this.here) if (!at.has(id)) this.say(s, all); else if (list.length > 1) this.say(s, withoutMove(all, at.get(id)));
    }

    // ---- hands and things (docs/ONLINE.md). Only pages that said `use` in their hello are told of any of it; nothing is written into the database ----

    tellUsers(message, except) { for (const [id, s] of this.here) if (s.use && id !== except) this.say(s, message); }
    now() { const t = Date.now(); for (const [k, u] of this.pressed) if (t - u.since > OPENS) this.pressed.delete(k); return t; }
    catchUp(s) {      // what a newcomer has to know: whose hands do something, which seats are taken, what is still open
        const now = this.now(), busy = [...this.here.values()].filter(o => o !== s && o.hands), held = [...this.here.values()].filter(o => o !== s && o.hold).map(o => ({ ...o.hold, kind: SEAT, state: 1, who: o.id }));
        if (busy.length) this.say(s, writeHands(busy, now)); if (held.length || this.pressed.size) this.say(s, writeUses([...held, ...this.pressed.values()], now));
    }
    hands(s, byte, now) {      // everybody else hears of it within a tenth of a second, of all that changed in one message
        if (s.hands === byte && (!byte || now - s.since < 8000)) return;      /* who goes on says so again now and then */ s.hands = byte; s.since = now; this.note(s); this.handed.add(s.id);
        this.hander ??= setTimeout(() => { this.hander = null; const list = [...this.handed].map(id => this.here.get(id)).filter(Boolean); this.handed.clear(); if (!list.length) return; const t = Date.now(), all = writeHands(list, t); for (const [id, o] of this.here) { if (!o.use) continue; if (!list.includes(o)) this.say(o, all); else if (list.length > 1) this.say(o, writeHands(list.filter(q => q.id !== id), t)); } }, this.here.size > 30 ? 100 : 30);
    }
    often(s, now) { s.presses = Math.min(5, s.presses + (now - s.pressed) / 1000); s.pressed = now; if (s.presses < 1) return true; s.presses--; return false; }
    uses(s, u, now) {
        if (u.kind === SEAT && !u.state) return this.letGo(s);
        const often = this.often(s, now);
        const at = placeOf(u.a, u.b, u.c), far = s.place ? Math.hypot(at[0] - s.place[0], at[1] - s.place[1], at[2] - s.place[2]) : Infinity;
        if (u.kind === SEAT) {      // whoever comes first has it; the other one is told whose it is, and has not sat down yet
            const near = q => q && Math.hypot(at[0] - q[0], at[1] - q[1]) < APART && Math.abs(at[2] - q[2]) < 1, by = [...this.here.values()].find(o => o !== s && (o.hold ? near(placeOf(o.hold.a, o.hold.b, o.hold.c)) : !o.use && o.move && o.move.state & 16 && near(o.place)));      // pages of before do not say so, but one sees them sitting
            if (often || far > REACH || by) return this.say(s, writeUses([{ ...u, state: by ? 1 : 0, who: by?.id ?? 0, since: now }], now));
            this.letGo(s); s.hold = { a: u.a, b: u.b, c: u.c, since: now }; this.note(s); this.tellUsers(writeUses([{ ...u, who: s.id, since: now }], now));
        } else if (u.kind === PLATE) {
            if (often || far > REACH || !u.state || !PLATES.some(q => Math.hypot(at[0] - q[0], at[1] - q[1], at[2] - q[2]) < .3)) return;
            this.now(); this.pressed.set(`${u.kind}:${u.a}:${u.b}:${u.c}`, { ...u, who: s.id, since: now }); this.tellUsers(writeUses([{ ...u, who: s.id, since: now }], now));
        } else if (u.kind === PERSON) {      // a hand held up to somebody. They hold up theirs within five seconds, or nothing happens
            const id = u.a + u.b * 65536, o = this.here.get(id); if (!u.state) { s.offer = null; return; } if (often || !o?.use || o === s || !o.place || !s.place || Math.hypot(...o.place.slice(0, 3).map((v, i) => v - s.place[i])) > REACH) return;
            if (o.offer?.to === s.id && now - o.offer.at < WAITS) { s.offer = o.offer = null; return this.tellUsers(writeUses([{ ...u, state: 2, who: s.id, since: now }], now)); }
            s.offer = { to: id, at: now }; this.say(o, writeUses([{ ...u, who: s.id, since: now }], now));
        }
    }
    letGo(s, id = s.id) { if (!s.hold) return; const { a, b, c } = s.hold; s.hold = null; this.note(s); this.tellUsers(writeUses([{ kind: SEAT, state: 0, a, b, c, who: id, since: Date.now() }], Date.now()), s.id); }
    find(s, on) { const p = this.person(s.id); if (!p || !!p.find === on || (on && this.often(s, Date.now()))) return; s.find = on; this.note(s); if (on) p.find = true; else delete p.find; this.tellUsers(JSON.stringify({ t: "find", id: s.id, on }), s.id); }      // may others read where they are? Known only while they are here

    // Every half minute while somebody is here: writes down where they are and lets go of sockets that died without a word.
    async alarm() {
        const now = Date.now(); this.voice.count(false); this.voice.save();
        for (const s of [...this.sockets.values()]) {
            if (!s.id) { if (now - s.heard > HELLO * 1000) this.end(s, 4002); continue; }
            if (now - s.heard > this.silence * 1000) { this.shut(s, 4004, "silent"); continue; }
            if (s.dirty) { s.dirty = false; this.note(s); this.sql.exec("UPDATE people SET x = ?, y = ?, z = ?, h = ? WHERE id = ?", ...s.place, s.id); }
        }
        for (const [k, q] of this.quicks) if (q.full < now / 1000) this.quicks.delete(k);
        this.sql.exec("DELETE FROM codes WHERE until < ?", now / 1000); this.sql.exec("DELETE FROM joins WHERE at < ?", now / 1000 - 3600); this.salt(); if (now / 1000 - (this.forgot || 0) > this.day / 24) { this.forget(); this.chat.forget(now); this.voice.forget(now); } this.chat.sweep(now); const news = this.brake.news().length ? this.brake.apart : Infinity; if (news < Infinity) this.ctx.waitUntil(this.brake.tell(now));
        await this.ctx.storage.setAlarm(Math.max(now + 1000, Math.min(now + (this.sockets.size ? this.beat : 43200) * 1000, now + news, this.chat.due)));      // twice a day when nobody is here, for what is to be forgotten
    }
}
