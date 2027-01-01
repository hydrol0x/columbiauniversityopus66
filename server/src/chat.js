// What people say to each other (docs/ONLINE.md, "Chat"): to everybody, or to one. Every line is judged here before it reaches anybody. Only pages that said `chat` in their hello are told of any of it.
// Public lines are kept for less than an hour, for those who come in; private ones are written down nowhere, neither in the database nor in a log.
import { createHash, randomBytes } from "node:crypto";
import { LINE_MOST, Refusal, hasLink, tidyLine } from "./check.js";
import { judge, swearing } from "./words.js";
import { WORDS } from "./brake.js";

const SCHEMA = `
CREATE TABLE IF NOT EXISTS lines(id INTEGER PRIMARY KEY, person INTEGER NOT NULL, name TEXT NOT NULL, school TEXT NOT NULL, text TEXT NOT NULL, marks TEXT, n TEXT);
CREATE TABLE IF NOT EXISTS hushed(person INTEGER PRIMARY KEY, step INTEGER NOT NULL, last REAL NOT NULL, until REAL NOT NULL);
CREATE TABLE IF NOT EXISTS marks(person INTEGER PRIMARY KEY, hash TEXT NOT NULL, step INTEGER NOT NULL, last REAL NOT NULL, until REAL NOT NULL);
CREATE TABLE IF NOT EXISTS reports(id INTEGER PRIMARY KEY AUTOINCREMENT, at REAL NOT NULL, data TEXT NOT NULL);`;

const MINUTE = 60000, SHOWN = 50, MOST = 5, SPAN = 10000, SAME = 10 * MINUTE, LINKS = MINUTE, SHORT = 12, TAIL = 80;      // lines that a newcomer sees; so many lines in so many ms; ms until one may say the same again, and until the next link; letters of a line that may be a piece of a word
const SILENT = [0, 1, 10, 1440], AGAIN = 10 * MINUTE, REMEMBERED = 7 * 1440 * MINUTE;      // minutes of silence at each step; ms: how long a warning counts, and how long a step does
const SEEN = 2 * MINUTE;      // ms for which it is known which lines have been answered
const REPORTS = 2000, REPORT_DAYS = 30, WITH = 20;
const time = minutes => minutes >= 1440 ? minutes >= 2880 ? `${Math.round(minutes / 1440)} days` : "a day" : minutes >= 120 ? `${Math.round(minutes / 60)} hours` : minutes === 1 ? "one minute" : `${minutes} minutes`;
const WHAT = { slur: "That was not sent. Words that put people down for who they are have no place here.", threat: "That was not sent. Please do not threaten anybody or wish them harm, not even as a joke." };

const sha = text => createHash("sha256").update(text).digest("hex");

export class Chat {
    constructor(campus) {
        this.campus = campus; this.sql = campus.sql; this.sql.exec(SCHEMA); this.keep = (+campus.env.KEEP_LINES || 3540) * 1000;      // KEEP_LINES: seconds, only the tests set it. A minute less than an hour, so that it is never more
        this.oldest = this.sql.exec("SELECT min(id) AS n FROM lines").one().n; this.recent = null;      // the last public lines, read once and then kept in memory
        this.wait = +(campus.env.NEW_WAIT ?? 60) * 1000; this.made = new Map();      // NEW_WAIT: seconds for which a new character cannot write, only the tests set it; id -> when it was made
        this.speakers = new Map(); this.hushed = new Map();      // id -> what they said last; id -> their row, null when there is none
    }

    // ---- lines

    // The number of a line is the ms at which it was said; two in the same ms get two numbers.
    lines(now) { this.recent ??= this.sql.exec("SELECT id, person AS who, name, school, text, marks, n FROM lines ORDER BY id DESC LIMIT ?", SHOWN).toArray().reverse().map(({ marks, n, ...l }) => ({ ...l, ...marks ? { m: JSON.parse(marks) } : {}, ...n ? { n } : {} })); return this.recent.filter(l => l.id > now - this.keep); }
    past(s) { if (this.campus.brake.is("chat")) return this.told(s, "closed", WORDS.chat); const lines = this.lines(Date.now()).map(({ n, ...l }) => n && l.who === s.id ? { ...l, n } : l); /* n: whose it is may be waiting for the answer still */ if (lines.length) this.campus.say(s, { t: "past", lines }); }
    turn(s, on) { if (s.chat === on) return; s.chat = on; this.campus.note(s); if (on) this.past(s); }
    told(s, why, words, until) { this.campus.say(s, { t: "told", why, words, ...until ? { until: until / 1000 } : {} }); }

