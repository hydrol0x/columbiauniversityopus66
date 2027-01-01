// The messages about hands and things (docs/ONLINE.md, "Hands and things"): what clients may say, and how it is passed on.

export const SEAT = 1, PLATE = 2, PERSON = 3, POSES = 16, HELD = 16;      // kinds of things; how many poses and how many things in the hand the byte may name
const STEP = 1800 / 65536;                                       // metres: a place is three numbers of 16 bits
export const placeOf = (a, b, c) => [a * STEP - 900, b * STEP - 900, c * STEP - 900];
export const codeOf = (x, y, z) => [x, y, z].map(v => Math.max(0, Math.min(65535, Math.round((v + 900) / STEP))));

// The byte of a client that says what the hands do; null when it is malformed.
export function readHands(buffer) { const b = new Uint8Array(buffer); return b.length === 2 && b[0] === 3 && (b[1] & 15) < POSES && b[1] >> 4 < HELD ? b[1] : null; }
// One use of a thing: 8 bytes; null when they are malformed.
export function readUse(buffer) {
    if (buffer.byteLength !== 8) return null;
    const v = new DataView(buffer), kind = v.getUint8(1) >> 4, state = v.getUint8(1) & 15; if (v.getUint8(0) !== 4 || kind < SEAT || kind > PERSON || state > 1) return null;
    return { kind, state, a: v.getUint16(2, true), b: v.getUint16(4, true), c: v.getUint16(6, true) };
}
const tenths = ms => Math.min(255, Math.max(0, Math.round(ms / 100)));
export function writeHands(list, now) {      // of [{id, hands, since}]
    const b = new Uint8Array(4 + 8 * list.length), v = new DataView(b.buffer); v.setUint8(0, 3); v.setUint16(2, list.length, true);
    list.forEach((s, i) => { const o = 4 + 8 * i; v.setUint32(o, s.id, true); v.setUint8(o + 4, s.hands); v.setUint8(o + 5, tenths(now - s.since)); });
    return b;
}
export function writeUses(list, now) {      // of [{kind, state, a, b, c, who, since}]
    const b = new Uint8Array(4 + 12 * list.length), v = new DataView(b.buffer); v.setUint8(0, 4); v.setUint16(2, list.length, true);
    list.forEach((u, i) => { const o = 4 + 12 * i; v.setUint8(o, u.kind << 4 | u.state); v.setUint8(o + 1, tenths(now - u.since)); v.setUint16(o + 2, u.a, true); v.setUint16(o + 4, u.b, true); v.setUint16(o + 6, u.c, true); v.setUint32(o + 8, u.who, true); });
    return b;
}
