// Starts the real server ("wrangler dev" with a database of its own in a temporary directory) and plays its clients.
import { spawn } from "node:child_process";
import { copyFileSync, mkdirSync, mkdtempSync, rmSync, writeFileSync } from "node:fs";
import { spawnSync } from "node:child_process";
import { createServer } from "node:net";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { fileURLToPath } from "node:url";
import WebSocket from "ws";
import { readVoice, writeVoice } from "../../web/packet.js";

export const ORIGIN = "http://localhost:8123", ADMIN = "only-for-the-tests";
const HOME = fileURLToPath(new URL("..", import.meta.url)), ENV = { ...process.env, WRANGLER_SEND_METRICS: "false", CI: "1" };
export const pause = ms => new Promise(r => setTimeout(r, ms));
const freePort = () => new Promise(r => { const s = createServer().listen(0, "127.0.0.1", () => { const { port } = s.address(); s.close(() => r(port)); }); });

export class Server {
    // files: {name: bytes}, the big ones that lie beside the server; kv: in the key-value store instead
    constructor(vars, { files = {}, kv = false } = {}) {
        this.vars = vars; this.kv = kv; this.dir = mkdtempSync(join(tmpdir(), "morningside-")); this.assets = join(this.dir, "assets"); mkdirSync(this.assets); copyFileSync(new URL("../headers.txt", import.meta.url), join(this.assets, "_headers"));
        for (const [name, bytes] of Object.entries(files)) {
            const p = join(this.assets, name); mkdirSync(join(p, ".."), { recursive: true }); writeFileSync(p, bytes);
            if (kv) { const r = spawnSync("node_modules/.bin/wrangler", ["kv", "key", "put", name, "--path", p, "--binding", "WORLD", "--local", "--persist-to", this.dir, "-c", "wrangler.kv.toml"], { cwd: HOME, env: ENV, encoding: "utf8" }); if (r.status) throw new Error(r.stdout + r.stderr); }
        }
    }
    // A free port can be taken by another server of the tests before this one has it: wrangler then ends at once, and another port is tried
    async start() { const own = this.port; for (let k = 0; ; k++) try { return await this.begin(); } catch (e) { if (k > 2 || this.child.exitCode === null) throw e; this.port = own; await pause(300); } }
    async begin() {
        this.port ??= await freePort(); this.log = "";
        const args = ["dev", "--local", "--ip", "127.0.0.1", "--port", this.port, "--inspector-port", await freePort(), "--persist-to", this.dir, "--show-interactive-dev-session=false", "--log-level", "warn"];
        args.push(...(this.kv ? ["-c", "wrangler.kv.toml"] : ["--assets", this.assets])); for (const [k, v] of Object.entries({ ADMIN_KEY: ADMIN, NEW_WAIT: 0, ...this.vars })) args.push("--var", `${k}:${v}`);
        this.child = spawn("node_modules/.bin/wrangler", args.map(String), { cwd: HOME, detached: true, stdio: ["ignore", "pipe", "pipe"], env: ENV });
        for (const s of [this.child.stdout, this.child.stderr]) s.on("data", d => this.log += d);
        for (let i = 0; i < 300; i++) {
            if (this.child.exitCode !== null) break;
            try { const r = await fetch(this.url + "/api/world"); if (r.ok || r.status === 401 /* locked: src/key.js */) return this; } catch { }
            await pause(100);
        }
        const over = this.child.exitCode !== null; if (!over) this.stop(); throw new Error("the server did not start" + (over ? ", ended with " + this.child.exitCode : "") + ":\n" + this.log);
    }
    get url() { return "http://127.0.0.1:" + this.port; }
    stop(signal = "SIGKILL") { return new Promise(r => { if (this.child.exitCode !== null || this.child.signalCode) return r(); this.child.once("exit", r); process.kill(-this.child.pid, signal); }); }
    freeze() { process.kill(-this.child.pid, "SIGSTOP"); } thaw() { process.kill(-this.child.pid, "SIGCONT"); }      // it neither answers nor closes: as when the line has died
    clean() { rmSync(this.dir, { recursive: true, force: true }); }