    say(s, m, now) {
        const { campus } = this, text = tidyLine(m.text), me = campus.person(s.id), dm = m.t === "dm", n = typeof m.n === "string" && /^[a-z0-9]{8,16}$/.test(m.n) ? m.n : null; if (!text || !me || dm && !Number.isSafeInteger(m.to)) { if (n) campus.say(s, { t: "told", why: "empty", words: "There is nothing to read in this line.", n }); return campus.bad(s); }
        const p = this.speakers.get(s.id) || { times: [], last: null, link: 0, tail: "", at: 0, seen: [], born: now }; this.speakers.set(s.id, p); p.seen = p.seen.filter(q => now - q.at < SEEN).slice(-9);
        // The page sends a line once more when it got no answer. One that has been here gets the same answer again and is not said twice; after a sleep of this object only the table knows that, and of a private line only the page of whoever got it, by the same n
        const had = n && p.seen.find(q => q.n === n); if (had) return campus.say(s, had.answer); const answer = (message, kept = message) => { if (n) { message = { ...message, n }; p.seen.push({ n, at: now, answer: { ...kept, n } }); } campus.say(s, message); };
        if (n && m.again === true && !dm) { const [l] = this.sql.exec("SELECT id, text, marks FROM lines WHERE person = ? AND n = ?", s.id, n).toArray(); if (l) return answer({ t: "line", id: l.id, who: s.id, text: l.text, ...l.marks ? { m: JSON.parse(l.marks) } : {} }); }
        const to = dm ? campus.person(m.to) : null, them = dm ? campus.here.get(m.to) : null, no = (why, words, until) => answer({ t: "told", why, words, ...until ? { until: until / 1000 } : {} });
        const hush = this.hush(s.id); if (hush && hush.until > now) { if (!hush.marked) this.mark(s, hush); return no("hushed", "You cannot write at the moment. You can still walk about and read.", hush.until); }
        if (campus.brake.is("chat")) return no("closed", WORDS.chat);
        if (this.fresh(s.id, now)) return no("new", "You can write in a moment. A new character waits for a minute.");
        if ([...text].length > LINE_MOST) return no("long", `A line has at most ${LINE_MOST} characters.`);
        p.times = p.times.filter(t => now - t < SPAN);
        if (p.times.length >= MOST) return no("often", "That was a lot at once. Please wait a few seconds."); p.times.push(now);
        const same = (dm ? m.to : 0) + text.toLowerCase(); if (p.last === same && now - p.at < SAME) return no("twice", "You have just said that.");
        if (dm && to === me) return no("away", "That would be a message to yourself.");
        if (dm && !them) return no("away", to ? `${to.name} is offline and cannot read messages.` : "This person is no longer there."); if (dm && !them.chat) return no("off", `${to.name} cannot get messages at the moment.`);
        const wrong = judge(text, { before: now - p.at < MINUTE ? p.tail : "" }); if (wrong) { p.tail = ""; return this.offence(s, wrong, now, no, m.again === true ? p.born : 0); }
        const link = hasLink(text); if (link && now - p.link < LINKS) return no("link", "One line with a link a minute is enough."); if (link) p.link = now;
        p.tail = [...text].length <= SHORT ? ((now - p.at < MINUTE ? p.tail : "") + " " + text).slice(-TAIL).trim() : ""; p.last = same; p.at = now;      // a word may come in pieces, a line for each
        const spans = swearing(text), marks = spans.length ? { m: spans } : {};      // who does not want to read them has them covered by the page
        if (dm) { campus.say(them, { t: "dm", who: s.id, text, ...marks, ...n ? { n } : {} }); return answer({ t: "dm", to: m.to, text, ...marks }, { t: "dm", to: m.to }); }      // the words themselves are not kept, not even here
        this.lines(now); const id = Math.max(now, (this.recent.at(-1)?.id || 0) + 1), line = { id, who: s.id, name: me.name, school: me.school, text, ...marks, ...n ? { n } : {} }; this.recent.push(line); if (this.recent.length > SHOWN) this.recent.shift();
        this.sql.exec("INSERT INTO lines(id, person, name, school, text, marks, n) VALUES(?, ?, ?, ?, ?, ?, ?)", id, s.id, me.name, me.school, text, marks.m ? JSON.stringify(marks.m) : null, n); this.oldest ??= id;
        const said = { t: "line", id, who: s.id, text, ...marks }; answer(said); this.toAll(said, s);
    }
    fresh(id, now) { return now - (this.made.get(id) ?? -Infinity) < this.wait; }      // a character made less than a minute ago
    toAll(message, except) { message = JSON.stringify(message); for (const s of this.campus.here.values()) if (s.chat && s !== except) this.campus.say(s, message); }

