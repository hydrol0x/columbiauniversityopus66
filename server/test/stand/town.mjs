// The campus object by itself, in this very process and in memory: no network, no second program. For tests of what it decides, and for measuring what it costs.
import { Holder, Socket } from "./cloud.mjs";
const { Campus } = await import("../../src/campus.js");

export const ADMIN = "only-for-the-tests";
export class Town {
    constructor(vars = {}, { path, sleep } = {}) { this.env = { ADMIN_KEY: ADMIN, NEW_WAIT: 0, DAY_REQUESTS: "0", ...vars }; this.one = new Holder(Campus, this.env, { path, sleep }); }
    get campus() { return this.one.awake(); }
    get sql() { return this.one.sql; }
    async ask(method, path, { token, body, from = "192.0.2.1" } = {}) {
        const r = await this.one.call("fetch", new Request("https://campus" + path, { method, headers: { "X-From": from, ...token ? { Authorization: "Bearer " + token } : {} }, body: body === undefined ? undefined : typeof body === "string" ? body : JSON.stringify(body) }));
        if (r.webSocket) return r; const text = await r.text(); let json; try { json = JSON.parse(text); } catch { } return { status: r.status, headers: r.headers, json, text };
    }
    async join(name, more = {}, from) { const r = await this.ask("POST", "/api/join", { body: { name, school: "seas", look: { v: 1, body: 2 }, ...more }, from }); if (r.status !== 201) throw Object.assign(new Error(`join: ${r.status} ${r.text}`), { answer: r }); return r.json; }
    async enter(token, { from, hello, deaf } = {}) {
        const r = await this.ask("GET", "/api/ws", { from }); if (!r.webSocket) return { status: r.status }; const ws = r.webSocket, c = { ws, all: [], bytes: 0, got: 0, closed: null, send: m => this.one.call("webSocketMessage", ws, m instanceof Uint8Array ? m.slice().buffer : JSON.stringify(m)), leave: (code = 1000) => this.one.gone(ws, code, "") };
        ws.out = m => { c.got++; c.bytes += m.length; if (!deaf) c.all.push(typeof m === "string" ? JSON.parse(m) : m); }; ws.shut = (code, why) => { c.closed = { code, why }; this.one.sockets.delete(ws); }; c.last = t => c.all.findLast(m => m.t === t);
        await c.send({ t: "hello", token, use: 1, out: 1, chat: 1, ...hello }); return c;
    }
    end() { this.one.end(); }
}
