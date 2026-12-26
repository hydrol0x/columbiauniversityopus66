// Starts the real server ("wrangler dev" with a database of its own in a temporary directory) and plays its clients.
import { spawn } from "node:child_process";
import { copyFileSync, mkdirSync, mkdtempSync, rmSync, writeFileSync } from "node:fs";
import { spawnSync } from "node:child_process";
import { createServer } from "node:net";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { fileURLToPath } from "node:url";
import WebSocket from "ws";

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
    async start() {
        this.port ??= await freePort(); this.log = "";
        const args = ["dev", "--local", "--ip", "127.0.0.1", "--port", this.port, "--inspector-port", await freePort(), "--persist-to", this.dir, "--show-interactive-dev-session=false", "--log-level", "warn"];
        args.push(...(this.kv ? ["-c", "wrangler.kv.toml"] : ["--assets", this.assets])); for (const [k, v] of Object.entries({ ADMIN_KEY: ADMIN, ...this.vars })) args.push("--var", `${k}:${v}`);
        this.child = spawn("node_modules/.bin/wrangler", args.map(String), { cwd: HOME, detached: true, stdio: ["ignore", "pipe", "pipe"], env: ENV });
        for (const s of [this.child.stdout, this.child.stderr]) s.on("data", d => this.log += d);
        for (let i = 0; i < 300; i++) {
            if (this.child.exitCode !== null) break;
            try { const r = await fetch(this.url + "/api/world"); if (r.ok || r.status === 401 /* locked: src/key.js */) return this; } catch { }
            await pause(100);
        }
        this.stop(); throw new Error("the server did not start:\n" + this.log);
    }
    get url() { return "http://127.0.0.1:" + this.port; }
    stop(signal = "SIGKILL") { return new Promise(r => { if (this.child.exitCode !== null || this.child.signalCode) return r(); this.child.once("exit", r); process.kill(-this.child.pid, signal); }); }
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
    constructor(server, { origin = ORIGIN, ping = true, from } = {}) { this.ws = new WebSocket(server.url.replace("http", "ws") + "/api/ws", { origin, perMessageDeflate: false, headers: from ? { "CF-Connecting-IP": from } : {} }); /* from: as if from another address */ this.ping = ping; this.all = []; this.moves = []; this.waits = []; this.bytes = 0; this.closed = null; }
    open() {
        this.ws.on("message", (data, binary) => {
            this.bytes += data.length;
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
    async gone(ms = 5000) { for (let i = 0; i < ms / 20 && !this.closed; i++) await pause(20); return this.closed; }
    move(m) { this.send(moveBytes(m)); }
    close() { this.ws.close(); return this.gone(); }
}

export function moveBytes({ state = 0, pitch = 0, speed = 0, heading = 0, view = 0, x = 0, y = 0, z = 29 }) {
    const b = new Uint8Array(20), v = new DataView(b.buffer);
    v.setUint8(0, 1); v.setUint8(1, state); v.setInt8(2, pitch); v.setUint8(3, speed); v.setUint16(4, heading, true); v.setUint16(6, view, true); v.setFloat32(8, x, true); v.setFloat32(12, y, true); v.setFloat32(16, z, true); return b;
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
