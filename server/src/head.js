// The file of a player's own head, "HEAD" 2 (docs/OWNHEADS.md), as a stranger sent it. Every browser and engine that meets this player reads it, so nothing is let through that is not wholly understood:
// parts without a name in our list, gaps between the parts, bytes behind a picture or a zlib stream, all are refused. A page that writes something new needs a server that knows it first.
import { inflateSync } from "node:zlib";
import { MOST_PARTS, SIZES, TRIANGLES, formHead, formIn, kindIn, lidsIn, movesIn, partsOf, toneIn } from "../../web/ownhead/file.js";

export const HEAD_MOST = 512 * 1024;
const REACH = 1600 /* steps of .05 mm: 8 cm */, FAR = .6 /* metres from here: */, MIDDLE = [0, 0, 1.6], SCANS = 24, BESIDE = 8192, MUST = ["MOVE", "COLR", "FOLD", "TONE"], KNOWN = new Set([...MUST, "LIDS", "HAIR", "BEAR", "GLAS", "KIND"]);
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
const picture = (b, ...sides) => { const [w, h] = wholeJpeg(b); if (w !== h || !sides.includes(w)) no("a picture of another size"); };
const near = (x, y, z, far) => Math.abs(x - MIDDLE[0]) <= far && Math.abs(y - MIDDLE[1]) <= far && Math.abs(z - MIDDLE[2]) <= far;      // false for NaN too

// one loop for all of it: it is quick from the first head on, because the moves have warmed it up
function within(v, c, lo, hi) { for (let i = c; i < v.length; i += 3) if (!(v[i] >= lo && v[i] <= hi)) no("too far from the head"); }

const PART = {
    MOVE(b) { const v = movesIn(inflated(b, SIZES.MOVE)); for (let c = 0; c < 3; c++) within(v, c, -REACH, REACH); },
    LIDS(b) { lidsIn(inflated(b, SIZES.LIDS)); },
    TONE(b) { const { eyes: e } = toneIn(b); if (b[18] || b[19] || !near(e[0], e[1], e[2], .3) || !near(e[3], e[4], e[5], .3)) no("tone"); },
    COLR(b) { picture(b, 1024, 512); }, FOLD(b) { picture(b, 512); },
    KIND(b) { kindIn(b); if (b[1] > 63 && b[1] !== 255 || b[2] > 7 || b[3] > 3 || b[4] < 160 || b[4] > 240 || b[5] < 160 || b[6] || b[7]) no("kind"); },
    form(b, name) {
        const h = formHead(name, b), { corners: n, triangles: m, origin: o } = h; if (b[3] || h.kind > (name === "HAIR" ? 4 : 0) || h.flags > 31 || h.step > 1e-4 || !near(...o, 2 * FAR)) no(name);
        for (let k = 0; k < 3; k++) if (n[k] > 3 * m[k]) no("corners that nothing uses");
        for (const { p } of formIn(inflated(h.packed, h.size), h, true)) for (let c = 0; c < 3; c++) within(p, c, MIDDLE[c] - FAR, MIDDLE[c] + FAR);
        const [w, t] = wholeJpeg(h.colour), [a, c] = wholeJpeg(h.cover); if (w !== a || t !== c || !w || !t || w > 1024 || t > 1024) no("pictures of other sizes");
    },
};
// Throws when anything is wrong with it; gives the body that it was made for.
export function checkHead(b) {
    const { body, parts } = partsOf(b); let size = 8 + 12 * parts.size; if (parts.size > MOST_PARTS || MUST.some(k => !parts.has(k))) no("something is missing");
    for (const [name, p] of parts) { if (!KNOWN.has(name)) no("an unknown part"); size += p.length; } if (size !== b.length) no("something between the parts");      // they do not overlap (partsOf), so nothing is left over
    for (const [name, p] of parts) (name in TRIANGLES ? PART.form : PART[name])(p, name); return body;
}