    // ---- silence

    hush(id) { if (!this.hushed.has(id)) this.hushed.set(id, this.sql.exec("SELECT step, last, until FROM hushed WHERE person = ?", id).toArray()[0] || null); return this.hushed.get(id); }
    write(id, h) { this.hushed.set(id, h); if (h) this.sql.exec("INSERT OR REPLACE INTO hushed(person, step, last, until) VALUES(?, ?, ?, ?)", id, h.step, h.last, h.until); else this.sql.exec("DELETE FROM hushed WHERE person = ?", id); }
    // The first time a word, again within ten minutes one minute of silence, then ten, then a day. Who has been silent once goes on from there for a week.
    // born: since when this object remembers the speaker, when the page asks again. An offence from before that is the same one, whose answer got lost, and no second
    offence(s, kind, now, no = (...a) => this.told(s, ...a), born = 0) {
        const h = this.hush(s.id); if (h && h.last < born && now - h.last < SEEN) return no(kind, WHAT[kind], h.until > now ? h.until : 0); const counts = h && now - Math.max(h.last, h.until) < (h.step ? REMEMBERED : AGAIN), step = counts ? Math.min(SILENT.length - 1, h.step + 1) : 0, until = step ? now + SILENT[step] * MINUTE : 0, next = { step, last: now, until }; this.write(s.id, next); if (step) this.mark(s, next);
        no(kind, WHAT[kind] + (step ? ` You cannot write for ${time(SILENT[step])}.` : " If it happens again, you will not be able to write for a while."), until);
    }
    silence(id, minutes = 1440) {
        if (!(minutes >= 1 && minutes <= 525600)) throw new Refusal(400, "minutes: 1 to 525600."); const now = Date.now(), until = now + minutes * MINUTE, h = { step: SILENT.length - 1, last: now, until }; this.write(id, h);
        const s = this.campus.here.get(id); if (s?.chat) this.mark(s, h); if (s?.chat) this.told(s, "hushed", `You cannot write for ${time(minutes)}. You can still walk about and read.`, until); return { id, until: until / 1000 };
    }
    unsilence(id) { const h = this.hush(id); this.write(id, null); this.sql.exec("DELETE FROM marks WHERE person = ?", id); const s = this.campus.here.get(id); if (h?.until > Date.now() && s?.chat) this.told(s, "free", "You can write again."); this.campus.voice?.free(id); return { id }; }

    // The silence of a character goes over to the next one from the same browser: the page keeps this mark and shows it when somebody joins. Whoever empties the store of their browser gets round it. Nothing goes by the address: a whole dormitory shares one.
    mark(s, h) { const mark = randomBytes(16).toString("hex"); h.marked = true; this.sql.exec("INSERT OR REPLACE INTO marks(person, hash, step, last, until) VALUES(?, ?, ?, ?, ?)", s.id, sha(mark), h.step, h.last, h.until); this.campus.voice?.marked(s.id, sha(mark)); this.campus.say(s, { t: "mark", mark }); }
    joined(id, mark) {
        const now = Date.now(); if (this.wait) this.made.set(id, now); if (typeof mark !== "string" || !/^[0-9a-f]{32}$/.test(mark)) return;
        const [h] = this.sql.exec("SELECT step, last, until FROM marks WHERE hash = ?", sha(mark)).toArray(); if (h && now - Math.max(h.last, h.until) < REMEMBERED) { this.write(id, h); this.sql.exec("INSERT OR REPLACE INTO marks(person, hash, step, last, until) VALUES(?, ?, ?, ?, ?)", id, sha(mark), h.step, h.last, h.until); } this.campus.voice?.joined(id, sha(mark));
    }

    // ---- reports: for the owner alone

