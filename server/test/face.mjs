// What the tests of the server send, for those with a server and those without.
export const pause = ms => new Promise(r => setTimeout(r, ms));
export function moveBytes({ state = 0, pitch = 0, speed = 0, heading = 0, view = 0, x = 0, y = 0, z = 29 }) {
    const b = new Uint8Array(20), v = new DataView(b.buffer);
    v.setUint8(0, 1); v.setUint8(1, state); v.setInt8(2, pitch); v.setUint8(3, speed); v.setUint16(4, heading, true); v.setUint16(6, view, true); v.setFloat32(8, x, true); v.setFloat32(12, y, true); v.setFloat32(16, z, true); return b;
}
// A face file whose picture has the headers of a JPEG of that size and noise for contents.
export function faceFile({ body = 2, size = 512, bytes = 40000, seed = 1, scans = 1 } = {}) {
    const jpeg = Buffer.alloc(bytes, seed), shape = Buffer.alloc(48 * 48 * 3, 3), head = Buffer.alloc(12);
    Buffer.from([0xff, 0xd8, 0xff, 0xe0, 0, 4, 0, 0, 0xff, 0xc0, 0, 17, 8, size >> 8, size & 255, size >> 8, size & 255, 3, 1, 0x22, 0, 2, 0x11, 1, 3, 0x11, 1, 0xff, 0xda]).copy(jpeg); for (let i = 1; i < scans; i++) jpeg.writeUInt16BE(0xffda, 100 + 10 * i); jpeg[bytes - 2] = 0xff; jpeg[bytes - 1] = 0xd9;
    head.write("FACE"); head[4] = 1; head[5] = body; head.writeUInt32LE(bytes, 8); return Buffer.concat([head, jpeg, shape]);
}
