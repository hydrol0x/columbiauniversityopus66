// What flies or rolls beside its owner: drone, skateboard, pogo stick, bicycle (docs/ONLINE.md, "What is out"). One message for all of them; the server does not know the kinds, so a new one needs nothing here.

export const KINDS = 16, SIZE = 24, ENTRY = 28;
// The 24 bytes of a client; null when they are malformed, false when the place is off the map. Kind 0: put away.
export function readOut(buffer) {
    if (buffer.byteLength !== SIZE) return null; const v = new DataView(buffer), kind = v.getUint8(1); if (v.getUint8(0) !== 5 || kind >= KINDS || v.getUint16(10, true)) return null;
    const x = v.getFloat32(12, true), y = v.getFloat32(16, true), z = v.getFloat32(20, true); if (kind && !(Math.abs(x) < 700 && Math.abs(y) < 900 && z > -20 && z < 300)) return false;
    return { kind, state: v.getUint8(2), speed: v.getUint8(3), yaw: v.getUint16(4, true), pitch: v.getInt16(6, true), roll: v.getInt16(8, true), x, y, z };
}
export function writeOuts(list) {      // of [{id, kind, ...}]
    const b = new Uint8Array(4 + ENTRY * list.length), v = new DataView(b.buffer); v.setUint8(0, 5); v.setUint16(2, list.length, true);
    list.forEach((t, i) => { const o = 4 + ENTRY * i; v.setUint32(o, t.id, true); v.setUint8(o + 4, t.kind); if (!t.kind) return; v.setUint8(o + 5, t.state); v.setUint8(o + 6, t.speed); v.setUint16(o + 8, t.yaw, true); v.setInt16(o + 10, t.pitch, true); v.setInt16(o + 12, t.roll, true); v.setFloat32(o + 16, t.x, true); v.setFloat32(o + 20, t.y, true); v.setFloat32(o + 24, t.z, true); });
    return b;
}