    async ask(method, path, { token, body, headers } = {}) {
        const r = await fetch(this.url + path, { method, headers: { Origin: ORIGIN, ...(token && { Authorization: "Bearer " + token }), ...(body !== undefined && { "Content-Type": "application/json" }), ...headers }, body: body === undefined ? undefined : typeof body === "string" ? body : JSON.stringify(body) });
        const text = await r.text(); let json; try { json = JSON.parse(text); } catch { }
        return { status: r.status, headers: r.headers, json, text };
    }
    async join(name, more) {
        const r = await this.ask("POST", "/api/join", { body: { name, school: "seas", look: { v: 1, body: 2 }, ...more } });
        if (r.status !== 201) throw new Error("join: " + r.status + " " + r.text); return r.json;
    }
    async enter(token, { hello, ...options } = {}) { const c = new Client(this, options); await c.open(); c.send({ t: "hello", token, ...hello }); await c.next(m => m.t === "hi" || m.t === "no" || m.t === "bye"); return c; }
}

export class Client {
    constructor(server, { origin = ORIGIN, ping = true, from } = {}) { this.ws = new WebSocket(server.url.replace("http", "ws") + "/api/ws", { origin, perMessageDeflate: false, headers: from ? { "CF-Connecting-IP": from } : {} }); /* from: as if from another address */ this.ping = ping; this.all = []; this.voice = []; this.moves = []; this.uses = []; this.uwaits = []; this.waits = []; this.bytes = 0; this.closed = null; }
    open() {
        this.ws.on("message", (data, binary) => {
            this.bytes += data.length;
            if (binary && data[0] === 7) { const m = readVoice(data, true); if (!m) throw new Error("a malformed piece of sound from the server"); m.at = performance.now(); this.voice.push(m); this.onVoice?.(m); return; }
            if (binary && data[0] === 5) { this.outs ??= []; this.outs.push(...readOuts(data)); return; }
            if (binary && data[0] > 2) { const m = readUses(data); this.uses.push(m); this.uwaits = this.uwaits.filter(w => !w(m)); return; }
            if (binary) { const m = readMoves(data); this.moves.push(m); this.onMoves?.(m); return; }
            const m = JSON.parse(data); if (m.t === "hi") this.hi = m; this.all.push(m); this.waits = this.waits.filter(w => !w(m));
        });
        this.ws.on("close", (code, why) => { clearInterval(this.timer); this.closed = { code, why: String(why) }; });
        if (this.ping) this.timer = setInterval(() => this.send({ t: "ping", c: 1 }), 1500);
        return new Promise((yes, no) => { this.ws.once("open", yes); this.ws.on("error", no); });
    }
    send(m) { if (this.ws.readyState === 1) this.ws.send(typeof m === "string" || m instanceof Uint8Array ? m : JSON.stringify(m)); }
    // The first message, past or to come, that fits.
    next(fits, ms = 5000) {
        const had = this.all.find(fits); if (had) return Promise.resolve(had);
        return new Promise((yes, no) => { const t = setTimeout(() => no(new Error("no such message: " + fits)), ms); this.waits.push(m => fits(m) && (clearTimeout(t), yes(m), true)); });
    }
    // Hands and things: the first message, past (from place `from` on) or to come, with an entry that fits
    nextUse(fits, ms = 3000) {
        const at = this.uses.findIndex(m => m.some(fits)); if (at >= 0) return Promise.resolve(this.uses.splice(at, 1)[0].find(fits));
        return new Promise((yes, no) => { const w = m => m.some(fits) && (clearTimeout(t), this.uses.splice(this.uses.indexOf(m), 1), yes(m.find(fits)), true), t = setTimeout(() => { this.uwaits = this.uwaits.filter(q => q !== w); no(new Error("no such use: " + fits)); }, ms); this.uwaits.push(w); });
    }
    out(t) { this.send(outBytes(t)); }
    hands(b) { this.send(new Uint8Array([3, b])); }
    use(kind, state, a, b = 0, c = 0) { const q = new Uint8Array(8), v = new DataView(q.buffer); q[0] = 4; q[1] = kind << 4 | state; v.setUint16(2, a, true); v.setUint16(4, b, true); v.setUint16(6, c, true); this.send(q); }
    async gone(ms = 5000) { for (let i = 0; i < ms / 20 && !this.closed; i++) await pause(20); return this.closed; }
    // a piece of speech; `more` packets of Opus in one message, 60 ms in one packet unless `toc` says otherwise
    speak({ n = this.spoken = (this.spoken ?? 0) + 1, first = n === 1, last = false, size = 120, toc = 88, more = 1 } = {}) { this.send(writeVoice({ first, last, number: n & 65535, packets: Array.from({ length: more }, () => { const b = new Uint8Array(size).fill(n); b[0] = toc; return b; }) })); }
    move(m) { this.send(moveBytes(m)); }
    close() { this.ws.close(); return this.gone(); }
}

