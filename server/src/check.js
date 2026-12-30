// What players send is checked here, before anything is kept or passed on. Nothing in this file knows of the network or the database.
import { createHash } from "node:crypto";
import { RegExpMatcher, englishDataset, englishRecommendedTransformers } from "obscenity";
import { judge } from "./words.js";
import schools from "../../web/schools.json";
import { HEAD_MOST, LITE_MOST, checkHead, checkLite } from "./head.js";

// Thrown with a status and words for the player; becomes {"error": words}.
export class Refusal extends Error { constructor(status, words, headers) { super(words); this.status = status; this.headers = headers; } }
const refuse = words => { throw new Refusal(400, words); };

// ---- names ----

const rude = new RegExpMatcher({ ...englishDataset.build(), ...englishRecommendedTransformers });
const ANYWHERE = ["fuck", "nigger", "nigga", "cunt", "faggot", "bitch", "pussy", "whore", "vagina", "blowjob", "deepthroat", "gangbang", "masturbat"];      // refused inside of longer words too
const REAL = new Set(["dick", "hooker", "dyke", "semen", "abo", "bich", "fuk", "phuc"]);      // people are really called that
const ALONE = new Set(["hitler", "nazi", "kkk"]);
const SMALL = new Map([..."ᴀʙᴄᴅᴇꜰɢʜɪᴊᴋʟᴍɴᴏᴘʀꜱᴛᴜᴠᴡʏᴢ"].map((c, i) => [c, "abcdefghijklmnoprstuvwyz"[i]]));      // small capitals: letters to the eye, but to nobody's list of words
// Most words of the list are parts of ordinary names (Harshit, Cummings, Fukuda, Pornthip), so a match counts only when it is a whole word.
function isRude(name) {
    const plain = name.normalize("NFKD").replace(/\p{M}/gu, "").replace(/[\u1d00-\u1d22\u0262-\u029f\ua730\ua731]/g, c => SMALL.get(c) || c).toLowerCase().replace(/(?<=(?<!\p{L})\p{L})[ .'-]+(?=\p{L}(?!\p{L}))/gu, "");      // f.u.c.k is one word
    const read = plain.replace(/[0134]/g, d => ({ 0: "o", 1: "i", 3: "e", 4: "a" })[d]), letter = c => c !== undefined && /[\p{L}\p{N}]/u.test(c);
    if (ANYWHERE.some(w => read.includes(w)) || plain.split(/[^\p{L}\p{N}]+/u).some(w => ALONE.has(w))) return true;
    return rude.getAllMatches(plain).some(m => {
        if (letter(plain[m.startIndex - 1]) || letter(plain[m.endIndex + 1]) && !/^(s|z)(?![\p{L}\p{N}])/u.test(plain.slice(m.endIndex + 1))) return false;
        const word = plain.slice(m.startIndex, m.endIndex + 1); return /\p{L}/u.test(word) && !REAL.has(word);      // 455 is a number, not three letters
    });
}

// The scripts that people write their names in today. Of the others (cuneiform, hieroglyphs) some letters are as wide as a whole line.
const SCRIPT = "Latin Greek Cyrillic Armenian Hebrew Arabic Syriac Thaana Devanagari Bengali Gurmukhi Gujarati Oriya Tamil Telugu Kannada Malayalam Sinhala Thai Lao Tibetan Myanmar Georgian Hangul Ethiopic Cherokee Canadian_Aboriginal Khmer Mongolian Hiragana Katakana Bopomofo Han Yi Tifinagh Nko Adlam Osage Javanese Balinese Meetei_Mayek Ol_Chiki Chakma".split(" ").map(s => `\\p{Script_Extensions=${s}}`).join("");
const FOREIGN = new RegExp(`(?![${SCRIPT}])\\p{L}`, "u"), ALIKE = ["Latin", "Greek", "Cyrillic", "Armenian", "Cherokee", "Canadian_Aboriginal", "Tifinagh"].map(s => new RegExp(`\\p{Script=${s}}`, "u"));      // these have letters that look like each other's

export function checkName(name) {
    if (typeof name !== "string" || name.length > 200) refuse("Please tell us your name.");
    // Letters in fancy dress (mathematical, full width, raised) become plain ones; only those, because the same would take Thai vowels apart.
    name = name.replace(/[\u1d2c-\u1d6a\u2070-\u209f\u2100-\u214f\ufb00-\ufdff\ufe70-\ufefc\uff00-\uffef\u{1d400}-\u{1d7ff}]/gu, c => c.normalize("NFKC")).normalize("NFC").replace(/[\u2019\u02bc]/g, "'").replace(/[\u2010\u2011]/g, "-").replace(/[ \t\u00a0]+/g, " ").trim();
    const n = [...name].length;
    if (n < 2 || n > 24) refuse("A name has 2 to 24 characters.");
    // Letters of any script and the marks on them. Some "letters" are blank (the Hangul fillers) and a pile of marks climbs over the neighbours.
    if (!/^[\p{L}\p{M}\p{Nd} .'-]+$/u.test(name) || FOREIGN.test(name) || /[\p{Default_Ignorable_Code_Point}\p{Me}\u2800]/u.test(name) || /\p{M}{4}|^\p{M}/u.test(name)) refuse("A name can have letters, digits, spaces, dots, apostrophes and hyphens.");
    if (!/\p{L}/u.test(name)) refuse("A name needs at least one letter.");
    if (name.split(/[ .'-]+/).some(w => ALIKE.filter(a => a.test(w)).length > 1)) refuse("Please write each word of your name in one alphabet.");
    if (isRude(name) || judge(name, { name: true })) refuse("Please choose another name.");
    return name;
}

const schoolIds = new Set(schools.map(s => s.id));
export function checkSchool(id) { if (!schoolIds.has(id)) refuse("Please choose your school from the list."); return id; }

// ---- what is said ----

export const LINE_MOST = 200;
// A line as it is passed on: one line, without what cannot be seen or turns the writing round (the joiners of emoji and of Persian stay), and no piles of marks. Null when nothing is left.
export function tidyLine(text) {
    if (typeof text !== "string" || !text.isWellFormed()) return null;
    text = text.normalize("NFC").replace(/[\p{Cc}\p{Zl}\p{Zp}]+/gu, " ").replace(/(?![\u200c\u200d\ufe0e\ufe0f\u{e0020}-\u{e007f}])[\p{Default_Ignorable_Code_Point}\p{Cf}\p{Co}\p{Cn}\u2800]/gu, "").replace(/(\p{M}{3})\p{M}+/gu, "$1").replace(/\s+/g, " ").trim();
    return /[^\s\p{M}\p{Cf}]/u.test(text) ? text : null;
}
export const hasLink = text => /:\/\/|\bwww\.|[\p{L}\p{N}-]\.(?:com|org|net|edu|gov|io|gg|me|tv|co|app|dev|ly|xyz|info|link|shop|site|online|ru|cn|de|uk|be|to|cc|biz|club|live|top|vip)(?![\p{L}\p{N}])/iu.test(text);

// ---- looks ----

const WEAR = ["hood", "bag", "coat", "jacket", "scarf", "tote", "sling", "muffs", "vest"];
const NUMBERS = { body: [0, 7, 0], hair: [0, 15, 0], outfit: [0, 2, 0], cap: [0, 2, 0], low: [0, 6, 0] }, MAYBE = { style: [0, 5], over: [3, 5], denim: [0, 1], glasses: [0, 5] } /* left out where missing: the engine then chooses */, SIZES = { height: [.8, 1.2, 1], wide: [.8, 1.3, 1] };      // least, most, when missing
const COLOURS = { hairC: "2a2422", skin: "c08a6a", top: "1a1b1e", legs: "45608a", shoes: "c9c6be", bagC: "1b1c1f", capC: "733042", skirt: "1c1d20" }, MAYBE_COLOURS = ["glassC"];
// Always gives a whole look: a number out of range is moved into it, what makes no sense becomes the usual value, other keys are dropped.
// "face" is not taken from here: only the server says which face somebody has.
export function checkLook(look) {
    if (look === null || typeof look !== "object" || Array.isArray(look)) refuse("The character is missing.");
    const out = { v: 1 }, num = (v, [lo, hi, usual]) => typeof v === "number" && Number.isFinite(v) ? Math.min(hi, Math.max(lo, v)) : usual;
    for (const k in NUMBERS) out[k] = Math.round(num(look[k], NUMBERS[k]));
    for (const k in MAYBE) if (typeof look[k] === "number" && Number.isFinite(look[k])) out[k] = Math.round(num(look[k], [...MAYBE[k], 0]));
    for (const k in SIZES) out[k] = Math.round(num(look[k], SIZES[k]) * 1000) / 1000;
    for (const k in COLOURS) out[k] = typeof look[k] === "string" && /^[0-9a-f]{6}$/i.test(look[k]) ? look[k].toLowerCase() : COLOURS[k];
    for (const k of MAYBE_COLOURS) if (typeof look[k] === "string" && /^[0-9a-f]{6}$/i.test(look[k])) out[k] = look[k].toLowerCase();
    out.wear = Array.isArray(look.wear) ? WEAR.filter(w => look.wear.includes(w)) : [];
    out.face = null;
    return out;
}

// ---- faces ----

export { HEAD_MOST, LITE_MOST };
export const FACE_MOST = 160 * 1024;
const SCAN = Buffer.from([0xff, 0xda]), SHAPE = 48 * 48 * 3, HEAD = 12, FACE_WORDS = "That picture could not be used. Please try another one.";

// Width and height from the frame header of a JPEG. Everybody's browser unpacks this picture, so one that claims to be enormous must not get in, nor one that is drawn over thousands of times (an honest one has 1 to 12 scans).
function jpegSize(b) {
    if (b.length < 20 || b[0] !== 0xff || b[1] !== 0xd8 || b[2] !== 0xff) return null;
    for (let i = 0, n = 0; (i = b.indexOf(SCAN, i)) >= 0; i += 2) if (++n > 24) return null;
    for (let i = 2; i + 9 < b.length;) {
        if (b[i] !== 0xff) return null;
        const m = b[i + 1];
        if (m === 0xff) { i++; continue; }
        if (m === 0xc0 || m === 0xc1 || m === 0xc2) return [b[i + 7] << 8 | b[i + 8], b[i + 5] << 8 | b[i + 6]];
        if (m === 0xda || m === 0xd9 || m < 0xc0) return null;
        const n = b[i + 2] << 8 | b[i + 3];
        if (n < 2) return null;
        i += 2 + n;
    }
    return null;
}

// base64 of the file of a face ("FACE" 1, docs/ONLINE.md) or of a whole head ("HEAD" 2, docs/OWNHEADS.md), for somebody with this body -> {hash, data}. A head sits on every body, an old face only on the one that it was made for
export const isHead = data => Buffer.from(data).toString("latin1", 0, 5) === "HEAD\x02";
export function checkFace(text, body) {
    if (typeof text !== "string" || !/^[A-Za-z0-9+/]+={0,2}$/.test(text)) refuse(FACE_WORDS);
    if (text.length > Math.ceil(HEAD_MOST / 3) * 4) refuse("That picture is too large.");
    let b = Buffer.from(text, "base64"); const kind = b.toString("latin1", 0, 5);
    if (b.length > (kind === "HEAD\x02" ? HEAD_MOST : FACE_MOST)) refuse("That picture is too large.");
    if (kind === "HEAD\x02") try { b = checkHead(b); } catch { refuse(FACE_WORDS); } else if (checkOld(b) !== body) refuse("That picture was made for another figure. Please take it again.");
    return named(b);
}
const named = b => ({ hash: createHash("sha1").update(b).digest("hex").slice(0, 16), data: new Uint8Array(b).buffer });
// The light copy that came with a whole head -> the same, or null: nobody is turned away for it, the whole head does its work
export function liteOf(text, face) {
    if (!face || !isHead(face.data) || typeof text !== "string" || text.length > Math.ceil(LITE_MOST / 3) * 4 || !/^[A-Za-z0-9+/]+={0,2}$/.test(text)) return null;
    try { return named(checkLite(Buffer.from(text, "base64"))); } catch { return null; }
}
function checkOld(b) {
    if (b.length < HEAD + SHAPE + 20 || b.toString("latin1", 0, 4) !== "FACE" || b[4] !== 1 || b[6] || b[7]) refuse(FACE_WORDS);
    if (b.readUInt32LE(8) !== b.length - HEAD - SHAPE) refuse(FACE_WORDS);
    const size = jpegSize(b.subarray(HEAD, b.length - SHAPE));
    if (!size || size[0] !== 512 || size[1] !== 512) refuse(FACE_WORDS);
    return b[5];
}

// ---- movement ----

// The 20 bytes of a client; null when they are malformed, false when the place is off the map.
export function readMove(buffer) {
    if (buffer.byteLength !== 20) return null;
    const v = new DataView(buffer);
    if (v.getUint8(0) !== 1) return null;
    const x = v.getFloat32(8, true), y = v.getFloat32(12, true), z = v.getFloat32(16, true);
    if (!(Math.abs(x) < 700 && Math.abs(y) < 900 && z > -20 && z < 300)) return false;      // false for NaN as well
    return { state: v.getUint8(1) & 31, pitch: v.getInt8(2), speed: v.getUint8(3), heading: v.getUint16(4, true), view: v.getUint16(6, true), x, y, z };
}

export const ENTRY = 24, TOP = 12;
export function writeMoves(list, now) {
    const b = new Uint8Array(TOP + ENTRY * list.length), v = new DataView(b.buffer);
    v.setUint8(0, 2); v.setUint16(2, list.length, true); v.setFloat64(4, now / 1000, true);
    list.forEach(({ id, move: m, at }, i) => {
        const o = TOP + ENTRY * i;
        v.setUint32(o, id, true); v.setUint8(o + 4, m.state); v.setInt8(o + 5, m.pitch); v.setUint16(o + 6, m.heading, true); v.setUint16(o + 8, m.view, true);
        v.setUint8(o + 10, m.speed); v.setUint8(o + 11, Math.min(255, Math.max(0, now - at)));
        v.setFloat32(o + 12, m.x, true); v.setFloat32(o + 16, m.y, true); v.setFloat32(o + 20, m.z, true);
    });
    return b;
}
// The same message without its entry i: nobody is told where they are themselves.
export function withoutMove(b, i) {
    const o = TOP + ENTRY * i, r = new Uint8Array(b.length - ENTRY);
    r.set(b.subarray(0, o)); r.set(b.subarray(o + ENTRY), o);
    new DataView(r.buffer).setUint16(2, (r.length - TOP) / ENTRY, true);
    return r;
}

// ---- how it ran on a device ----

// What "Test this device" of the page sends when the player presses "Send result". It must be exactly this and nothing else: a longer list would be the way in which something about the person creeps in one day.
// v 2 says for each place also what the page and the card worked there, how much was drawn, and how it went with nothing left out; pages from before send v 1.
// v 3 says beside all of v 2 how the start went, what each pass of a picture costs, how much memory was asked for and what this browser can do; null where it is not known.
export const RESULT_MOST = 4096, PLACES = ["way", "avery", "low", "lawn", "broadway"], HEADS = ["heads0", "heads8", "heads20"] /* behind the way: twenty people of whom so many wear heads of their own; all three or none, only in v 2 */;
const BROWSER = /^(Chrome|Edge|Firefox|Safari|Opera|Samsung Internet|Other) \d{1,3} on (Windows|macOS|Linux|ChromeOS|Android|iPhone|iPad|other)$/;
const START = { index: 1, net: 1, programs: 1, enter: 1, seen: 1, all: 1, world: 1, grass: 1, skyline: 1, long: 0, fetched: 1, kept: 1, cores: 0 }, MEMORY = ["heap", "used", "buffers", "textures", "most", "grows"], CAN = ["half", "etc", "astc", "bc", "multi", "clock"], WAYS = 15;
export function checkResult(b) {
    const words = "This result could not be read. Please test again.", no = () => refuse(words), only = (o, keys) => o !== null && typeof o === "object" && !Array.isArray(o) && Object.keys(o).length === keys.length && keys.every(k => Object.hasOwn(o, k)) || no();
    const num = (v, lo, hi, places) => typeof v === "number" && v >= lo && v <= hi ? +v.toFixed(places) : no(), whole = (v, lo, hi) => Number.isInteger(v) ? num(v, lo, hi, 0) : no(), row = (a, n, f) => Array.isArray(a) && a.length === n ? a.map(f) : no();
    only(b, ["v", "gpu", "screen", "browser", "tier", "drawn", "lines", "left", "places", "load", "mb", "kept", "trial", ...b?.v === 2 || b?.v === 3 ? ["full", "few"] : [], ...b?.v === 3 ? ["start", "cost", "memory", "can", "beat", "phone", "even", "hour", "loops", ...Object.hasOwn(b, "near") ? ["near"] : []] : []]); const most = b.v === 3, more = b.v === 2 || most; if (b.v !== 1 && !more) no(); const heads = more && b.places !== null && typeof b.places === "object" && HEADS.some(p => Object.hasOwn(b.places, p)) ? HEADS : []; only(b.places, [...PLACES, ...heads]); if (more) only(b.full, PLACES.slice(1)); if (most) { if (b.start !== null) only(b.start, Object.keys(START)); if (b.cost !== null) only(b.cost, PLACES.slice(1)); only(b.memory, MEMORY); only(b.can, [...CAN, "corner", "size", "layers"]); }
    const ms = v => num(v, 0, 60000, 1), maybe = v => v === null ? null : ms(v), AT = [maybe, v => num(v, 0, 1, 2), v => whole(v, 0, 3), v => whole(v, 1, 240), v => whole(v, 0, 1e6), v => whole(v, 0, 1e6)];      // the card (null: the browser has no clock for it), share of the lines, work left out, pictures a second aimed at, draws, thousand triangles
    if (typeof b.gpu !== "string" || !/^[\x20-\x7e]{1,160}$/.test(b.gpu) || typeof b.browser !== "string" || !BROWSER.test(b.browser) || typeof b.kept !== "boolean") no();
    return {
        v: b.v, gpu: b.gpu, screen: row(b.screen, 3, (v, i) => i < 2 ? whole(v, 100, 20000) : num(v, .25, 10, 2)), browser: b.browser, tier: whole(b.tier, 0, 2), drawn: row(b.drawn, 2, v => whole(v, 16, 20000)),
        lines: num(b.lines, 0, 1, 2), left: whole(b.left, 0, 7), places: Object.fromEntries([...PLACES, ...heads].map(p => [p, more && !heads.includes(p) ? row(b.places[p], 11, (v, i) => i < 5 ? ms(v) : AT[i - 5](v)) : row(b.places[p], 4, ms)])), load: num(b.load, 0, 7200, 1), mb: num(b.mb, 0, 4000, 1), kept: b.kept, trial: b.trial === null ? null : row(b.trial, 3, v => num(v, 0, 1e6, 1)),
        ...more ? { full: Object.fromEntries(PLACES.slice(1).map(p => [p, row(b.full[p], 6, (v, i) => i < 3 ? ms(v) : i === 3 ? maybe(v) : whole(v, 0, 1e6))])), few: b.few === null ? null : row(b.few, 2, (v, i) => i ? ms(v) : PLACES.indexOf(v) > 0 ? v : no()) } : {},
        ...most ? {
            start: b.start === null ? null : Object.fromEntries(Object.entries(START).map(([k, places]) => [k, b.start[k] === null ? null : num(b.start[k], 0, k === "long" ? 600000 : k === "cores" ? 1024 : 7200, places)])),
            cost: b.cost === null ? null : Object.fromEntries(PLACES.slice(1).map(p => [p, row(b.cost[p], WAYS, maybe)])), memory: Object.fromEntries(MEMORY.map(k => [k, b.memory[k] === null ? null : num(b.memory[k], 0, 65536, 0)])),
            can: { ...Object.fromEntries(CAN.map(k => [k, typeof b.can[k] === "boolean" ? b.can[k] : no()])), corner: whole(b.can.corner, 0, 2), size: whole(b.can.size, 1024, 65536), layers: whole(b.can.layers, 256, 65536) }, beat: whole(b.beat, 1, 1000), phone: b.phone === null ? null : whole(b.phone, 0, 3), even: num(b.even, 0, 1, 2), hour: b.hour === null ? null : row(b.hour, 2, (v, k) => k ? num(v, 0, 60000, 1) : whole(v, 0, 3)), loops: b.loops === null ? null : whole(b.loops, 0, 1), ...Object.hasOwn(b, "near") ? { near: b.near === null ? null : num(b.near, 0, 1, 2) } : {},
        } : {},
    };
}

// What "Send what went wrong" sends (web/start.js): the last things that went wrong in one tab, at most three. The words are those of the program, never of the player; again exactly this and nothing else.
const STAGES = ["start", "download", "world", "programs", "picture", "walk"];
export const isFault = b => Object.hasOwn(b, "faults");
export function checkFault(b) {
    const no = () => refuse("This could not be read. Please load the page again."), only = (o, keys) => o !== null && typeof o === "object" && !Array.isArray(o) && Object.keys(o).length === keys.length && keys.every(k => Object.hasOwn(o, k)) || no();
    const text = (v, most) => typeof v === "string" && v.length <= most && /^[\x20-\x7e]+$/.test(v) ? v : no(), num = (v, lo, hi, places) => typeof v === "number" && v >= lo && v <= hi ? +v.toFixed(places) : no();
    only(b, ["v", "gpu", "browser", "faults"]); if (b.v !== 1 || typeof b.browser !== "string" || !BROWSER.test(b.browser) || !Array.isArray(b.faults) || b.faults.length < 1 || b.faults.length > 3) no();
    return { v: 1, gpu: text(b.gpu, 160), browser: b.browser, faults: b.faults.map(f => { only(f, ["words", "stage", "tier", "share", "took"]); if (!STAGES.includes(f.stage) || ![0, 1, 2].includes(f.tier)) no(); return { words: text(f.words, 200), stage: f.stage, tier: f.tier, share: num(f.share, .3, 1, 2), took: num(f.took, 0, 1e6, 1) }; }) };
}
