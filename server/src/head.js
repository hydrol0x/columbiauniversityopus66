// The file of a player's own head, "HEAD" 2 (docs/OWNHEADS.md), as a stranger sent it. Every browser and engine that meets this player reads it, so nothing goes on to them that is not wholly understood:
// what we know is unpacked and looked through, and must be right; what we do not know (unknown parts, gaps, what lies behind) is left out, and the file is written anew without it.
import { inflateSync } from "node:zlib";
import { MOST_STEPS, SIZES, TRIANGLES, assemble, formHead, formIn, grownIn, kindIn, lidsIn, movesIn, partsOf, pointsOf, toneIn } from "../../web/ownhead/file.js";

export const HEAD_MOST = 512 * 1024, LITE_MOST = 50 * 1024;
const FAR = .6 /* metres from here: */, MIDDLE = [0, 0, 1.6], LID = 3000 /* .01 mm: so far a shape may move a corner farther than the mean head's */, SCANS = 24, BESIDE = 8192, MUST = ["MOVE", "COLR", "FOLD", "TONE"];
const no = why => { throw new Error("not a head: " + why); };

// zlib that may become so many bytes and no more, and is over where the part is over
// Real packing makes nothing larger than it was, but for a few bytes. A file of nothing but empty blocks does: it took as long to look through as eight whole heads
function inflated(b, most) {
    if (b.length > most * 1.001 + 64) no("packed larger than it is"); let r; try { r = inflateSync(b, { maxOutputLength: Math.max(1, most), info: true }); } catch (e) { no(e.message); } const { buffer, engine } = r;
    if (engine.bytesWritten !== b.length) no("something behind the stream"); if (b.length > buffer.length * 1.001 + 64) no("packed larger than it is"); return buffer;
}
// The same picture without what is written beside it: notes, a camera's particulars, profiles. Kept are the two short ones that say how its colours are meant. Only for one that wholeJpeg has let through. It is no promise that nothing is hidden in it: words can still stand in the tables or in the picture itself. They harm nobody, since it goes out as bytes and never as a page.
function bare(b) {
    const parts = [b.subarray(0, 2)]; let i = 2; for (;;) {
        const m = b[i + 1]; if (m === 0xff) { i++; continue; } if (m === 0xda) { parts.push(b.subarray(i)); return Buffer.concat(parts); }
        const end = i + 2 + (b[i + 2] << 8 | b[i + 3]); if (!(m >= 0xe0 && m <= 0xef || m === 0xfe) || m === 0xe0 && end - i === 18 || m === 0xee && end - i === 16) parts.push(b.subarray(i, end)); i = end;
    }
}
// Goes through a JPEG from its first byte to its last -> [width, height]. Baseline or progressive with 8 bits, grey or three colours, few scans, little beside the picture (a browser writes a profile of up to 3 KB), and nothing behind it.
export function wholeJpeg(b) {
    if (b[0] !== 0xff || b[1] !== 0xd8) no("no picture");
    for (let i = 2, size = null, scans = 0, beside = 0; i + 1 < b.length;) {
        if (b[i] !== 0xff) break; const m = b[i + 1]; if (m === 0xff) { i++; continue; } if (m === 0xd9) { if (scans && i + 2 === b.length) return size; break; }
        const n = b[i + 2] << 8 | b[i + 3], end = i + 2 + n; if (!(n >= 2 && end < b.length)) break;
        if (m >= 0xc0 && m <= 0xc2) {
            const colours = b[i + 9]; if (size || b[i + 4] !== 8 || colours !== 1 && colours !== 3 || n !== 8 + 3 * colours) break;
            for (let k = 0; k < colours; k++) { const s = b[i + 11 + 3 * k]; if (s !== 0x11 && s !== 0x12 && s !== 0x21 && s !== 0x22) no("a strange picture"); }
            size = [b[i + 7] << 8 | b[i + 8], b[i + 5] << 8 | b[i + 6]];
        } else if (m >= 0xe0 && m <= 0xef || m === 0xfe) { if ((beside += n) > BESIDE) break; } else if (m === 0xda) {
            if (!size || ++scans > SCANS) break; let j = end; for (;;) { j = b.indexOf(0xff, j); if (j < 0) no("a picture without an end"); const c = b[j + 1]; if (c !== 0 && !(c >= 0xd0 && c <= 0xd7)) break; j += 2; } i = j; continue;
        } else if (m !== 0xc4 && m !== 0xdb && m !== 0xdd) break;
        i = end;
    }
    return no("a strange picture");
}
const picture = (b, least, most) => { const [w, h] = wholeJpeg(b); if (w !== h || w < least || w > most || w & w - 1) no("a picture of another size"); };
const near = (x, y, z, far) => Math.abs(x - MIDDLE[0]) <= far && Math.abs(y - MIDDLE[1]) <= far && Math.abs(z - MIDDLE[2]) <= far;      // false for NaN too

// one loop for all of it: it is quick from the first head on, because the moves have warmed it up
function within(v, c, lo, hi) { for (let i = c; i < v.length; i += 3) if (!(v[i] >= lo && v[i] <= hi)) no("too far from the head"); }

