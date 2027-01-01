// Voice by nearness (docs/ONLINE.md, "Voice"): takes the sound of one player and passes it on to those who stand near. Nothing of it is written down, and there is no place here where it could be: a message is gone when it has been sent on.
// Only pages that have voice turned on are told of any of it. Who hears whom is decided here alone, by the places that the server itself knows.
import { createHash, randomBytes } from "node:crypto";
import { readVoice, signed } from "../../web/packet.js";
import { WORDS } from "./brake.js";

const SCHEMA = `
CREATE TABLE IF NOT EXISTS voiceless(person INTEGER PRIMARY KEY, until REAL NOT NULL, hash TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS usage(day INTEGER PRIMARY KEY, requests INTEGER NOT NULL, spoken INTEGER NOT NULL);`;
export const REACH = 25, VOICES = 6;                          // metres; how many one hears at a time, the nearest
const STILL = 500, STAYS = 2, MUTES = 250;                    // ms without a packet after which somebody has stopped; metres that whoever is heard already counts as nearer, so that two at one distance do not take turns; how many one page may have muted among those who are here
const HOUR = 3600000, WITNESSES = 3, SETTLED = 600, FRESH = 600000, EARS = 12;      // ms, how many reports take the voice away and for how long; seconds that a reporter's character has to be old; how long the server knows that somebody was heard, and of how many
const EACH = 20, SAVED = 40;                                  // messages a second from one player (the page sends 17), and how many at once after a pause
const OBJECT = 1000, PACKETS = 17;                            // messages a second that one object at Cloudflare is good for, and what one speaker sends
const OWN = .4, ALL = .7;                                     // of the requests of a day: voice stops when it has used so much itself, or everything together so much, so that walking goes on
const DAY = 86400000, sha = text => createHash("sha256").update(text).digest("hex"), apart = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]);

export class Voice {
    constructor(campus) {
        this.campus = campus; this.sql = campus.sql; this.sql.exec(SCHEMA); const v = campus.env.DAY_REQUESTS; this.day = v === undefined || v === "" ? 100000 : +v || 0;      // 0: no limit
        this.on = campus.env.VOICE !== "0"; this.speaking = new Map(); this.lost = new Map();      // id -> ms of their last packet; id -> until when they cannot speak, 0 for not at all
        this.today = -1; this.requests = this.messages = this.spoken = 0; this.saved = ""; this.unsaid = this.unsent = 0; this.settled = +(campus.env.SETTLED ?? SETTLED) * 1000;      // SETTLED: only the tests set it
    }

    // ---- who has it turned on

    turn(s, m, now) {
        if (!this.on || typeof m.on !== "boolean" || m.on && !(Array.isArray(m.mute) && m.mute.length <= MUTES && m.mute.every(Number.isSafeInteger))) return this.campus.bad(s);
        const was = s.voice; s.voice = m.on; s.deaf = m.on ? m.all === true ? "all" : new Set(m.mute) : null; if (was === s.voice) return; this.campus.note(s);
        if (!m.on) return this.off(s); this.tell({ t: "voiced", id: s.id, on: true }, s.id);
        const ids = []; for (const [id, o] of this.campus.here) if (o !== s && o.voice) ids.push(id); this.campus.say(s, { t: "voices", ids }); const no = this.refuses(s, now); if (no && no.why !== "new") this.no(s, no, now);
    }
    off(s) { s.voice = false; s.deaf = null; this.speaking.delete(s.id); this.tell({ t: "voiced", id: s.id, on: false }, s.id); }
    tell(message, except) { message = JSON.stringify(message); for (const [id, s] of this.campus.here) if (s.voice && id !== except) this.campus.say(s, message); }

    // ---- a piece of sound

