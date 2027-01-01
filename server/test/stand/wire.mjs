// WebSockets over Node's own connections, both ends, as RFC 6455 has them: just enough for the tests where the package `ws` is not installed. The client can say from which page and address it comes, which Node's own WebSocket cannot.
import { EventEmitter } from "node:events";
import { createHash, randomBytes } from "node:crypto";
import { request } from "node:http";

const sign = key => createHash("sha1").update(key + "258EAFA5-E914-47DA-95CA-C5AB0DC85B11").digest("base64"), EMPTY = Buffer.alloc(0);
function frame(op, data, mask) {
    const n = data.length, top = n < 126 ? 2 : n < 65536 ? 4 : 10, b = Buffer.allocUnsafe(top + (mask ? 4 : 0) + n); b[0] = 128 | op; b[1] = (mask ? 128 : 0) | (n < 126 ? n : n < 65536 ? 126 : 127); if (top === 4) b.writeUInt16BE(n, 2); else if (top === 10) b.writeBigUInt64BE(BigInt(n), 2);
    if (!mask) { b.set(data, top); return b; } const k = randomBytes(4); b.set(k, top); for (let i = 0; i < n; i++) b[top + 4 + i] = data[i] ^ k[i & 3]; return b;
}
// "message" (data: Buffer, binary), "close" (code, why)
export class Wire extends EventEmitter {
    constructor(line, mask) { super(); this.line = line; this.mask = mask; this.rest = EMPTY; this.parts = []; this.kind = 0; this.said = false; this.over = false; line.setNoDelay?.(true); line.on("data", d => this.take(d)); line.on("error", () => { }); line.on("close", () => this.end(1006, "")); line.on("end", () => line.end()); }
    send(m) { if (!this.over && !this.said && this.line.writable) { const text = typeof m === "string"; this.line.write(frame(text ? 1 : 2, text ? Buffer.from(m) : Buffer.from(m.buffer ?? m, m.byteOffset ?? 0, m.byteLength), this.mask)); } }
    close(code = 1000, why = "") { if (this.said || this.over) return; const b = Buffer.alloc(2 + Buffer.byteLength(why)); b.writeUInt16BE(code); b.write(why, 2); this.line.write(frame(8, b, this.mask)); this.said = true; this.late = setTimeout(() => this.line.destroy(), 2000); this.late.unref?.(); if (this.had) this.line.end(); }
    end(code, why) { if (this.over) return; this.over = true; clearTimeout(this.late); this.emit("close", code, why); }
    take(d) {
        this.rest = this.rest.length ? Buffer.concat([this.rest, d]) : d; for (;;) {
            const b = this.rest; if (b.length < 2) return; let n = b[1] & 127, at = 2; if (n === 126) { if (b.length < 4) return; n = b.readUInt16BE(2); at = 4; } else if (n === 127) { if (b.length < 10) return; n = Number(b.readBigUInt64BE(2)); at = 10; }
            const masked = b[1] & 128, key = at; if (masked) at += 4; if (b.length < at + n) return; const data = Buffer.from(b.subarray(at, at + n)); if (masked) for (let i = 0; i < n; i++) data[i] ^= b[key + (i & 3)]; this.rest = b.subarray(at + n);
            const op = b[0] & 15; if (op === 9) { this.line.write(frame(10, data, this.mask)); continue; } if (op === 10) continue;
            if (op === 8) { const code = n >= 2 ? data.readUInt16BE(0) : 1005; this.had = true; if (!this.said) { this.line.write(frame(8, data, this.mask)); this.said = true; } this.end(code, data.toString("utf8", 2)); this.line.end(); return; }
            if (op) this.kind = op; this.parts.push(data); if (b[0] & 128) { const whole = this.parts.length > 1 ? Buffer.concat(this.parts) : this.parts[0]; this.parts = []; this.emit("message", whole, this.kind === 2); if (this.over) return; }
        }
    }
}
export function answer(req, line, head) { line.write(`HTTP/1.1 101 Switching Protocols\r\nUpgrade: websocket\r\nConnection: Upgrade\r\nSec-WebSocket-Accept: ${sign(req.headers["sec-websocket-key"])}\r\n\r\n`); const w = new Wire(line, false); if (head?.length) queueMicrotask(() => w.take(head)); return w; }

export default class WebSocket extends EventEmitter {      // the part of `ws` that the tests use
    constructor(url, { origin, headers = {} } = {}) {
        super(); this.readyState = 0; const key = randomBytes(16).toString("base64"), q = this.q = request(url.replace(/^ws/, "http"), { headers: { ...headers, ...origin ? { Origin: origin } : {}, Connection: "Upgrade", Upgrade: "websocket", "Sec-WebSocket-Version": "13", "Sec-WebSocket-Key": key } });
        q.on("upgrade", (r, line, head) => { if (r.headers["sec-websocket-accept"] !== sign(key)) return this.emit("error", new Error("a wrong answer")); this.wire = new Wire(line, true); this.readyState = 1; this.wire.on("message", (d, b) => this.emit("message", d, b)); this.wire.on("close", (code, why) => { this.readyState = 3; this.emit("close", code, why); }); this.emit("open"); if (head.length) this.wire.take(head); });
        const no = e => { if (this.readyState === 3) return; this.readyState = 3; this.emit("error", e); this.emit("close", 1006, ""); };      // both, as `ws` does
        q.on("response", r => { r.resume(); no(new Error("Unexpected server response: " + r.statusCode)); }); q.on("error", no); q.end();
    }
    send(m) { this.wire?.send(m); }
    close(code, why) { if (this.wire) { if (this.readyState === 1) this.readyState = 2; this.wire.close(code, why); } else this.q.destroy(); }
    terminate() { if (this.wire) this.wire.line.destroy(); else this.q.destroy(); }
}
