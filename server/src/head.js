// The file of a player's own head, "HEAD" 2 (docs/OWNHEADS.md), as a stranger sent it. Every browser and engine that meets this player reads it, so nothing goes on to them that is not wholly understood:
// what we know is unpacked and looked through, and must be right; what we do not know (unknown parts, gaps, what lies behind) is left out, and the file is written anew without it.
import { inflateSync } from "node:zlib";
import { COMING, MOST_STEPS, SIZES, TRIANGLES, assemble, formHead, formIn, kindIn, kindSize, lidsIn, movesIn, partsOf, toneIn } from "../../web/ownhead/file.js";

export const HEAD_MOST = 512 * 1024;
const FAR = .6 /* metres from here: */, MIDDLE = [0, 0, 1.6], LID = 3000 /* .01 mm: so far a shape may move a corner farther than the mean head's */, SCANS = 24, BESIDE = 8192, MUST = ["MOVE", "COLR", "FOLD", "TONE"];
const no = why => { throw new Error("not a head: " + why); };

// zlib that may become so many bytes and no more, and is over where the part is over
function inflated(b, most) {
    let r; try { r = inflateSync(b, { maxOutputLength: Math.max(1, most), info: true }); } catch (e) { no(e.message); } const { buffer, engine } = r;
    if (engine.bytesWritten !== b.length) no("something behind the stream"); return buffer;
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

const PART = {
    MOVE(b) { const v = movesIn(inflated(b, SIZES.MOVE)); for (let c = 0; c < 3; c++) within(v, c, -MOST_STEPS, MOST_STEPS); },
    OPEN(b) { if (inflated(b, SIZES.OPEN).length !== SIZES.OPEN) no("openness"); },
    LIDS(b) { for (const { step, by } of lidsIn(inflated(b, SIZES.LIDS))) for (let i = 0; i < by.length; i++) if (by[i] * step > LID || by[i] * step < -LID) no("lids"); },
    TONE(b) { const { eyes: e } = toneIn(b), o = b.length - 24; if (b.length !== (COMING.limbs ? 44 : 40) || b[o - 1] || COMING.limbs && b[o - 2] || !near(e[0], e[1], e[2], .3) || !near(e[3], e[4], e[5], .3)) no("tone"); },
    COLR(b) { picture(b, 512, 2048); }, FOLD(b) { picture(b, 512, 512); }, THIN(b) { picture(b, 16, 256); },
    KIND(b) { const k = kindIn(b); if (b.length < kindSize() || COMING.more && k.hair > 63 && k.hair !== 255 || k.form > 8 || k.beard > 4 || k.glasses > 1 || COMING.more && (k.build > 7 || k.height < .8 || k.height > 1.2 || k.wide < .8 || k.wide > 1.3)) no("kind"); return b.length > kindSize() ? b.subarray(0, kindSize()) : b; },
    form(b, name) {
        const h = formHead(name, b), raw = inflated(h.packed, h.size); if (raw.length !== h.size || b[11] || b[28] || b[29] || b[30] || b[31] || h.kind > 4 || h.flags > 7) no(name); const ranges = formIn(name, raw, true); if (raw.length > 24 && ranges.tinted !== COMING.tint) no("another form");
        for (const { p, tri } of ranges) { if (p.length > 3 * tri.length) no("corners that nothing uses"); for (let c = 0; c < 3; c++) within(p, c, MIDDLE[c] - FAR, MIDDLE[c] + FAR); }
        if (h.colour) picture(h.colour, 16, 1024); if (h.cover) { if (!h.colour) no("coverage of nothing"); picture(h.cover, 16, 1024); }
    },
};
// Throws when anything is wrong with it -> {body: whom it was made for, bytes: the file as it may go on to others}
export function checkHead(b) {
    const { body, parts } = partsOf(b), list = []; if (MUST.some(k => !parts.has(k))) no("something is missing");
    for (const [name, p] of parts) { const look = name in TRIANGLES ? PART.form : Object.hasOwn(PART, name) && name !== "form" ? PART[name] : null; if (look) list.push([name, look(p, name) || p]); } return { body, bytes: Buffer.from(assemble(body, list).buffer) };
}
