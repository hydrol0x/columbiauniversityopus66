// A stand-in for Cloudflare in plain Node, for machines on which wrangler is not installed: the object with its SQLite database, its sockets and its alarm, the store and the cache. Only what server/src uses, and only for tests: how fast Cloudflare is, and where it refuses, it does not say.
import { DatabaseSync } from "node:sqlite";
import { registerHooks } from "node:module";
import { readFileSync } from "node:fs";
import { createRequire } from "node:module";

const real = (() => { try { createRequire(import.meta.url).resolve("obscenity"); return true; } catch { return false; } })();
export const FULL_LIST = real;      // whether names go through the whole list of the package, or only through our own
const OBJECT = "data:text/javascript,export class DurableObject{constructor(ctx,env){this.ctx=ctx;this.env=env}}";
const LIST = "data:text/javascript," + encodeURIComponent("export const englishDataset={build(){return {}}},englishRecommendedTransformers={};export class RegExpMatcher{getAllMatches(){return []}}");
registerHooks({
    resolve(name, context, next) { return name === "cloudflare:workers" ? { url: OBJECT, shortCircuit: true } : name === "obscenity" && !real ? { url: LIST, shortCircuit: true } : next(name, context); },
    load(url, context, next) { return next(url, url.endsWith(".json") ? { ...context, importAttributes: { type: "json" } } : context); },
});

// Node's own refuse an answer 101 and a body that is still coming without being told so.
const Response0 = globalThis.Response, Request0 = globalThis.Request;
globalThis.Response = class Response extends Response0 { constructor(body, init = {}) { const up = init?.status === 101; super(body, up ? { ...init, status: 200 } : init); if (up) { Object.defineProperty(this, "status", { value: 101 }); this.webSocket = init.webSocket; } } };
globalThis.Request = class Request extends Request0 { constructor(url, init) { super(url, init?.body ? { ...init, duplex: "half" } : init); } };

const WRITES = /^\s*(INSERT|UPDATE|DELETE|REPLACE)/i;
export class Sql {
    constructor(path = ":memory:") { this.db = new DatabaseSync(path); this.db.exec("PRAGMA journal_mode = WAL; PRAGMA synchronous = NORMAL"); this.kept = new Map(); this.written = 0; this.asked = 0; this.deep = 0; }
    exec(text, ...values) {
        this.asked++; if (!values.length && /;\s*\S/.test(text)) { this.db.exec(text); return cursor([]); }
        let s = this.kept.get(text); if (!s) { s = this.db.prepare(text); if (!/^\s*(ALTER|CREATE|DROP)/i.test(text)) this.kept.set(text, s); }
        const rows = s.all(...values.map(v => v instanceof ArrayBuffer ? new Uint8Array(v) : v === undefined ? (() => { throw new TypeError("undefined in a question to the database"); })() : v));
        if (WRITES.test(text)) this.written += this.db.prepare("SELECT changes() AS n").get().n;
        for (const r of rows) for (const k in r) if (r[k] instanceof Uint8Array) r[k] = r[k].buffer.byteLength === r[k].byteLength ? r[k].buffer : r[k].slice().buffer;
        return cursor(rows);
    }
    get databaseSize() { return (this.db.prepare("PRAGMA page_count").get().page_count - this.db.prepare("PRAGMA freelist_count").get().freelist_count) * this.db.prepare("PRAGMA page_size").get().page_size; }
    transaction(f) { const n = "s" + this.deep++; this.db.exec("SAVEPOINT " + n); try { const r = f(); this.db.exec("RELEASE " + n); return r; } catch (e) { this.db.exec(`ROLLBACK TO ${n}; RELEASE ${n}`); throw e; } finally { this.deep--; } }
}
const cursor = rows => ({ toArray: () => rows, one() { if (rows.length !== 1) throw new Error("expected one row, got " + rows.length); return rows[0]; }, [Symbol.iterator]: () => rows[Symbol.iterator]() });

// The server's end of a socket. `out` is what really sends, `shut` what really closes
export class Socket {
    constructor() { this.out = () => { }; this.shut = () => { }; this.open = true; this.kept = null; }
    send(m) { if (!this.open) throw new TypeError("this socket is closed"); this.out(m); }
    close(code, why) { if (!this.open) return; this.open = false; this.shut(code, why); }
    serializeAttachment(v) { const b = JSON.stringify(v); if (b.length > 16384) throw new Error("the attachment of a socket is too large"); this.kept = b; }
    deserializeAttachment() { return JSON.parse(this.kept); }
}
globalThis.WebSocketPair = class { constructor() { const s = new Socket(); this[0] = s; this[1] = s; } };

// One object: started by the first question, taken out of memory after `sleep` ms without one while its sockets stay, as Cloudflare does.
export class Holder {
    constructor(Class, env, { path, sleep = 10000 } = {}) {
        this.Class = Class; this.env = env; this.sql = new Sql(path); this.sleep = sleep; this.sockets = new Set(); this.object = null; this.timer = null; this.nap = null; this.hold = 0; const me = this;
        this.sql.db.exec("CREATE TABLE IF NOT EXISTS _alarm(id INTEGER PRIMARY KEY, at REAL)"); this.at = this.sql.db.prepare("SELECT at FROM _alarm").get()?.at ?? null;
        this.ctx = { storage: { sql: this.sql, transactionSync: f => this.sql.transaction(f), getAlarm: async () => this.at, setAlarm: async at => this.ring(at) }, acceptWebSocket: ws => this.sockets.add(ws), getWebSockets: () => [...this.sockets], waitUntil(p) { me.hold++; Promise.resolve(p).catch(e => console.error(e)).finally(() => { me.hold--; me.awake(); }); } };
        if (this.at !== null) this.ring(this.at);
    }
    ring(at) { this.at = +at; this.sql.db.prepare("INSERT OR REPLACE INTO _alarm(id, at) VALUES(1, ?)").run(this.at); clearTimeout(this.timer); this.timer = setTimeout(() => { this.at = null; this.sql.db.exec("DELETE FROM _alarm"); this.call("alarm"); }, Math.max(0, this.at - Date.now())); this.timer.unref?.(); }
    awake() { clearTimeout(this.nap); this.nap = setTimeout(() => { if (this.hold) return; this.object = null; }, this.sleep); this.nap.unref?.(); return this.object ??= new this.Class(this.ctx, this.env); }
    async call(f, ...a) { this.hold++; try { return await this.awake()[f](...a); } catch (e) { if (f === "fetch") throw e; console.error(e); } finally { this.hold--; this.awake(); } }
    gone(ws, code, why) { if (!this.sockets.delete(ws)) return; ws.open = false; this.call("webSocketClose", ws, code, why, true); }
    end() { clearTimeout(this.timer); clearTimeout(this.nap); this.sql.db.close(); }
}

export function cache() { const has = new Map(); return { default: { async match(k) { return has.get(k)?.clone(); }, async put(k, r) { has.set(k, r); }, async delete(k) { return has.delete(k); } } }; }
// The [vars] of a wrangler.toml
export function varsOf(file) { const v = {}; let on = false; for (const l of readFileSync(file, "utf8").split("\n")) { if (/^\s*\[/.test(l)) on = /^\s*\[vars\]/.test(l); const m = on && /^\s*(\w+)\s*=\s*"(.*?)"/.exec(l); if (m) v[m[1]] = m[2]; } return v; }