export function moveBytes({ state = 0, pitch = 0, speed = 0, heading = 0, view = 0, x = 0, y = 0, z = 29 }) {
    const b = new Uint8Array(20), v = new DataView(b.buffer);
    v.setUint8(0, 1); v.setUint8(1, state); v.setInt8(2, pitch); v.setUint8(3, speed); v.setUint16(4, heading, true); v.setUint16(6, view, true); v.setFloat32(8, x, true); v.setFloat32(12, y, true); v.setFloat32(16, z, true); return b;
}
export function outBytes({ kind = 1, state = 0, speed = 0, yaw = 0, pitch = 0, roll = 0, x = 0, y = 0, z = 50 }) {
    const b = new Uint8Array(24), v = new DataView(b.buffer); b[0] = 5; b[1] = kind; b[2] = state; b[3] = speed; v.setUint16(4, yaw, true); v.setInt16(6, pitch, true); v.setInt16(8, roll, true); v.setFloat32(12, x, true); v.setFloat32(16, y, true); v.setFloat32(20, z, true); return b;
}
export function readOuts(b) {
    const v = new DataView(b.buffer, b.byteOffset, b.length), n = v.getUint16(2, true), list = []; if (b[0] !== 5 || b.length !== 4 + 28 * n || !n) throw new Error("a malformed message from the server");
    for (let o = 4; o < b.length; o += 28) list.push({ id: v.getUint32(o, true), kind: b[o + 4], state: b[o + 5], speed: b[o + 6], yaw: v.getUint16(o + 8, true), pitch: v.getInt16(o + 10, true), roll: v.getInt16(o + 12, true), x: v.getFloat32(o + 16, true), y: v.getFloat32(o + 20, true), z: v.getFloat32(o + 24, true) }); return list;
}
export function readUses(b) {      // what the hands do (3) and what is used (4), as a list
    const v = new DataView(b.buffer, b.byteOffset, b.length), n = v.getUint16(2, true), size = b[0] === 3 ? 8 : 12, list = []; if (b[0] > 4 || b.length !== 4 + size * n || !n) throw new Error("a malformed message from the server");
    for (let o = 4; o < b.length; o += size) list.push(b[0] === 3 ? { id: v.getUint32(o, true), hands: b[o + 4], age: b[o + 5] } : { kind: b[o] >> 4, state: b[o] & 15, age: b[o + 1], a: v.getUint16(o + 2, true), b: v.getUint16(o + 4, true), c: v.getUint16(o + 6, true), who: v.getUint32(o + 8, true) });
    return list;
}
export function readMoves(b) {
    const v = new DataView(b.buffer, b.byteOffset, b.length), n = v.getUint16(2, true), list = [];
    if (v.getUint8(0) !== 2 || b.length !== 12 + 24 * n) throw new Error("a malformed message from the server");
    for (let o = 12; o < b.length; o += 24) list.push({ id: v.getUint32(o, true), state: v.getUint8(o + 4), pitch: v.getInt8(o + 5), heading: v.getUint16(o + 6, true), view: v.getUint16(o + 8, true), speed: v.getUint8(o + 10), age: v.getUint8(o + 11), x: v.getFloat32(o + 12, true), y: v.getFloat32(o + 16, true), z: v.getFloat32(o + 20, true) });
    return { time: v.getFloat64(4, true), list };
}
// A face file whose picture has the headers of a JPEG of that size and noise for contents.
export function faceFile({ body = 2, size = 512, bytes = 40000, seed = 1, scans = 1 } = {}) {
    const jpeg = Buffer.alloc(bytes, seed), shape = Buffer.alloc(48 * 48 * 3, 3), head = Buffer.alloc(12);
    Buffer.from([0xff, 0xd8, 0xff, 0xe0, 0, 4, 0, 0, 0xff, 0xc0, 0, 17, 8, size >> 8, size & 255, size >> 8, size & 255, 3, 1, 0x22, 0, 2, 0x11, 1, 3, 0x11, 1, 0xff, 0xda]).copy(jpeg); for (let i = 1; i < scans; i++) jpeg.writeUInt16BE(0xffda, 100 + 10 * i); jpeg[bytes - 2] = 0xff; jpeg[bytes - 1] = 0xd9;
    head.write("FACE"); head[4] = 1; head[5] = body; head.writeUInt32LE(bytes, 8); return Buffer.concat([head, jpeg, shape]);
}
