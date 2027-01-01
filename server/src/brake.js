// The owner's emergency brake (docs/HOSTING.md): sign-up, chat, voice and photo heads can each be closed and opened again while everybody is there, without a deploy. What is closed stands in the database, so that it outlives a sleep and a new version of the server.
// And the word to the owner that a report has come: only which kind, when and its number, never a name or what was said. Without the secret REPORT_HOOK nothing is sent.
import { Refusal } from "./check.js";

const SCHEMA = "CREATE TABLE IF NOT EXISTS settings(k TEXT PRIMARY KEY, v TEXT NOT NULL) WITHOUT ROWID;";
export const PARTS = ["join", "chat", "voice", "photos"];
// To somebody who wants to begin it is a 503: the page then lets them walk about alone and asks again by itself. To somebody with a photograph it is a 403: the page shows the words at the form, and they can take another character.
export const WORDS = {
    join: "We are not taking in new characters at the moment. You can look around on your own, and we will let you in as soon as it opens again.",
    chat: "Chat is taking a break at the moment. You can still walk about and meet people.",
    voice: "Voice is taking a break at the moment. You can still walk about and meet people.",
    photos: "Characters made from a photo are taking a break at the moment. Please choose one of the others for now; you can add your photo later.",
}, AGAIN = { chat: "Chat is open again.", voice: "Voice is open again." };
const APART = 60000, TRIES = 3, KINDS = { line: "a public line", private: "a private message", face: "a face", name: "a name", voice: "something said aloud" };      // ms between two messages to the owner; what comes in between goes into the next one

export class Brake {
    constructor(campus) {
        this.campus = campus; this.sql = campus.sql; this.sql.exec(SCHEMA); this.closed = new Set(this.sql.exec("SELECT k FROM settings WHERE v = 'closed'").toArray().map(r => r.k).filter(k => PARTS.includes(k)));
        this.last = -Infinity; this.busy = false; this.apart = +(campus.env.HOOK_APART ?? APART);      // HOOK_APART: ms, only the tests set it
    }
    is(part) { return this.closed.has(part); }
    state() { return Object.fromEntries(PARTS.map(k => [k, this.is(k) ? "closed" : "open"])); }
    set(b) {
        const ks = Object.keys(b); if (!ks.length || ks.some(k => !PARTS.includes(k) || b[k] !== "open" && b[k] !== "closed")) throw new Refusal(400, `Any of ${PARTS.join(", ")}, each "open" or "closed".`);
        for (const k of ks) {
            const shut = b[k] === "closed"; if (shut === this.is(k)) continue; if (shut) this.closed.add(k), this.sql.exec("INSERT OR REPLACE INTO settings(k, v) VALUES(?, 'closed')", k); else this.closed.delete(k), this.sql.exec("DELETE FROM settings WHERE k = ?", k);
            if (k === "chat") this.campus.chat.toAll({ t: "told", why: shut ? "closed" : "open", words: shut ? WORDS.chat : AGAIN.chat });
            if (k === "voice") this.campus.voice.brake(shut, shut ? WORDS.voice : AGAIN.voice);
        }
        return this.state();
    }
    joining() { if (this.is("join")) throw new Refusal(503, WORDS.join, { "Retry-After": "60" }); }
    photo() { if (this.is("photos")) throw new Refusal(403, WORDS.photos); }

    // ---- a report has come

    get hook() { const u = this.campus.env.REPORT_HOOK; return typeof u === "string" && /^https:\/\/\S+$/.test(u) ? u : null; }
    num(k) { const [r] = this.sql.exec("SELECT v FROM settings WHERE k = ?", k).toArray(); return r ? +r.v : null; }
    put(k, v) { this.sql.exec("INSERT OR REPLACE INTO settings(k, v) VALUES(?, ?)", k, String(v)); }
    reported(id) { if (!this.hook) return; if (this.num("told") === null) this.put("told", id - 1); /* of those from before the address was there nothing is said */ this.campus.ctx.waitUntil(this.tell()); }
    news() { const told = this.hook ? this.num("told") : null; return told === null ? [] : this.sql.exec("SELECT id, at, json_extract(data, '$.about') AS about FROM reports WHERE id > ? ORDER BY id", told).toArray(); }
    // Up to which report the owner has been told stands in the database: the object may sleep before the next message is due. What could not be sent is tried three times; the report itself is in the list whatever happens here.
    async tell(now = Date.now()) {
        if (this.busy) return; const list = this.news(); if (!list.length) return; const wait = this.last + this.apart - now; if (wait > 0) return this.campus.wake(wait / 1000 + .1);
        this.busy = true; try {
            this.last = now; const end = list.at(-1), r = await this.send(list.length === 1 ? `Campus: report ${end.id}, about ${KINDS[end.about]}, ${clock(end.at)}.` : `Campus: ${list.length} new reports, ${list[0].id} to ${end.id}, the last at ${clock(end.at)}.`), missed = r.sent ? 0 : (this.num("missed") || 0) + 1;
            if (r.sent || missed >= TRIES) this.put("told", end.id); if (missed || this.num("missed")) this.put("missed", missed % TRIES);
        } finally { this.busy = false; } if (this.news().length) await this.campus.wake(this.apart / 1000 + .1);
    }
    // Discord and Slack each want their own shape, others (ntfy.sh) take the words as they are. The address is a secret and is not written into the log.
    async send(words) {
        if (!this.hook) return { sent: false, why: "REPORT_HOOK is not set, or is no https address" }; const host = /^https:\/\/([^\/:?#]+)/.exec(this.hook)?.[1].toLowerCase() ?? "", key = /(^|\.)discord(app)?\.com$/.test(host) ? "content" : /(^|\.)slack\.com$/.test(host) ? "text" : null;
        try { const r = await fetch(this.hook, { method: "POST", headers: { "Content-Type": key ? "application/json" : "text/plain; charset=utf-8" }, body: key ? JSON.stringify({ [key]: words }) : words, redirect: "manual", signal: AbortSignal.timeout(8000) }); await r.body?.cancel(); if (r.ok) return { sent: true }; console.error("the word about a report was not taken: " + r.status); return { sent: false, why: "answer " + r.status }; }
        catch (e) { console.error("the word about a report could not be sent: " + e.name); return { sent: false, why: e.name }; }
    }
}
const clock = at => new Date(at).toISOString().slice(0, 16).replace("T", " ") + " UTC";