    async report(me, body) {
        const { campus } = this; if (campus.quick("report:" + me.id, 20, 10)) throw new Refusal(429, "Please wait a moment."); const b = await body(), no = () => { throw new Refusal(400, "This report could not be read. Please load the page again."); };
        if (!["line", "private", "face", "name", "voice"].includes(b.about) || !Number.isSafeInteger(b.who) || b.who === me.id) no(); const p = campus.person(b.who); if (!p) throw new Refusal(404, "This person is no longer there.");
        const data = { about: b.about, who: { id: p.id, name: p.name, school: p.school, face: p.look.face ? `/api/face/${p.id}/${p.look.face}` : null }, by: { id: me.id, name: me.name } }, now = Date.now(); if (b.about === "voice") { if (!campus.voice.on) no(); delete data.who.face; Object.assign(data, campus.voice.about(me, p, now)); }
        // of a private conversation the server has nothing: only the one who reports can show it, and what they send is what they say it was
        if (b.about === "private") data.theirs = Array.isArray(b.words) && b.words.length && b.words.length <= WITH ? b.words.map(w => { const text = tidyLine(w?.text); if (!text || [...text].length > LINE_MOST || typeof w.mine !== "boolean") no(); return { from: w.mine ? me.id : p.id, text }; }) : no();
        else if (b.about !== "voice") { const lines = this.lines(now); if (b.about === "line") data.line = lines.find(l => l.id === b.line && l.who === p.id) || null; data.lines = lines.slice(-WITH).map(({ m, n, ...l }) => l); }
        campus.gate("report:" + me.id, 5, 300, "That was a lot of reports. Please wait a few minutes.");
        const { id } = this.sql.exec("INSERT INTO reports(at, data) VALUES(?, ?) RETURNING id", now, JSON.stringify(data)).one(); this.sql.exec("DELETE FROM reports WHERE id <= ?", id - REPORTS); campus.brake.reported(id); if (b.about === "voice") campus.voice.reported(p.id, now); return { ok: true };
    }
    reports() { return this.sql.exec("SELECT id, at, data FROM reports WHERE at > ? ORDER BY id DESC", Date.now() - REPORT_DAYS * 1440 * MINUTE).toArray().map(r => ({ id: r.id, at: new Date(r.at).toISOString(), ...JSON.parse(r.data) })); }
    dropReports(id) { const n = this.sql.exec(`DELETE FROM reports ${id === undefined ? "" : "WHERE id = ?"} RETURNING id`, ...id === undefined ? [] : [id]).toArray().length; return { gone: n }; }

    // ---- what goes again

    kept() { this.sweep(Date.now()); return this.sql.exec("SELECT id, person AS who, name, school, text FROM lines ORDER BY id DESC").toArray(); }
    unsay(id) { if (!this.sql.exec("DELETE FROM lines WHERE id = ? RETURNING id", id).toArray().length) throw new Refusal(404, "There is no such line any more."); if (this.recent) this.recent = this.recent.filter(l => l.id !== id); this.toAll({ t: "unsay", id }); return { gone: id }; }
    remove(id) {      // somebody has deleted their character. Reports stay until their thirty days are over, or nobody could be reported who is quick
        this.sql.exec("DELETE FROM hushed WHERE person = ?", id); this.hushed.delete(id); this.speakers.delete(id); this.made.delete(id); if (this.oldest === null) return;
        if (this.sql.exec("DELETE FROM lines WHERE person = ? RETURNING id", id).toArray().length) { if (this.recent) this.recent = this.recent.filter(l => l.who !== id); this.toAll({ t: "unsay", who: id }); }
    }
    // Lines go in lots, those of the last five minutes of their hour together, so that an evening's end does not wake the object for each.
    get due() { return this.oldest === null ? Infinity : this.oldest + this.keep; }
    sweep(now) {
        if (this.due <= now) { this.sql.exec("DELETE FROM lines WHERE id <= ?", now - this.keep * .92); this.oldest = this.sql.exec("SELECT min(id) AS n FROM lines").one().n; }
        if (this.recent) this.recent = this.recent.filter(l => l.id > now - this.keep); for (const [id, p] of this.speakers) if (now - p.at > SAME && now - (p.times.at(-1) || 0) > SAME) this.speakers.delete(id); for (const [id, at] of this.made) if (now - at > this.wait) this.made.delete(id); for (const [id, h] of this.hushed) if (!this.campus.here.has(id)) this.hushed.delete(id);
    }
    forget(now) { this.sql.exec("DELETE FROM marks WHERE until < ?1 AND last < ?1", now - REMEMBERED); this.sql.exec("DELETE FROM reports WHERE at < ?", now - (REPORT_DAYS - .5) * 1440 * MINUTE /* when nobody is here this is done twice a day, and the page says: after 30 days at the latest */); this.sql.exec("DELETE FROM hushed WHERE until < ?1 AND last < ?1", now - REMEMBERED); }
}