const PICTURES = new Set(["COLR", "FOLD", "THIN"]);
const PART = {
    MOVE(b) { const v = movesIn(inflated(b, SIZES.MOVE)); for (let c = 0; c < 3; c++) within(v, c, -MOST_STEPS, MOST_STEPS); },
    OPEN(b) { if (inflated(b, SIZES.OPEN).length !== SIZES.OPEN) no("openness"); },
    LIDS(b) { if (b.length > 65536) no("lids"); /* real ones have one to three thousand */ for (const { step, by } of lidsIn(inflated(b, SIZES.LIDS))) for (let i = 0; i < by.length; i++) if (by[i] * step > LID || by[i] * step < -LID) no("lids"); },
    TONE(b) { const { eyes: e } = toneIn(b); if (b[18] || b[19] || !near(e[0], e[1], e[2], .3) || !near(e[3], e[4], e[5], .3)) no("tone"); },
    COLR(b) { picture(b, 512, 2048); }, FOLD(b) { picture(b, 512, 512); }, THIN(b) { picture(b, 16, 256); },
    KIND(b) { const k = kindIn(b); if (k.hair > 63 || k.build > 7 || k.beard > 4 || k.height < .8 || k.height > 1.2 || k.wide < .8 || k.wide > 1.3 || k.form > 8 || k.glasses > 1) no("kind"); },
    form(b, name) {
        const h = formHead(name, b), raw = inflated(h.packed, h.size); if (raw.length !== h.size || b[11] || b[28] || b[29] || b[30] || b[31] || h.kind > 4 || h.flags > 7) no(name);
        if (h.form === 2) { if (h.colour || h.cover) no("strands need no picture"); const p = pointsOf(grownIn(name, raw)); for (let c = 0; c < 3; c++) within(p, c, MIDDLE[c] - FAR, MIDDLE[c] + FAR); return; }
        for (const { p, tri } of formIn(name, raw, true)) { if (p.length > 3 * tri.length) no("corners that nothing uses"); for (let c = 0; c < 3; c++) within(p, c, MIDDLE[c] - FAR, MIDDLE[c] + FAR); }
        if (h.colour) picture(h.colour, 16, 1024); if (h.cover) { if (!h.colour) no("coverage of nothing"); picture(h.cover, 16, 1024); }
    },
};
// The light copy of a head, for whoever is some metres off (docs/OWNHEADS.md, "The light head"). MIDDLE_CORNERS, FAR_CORNERS: of the two farther ranges of the mean head
const MIDDLE_CORNERS = 3485, FAR_CORNERS = 494, FINEST = 534 /* steps of .15 mm */, LITE_HAIR = 1 << 20, unfold = v => v >>> 1 ^ -(v & 1), word = (b, at, n) => b[at] | b[at + n] << 8;
function dressed(b, name) {      // hair of form 3: for each of two ranges how many corners and how many indexes, then 19 bytes a corner and 2 an index
    let o = 0; for (let r = 0; r < 2; r++) {
        if (o + 8 > b.length) no(name); const n = b.readUInt32LE(o), m = b.readUInt32LE(o + 4); o += 8; if (n > 8000 || m > 9000 || m % 3 || n > m || o + n * 19 + m * 2 > b.length) no(name); const v = new Int32Array(Math.max(n, m));
        for (let c = 0; c < 3; c++, o += n * 2) for (let k = 0; k < n; k++) { v[k] = unfold(word(b, o + k, n)) + (k > 1 ? v[k - 2] : 0) << 16 >> 16; if (Math.abs(v[k]) > FAR * 1000) no("too far from the head"); }
        o += n * 13; for (let k = 0; k < m; k++) { v[k] = unfold(word(b, o + k, m)) + (k > 5 ? v[k - 6] : 0); if (v[k] < 0 || v[k] >= n) no(name); } o += m * 2;
    } if (o !== b.length) no(name);
}
const LITE = {
    MOV1(b) { const n = MIDDLE_CORNERS, v = inflated(b, n * 6); if (v.length !== n * 6) no("corners"); for (let c = 0; c < 3; c++) for (let k = 0, x = 0; k < n; k++) { x += unfold(word(v, c * n * 2 + k, n)); if (x > FINEST || x < -FINEST) no("too far from the head"); } },
    LEAN(b) { const n = inflated(b, (MIDDLE_CORNERS + FAR_CORNERS) * 10).length; if (!n || n % 10) no("slopes"); }, HUNG(b) { if (inflated(b, 576).length !== 576) no("shade"); }, TONE: PART.TONE, KIND: PART.KIND, COLR(b) { picture(b, 64, 256); },
    form(b, name) {
        if (b[0] !== 3) { if (formHead(name, b).form !== 1) no(name); return PART.form(b, name); } if (name === "GLAS" || b.length < 33 || b[1] > 7 || b[2] > 4 || b[11] || b[28] || b[29] || b[30] || b[31]) no(name);
        const size = b.readUInt32LE(12); if (size > LITE_HAIR || b.readUInt32LE(16) !== b.length - 32 || b.readUInt32LE(20) || b.readUInt32LE(24)) no(name); const raw = inflated(b.subarray(32), size); if (raw.length !== size) no(name); dressed(raw, name);
    },
};
const looked = (parts, of) => { const list = []; for (const [name, p] of parts) { const look = name in TRIANGLES ? of.form : Object.hasOwn(of, name) && name !== "form" ? of[name] : null; if (look) look(p, name), list.push([name, PICTURES.has(name) ? bare(p) : p]); } return list; };
export function checkLite(b) {
    if (b.length > LITE_MOST) no("too large"); const { body, parts } = partsOf(b); if (["MOV1", "COLR", "TONE"].some(k => !parts.has(k))) no("something is missing"); if (body > 7) no("body");
    const whole = Buffer.from(assemble(body, looked(parts, LITE)).buffer); if (whole.length > LITE_MOST) no("too large"); /* it grows a little when its parts are put at even places */ return whole;
}
// Throws when anything is wrong with it -> the file as it may go on to others. Its body says only whose neck it was made for: the engine sets it on any
export function checkHead(b) {
    const { body, parts } = partsOf(b); if (MUST.some(k => !parts.has(k))) no("something is missing"); const list = looked(parts, PART); if (body > 7) no("body");
    const whole = Buffer.from(assemble(body, list).buffer); if (whole.length > HEAD_MOST) no("too large"); return whole;
}