    packet(s, data, now) {
        this.spoken++; s.breath = Math.min(SAVED, (s.breath ?? SAVED) + (now - (s.breathed ?? now)) * EACH / 1000); s.breathed = now;
        if (s.breath < 1) { if ((s.gasps = (s.gasps || 0) + 1) > 200) this.campus.shut(s, 1008, "flood"); return; } s.breath--; if (s.breath > SAVED * .7) s.gasps = 0;
        const v = readVoice(data); if (!v) return this.campus.bad(s); if (!s.voice || !s.place) return;      // turned off a moment ago, and this was on its way
        const no = this.refuses(s, now); if (no) return this.stop(s, no, now);
        if (!this.speaks(s.id, now)) { for (const [id, at] of this.speaking) if (now - at > STILL) this.speaking.delete(id); if (this.speaking.size >= this.most) return this.stop(s, { why: "busy", words: "Very many people are speaking at the moment. Please try again shortly." }, now); }
        s.refusals = 0; this.speaking.set(s.id, now); let message = null;
        for (const o of this.campus.here.values()) {
            if (o === s || !o.voice || !o.place || o.deaf === "all") continue; const far = apart(s.place, o.place); if (far > REACH) continue;
            if (o.deaf === null) { this.again(o, now); continue; }      // the object has slept and forgotten whom they have muted: nothing is passed on until it knows
            if (o.deaf.has(s.id) || !this.among(s, o, far, now)) continue;
            this.campus.say(o, message ??= signed(data, s.id)); o.hears ??= new Map(); o.hears.set(s.id, now); this.remember(o, s.id, now);
        }
        if (v.last) { this.speaking.delete(s.id); if (this.spoken - this.unsaid >= 100) this.save(); }      // the object may sleep soon, and would forget it
    }
    speaks(id, now) { return now - (this.speaking.get(id) ?? -Infinity) <= STILL; }
    among(s, o, far, now) {      // is s one of the six whom o hears?
        const near = (q, d) => now - (o.hears?.get(q) ?? -Infinity) <= STILL ? d - STAYS : d, mine = near(s.id, far); let n = 0;
        for (const [id, at] of this.speaking) { if (id === s.id || now - at > STILL || o.deaf.has(id) || id === o.id) continue; const q = this.campus.here.get(id); if (!q?.place) continue; const d = apart(q.place, o.place); if (d <= REACH && (near(id, d) < mine || near(id, d) === mine && id < s.id) && ++n >= VOICES) return false; } return true;
    }
    get most() { return +this.campus.env.VOICES /* only for measuring */ || Math.max(8, Math.floor((OBJECT - Math.min(600, 10 * this.campus.here.size)) / PACKETS)); }      // so many may speak at once on the whole campus; what positions need is theirs
    again(o, now) { if (now - (o.asked || 0) < 3000) return; o.asked = now; this.campus.say(o, { t: "voice", why: "again" }); }

    // ---- who may not

    refuses(s, now) {
        const { chat } = this.campus, hush = chat.hush(s.id), until = this.until(s.id);
        if (hush?.until > now) return { why: "hushed", words: "You cannot speak or write at the moment. You can still walk about, read and listen.", until: hush.until };
        if (until > now) return { why: "reported", words: "Several people have reported what you said. You cannot speak for an hour. You can still walk about, listen and write.", until };
        if (this.campus.brake.is("voice")) return { why: "closed", words: WORDS.voice };
        if (chat.fresh(s.id, now)) return { why: "new", words: "You can speak in a moment. A new character waits for a minute." };
        if (this.usedUp(now)) return { why: "day", words: "Voice is unavailable until tomorrow. Today’s limit has been reached. You can still walk and chat.", until: (this.today + 1) * DAY };
        return null;
    }
    stop(s, no, now) { if (no.why === "day" && this.rested !== this.today) { this.rested = this.today; for (const o of this.campus.here.values()) if (o !== s && o.voice) this.no(o, no, now); }      // whoever only listens should know why it is so quiet
        if ((s.refusals = (s.refusals || 0) + 1) > 400) return this.campus.shut(s, 1008, "flood"); this.no(s, no, now); }      // the page closes the microphone at that word; whoever goes on for half a minute is no page of ours
    no(s, { why, words, until }, now) { if (s.told === why && now - s.toldAt < 3000) return; s.told = why; s.toldAt = now; this.campus.say(s, { t: "voice", why, words, ...until ? { until: until / 1000 } : {} }); }
    brake(shut, words) { this.speaking.clear(); for (const s of this.campus.here.values()) if (s.voice) { s.told = null; if (shut) this.no(s, { why: "closed", words }, Date.now()); else if (!this.refuses(s, Date.now())) this.campus.say(s, { t: "voice", why: "free", words }); } }      // the owner closes or opens it for everybody
    until(id) { if (!this.lost.has(id)) this.lost.set(id, this.sql.exec("SELECT until FROM voiceless WHERE person = ?", id).toArray()[0]?.until || 0); return this.lost.get(id); }

    // ---- reports. There is no recording, so a report says who, by whom, when, and who stood near

    remember(o, id, now) {      // that o was sent the voice of this player: only such a report counts. Written on the socket about once a minute, so that it outlives a sleep
        o.ears ??= []; const had = o.ears.find(e => e[0] === id); if (had && now - had[1] < 60000) return; o.ears = [[id, now], ...o.ears.filter(e => e[0] !== id && now - e[1] < FRESH)].slice(0, EARS); this.campus.note(o);
    }
    about(me, p, now) {
        const mine = this.campus.here.get(me.id), them = this.campus.here.get(p.id), ear = mine?.ears?.find(e => e[0] === p.id && now - e[1] < FRESH + 60000), near = []; if (them?.place) for (const [id, o] of this.campus.here) if (id !== p.id && id !== me.id && o.place && apart(o.place, them.place) <= REACH) near.push({ id, name: this.campus.person(id)?.name });
        return { heard: ear ? new Date(Math.max(ear[1], mine.hears?.get(p.id) || 0)).toISOString() : null, near: near.slice(0, 30) };
    }
    reported(id, now) {      // three different people within an hour who were really sent that voice
        if (this.until(id) > now) return; const by = new Set(); for (const { at, data } of this.sql.exec("SELECT at, data FROM reports WHERE at > ?", now - HOUR).toArray()) { const r = JSON.parse(data); if (r.about === "voice" && r.who.id === id && r.heard && at - this.born(r.by.id) >= this.settled) by.add(this.sql.exec("SELECT hash FROM marks WHERE person = ?", r.by.id).toArray()[0]?.hash || r.by.id); } if (by.size < WITNESSES) return;
        const until = now + HOUR, s = this.campus.here.get(id), [had] = this.sql.exec("SELECT hash FROM marks WHERE person = ?", id).toArray(), mark = had ? null : randomBytes(16).toString("hex"); if (mark && s) this.campus.say(s, { t: "mark", mark });      // as in chat.js: the next character of the same browser is not free of it
        this.write(id, until, had?.hash || sha(mark)); this.speaking.delete(id); if (s?.voice) { s.told = null; this.no(s, this.refuses(s, now), now); }
    }
    born(id) { return (this.sql.exec("SELECT min(made) AS at FROM tokens WHERE person = ?", id).one().at ?? Infinity) * 1000; }      // ms: when the character was made. Whoever is gone again does not count
    write(id, until, hash) { this.lost.set(id, until); this.sql.exec("INSERT OR REPLACE INTO voiceless(person, until, hash) VALUES(?, ?, ?)", id, until, hash); }
    marked(id, hash) { this.sql.exec("UPDATE voiceless SET hash = ? WHERE person = ?", hash, id); }      // the chat has given that browser another mark
    joined(id, hash) { const [h] = this.sql.exec("SELECT max(until) AS until FROM voiceless WHERE hash = ?", hash).toArray(); if (h?.until > Date.now()) this.write(id, h.until, hash); }
    free(id) { const had = this.until(id) > Date.now(); this.lost.delete(id); this.sql.exec("DELETE FROM voiceless WHERE person = ?", id); const s = this.campus.here.get(id); if (s?.voice) { s.told = null; this.campus.say(s, { t: "voice", why: "free", words: had ? "You can speak again." : "" }); } }
    forget(now) { this.sql.exec("DELETE FROM voiceless WHERE until < ?", now); this.sql.exec("DELETE FROM usage WHERE day < ?", Math.floor(now / DAY) - 30); for (const id of this.lost.keys()) if (!this.campus.here.has(id)) this.lost.delete(id); }

    // ---- what the day has room for. Cloudflare counts a question as one request and twenty messages of a socket as one; so does this, once for everything and once for voice alone

    count(message) {
        const day = Math.floor(Date.now() / DAY); if (day !== this.today) { if (this.today >= 0) this.save(); const [r] = this.sql.exec("SELECT requests, spoken FROM usage WHERE day = ?", day).toArray(); this.today = day; this.requests = r?.requests || 0; this.messages = this.unsent = 0; this.spoken = this.unsaid = r?.spoken || 0; }
        if (message) { if (++this.messages - this.unsent >= 1000) this.save(); } else this.requests++;
    }
    get used() { return Math.round(this.requests + this.messages / 20); }
    usedUp() { return this.day > 0 && (this.spoken / 20 >= this.day * OWN || this.used >= this.day * ALL); }
    save() { const now = `${this.today} ${this.used} ${this.spoken}`; if (now === this.saved || this.today < 0) return; this.saved = now; this.unsaid = this.spoken; this.unsent = this.messages; this.sql.exec("INSERT OR REPLACE INTO usage(day, requests, spoken) VALUES(?, ?, ?)", this.today, this.used, this.spoken); }
    days() { this.save(); return this.sql.exec("SELECT day, requests, spoken FROM usage ORDER BY day DESC").toArray().map(r => ({ day: new Date(r.day * DAY).toISOString().slice(0, 10), requests: r.requests, spoken: r.spoken, hours: +(r.spoken * .06 / 3600).toFixed(1) })); }
}
