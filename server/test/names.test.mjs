// Which names get in. Runs without the server: the names go through the same code.
import test from "node:test";
import assert from "node:assert/strict";
import { registerHooks } from "node:module";
// The bundler takes a .json without being told what it is, node wants to be told.
registerHooks({ load(url, context, next) { return next(url, url.endsWith(".json") ? { ...context, importAttributes: { type: "json" } } : context); } });
const { checkName, checkLook, checkSchool } = await import("../src/check.js");

test("names that people have", () => {
    for (const n of ["Ada", "  Ada   Lovelace ", "José", "Zoë", "O'Brien", "O\u2019Brien", "Anne-Marie", "J. R. Smith", "李明", "محمد", "Дмитрий", "अनिरुद्ध", "ชลธิชา", "김민준", "Nguyễn Văn Phúc", "Harshit", "Akshit Dikshit", "Shital", "Cummings", "Fukuda", "Pornthip", "Hancock", "Cassandra", "Dick Cheney", "Semen Petrov", "Van Dyke", "Hooker", "Titus", "Nigel", "Analise", "Bich Ngoc", "Fagan", "Slutsky", "Ada 2", "Ada 455", "Player 717", "Essex", "Raper", "Дмитрий Smith", "李 Ming", "Ɖela Ɛdzi", "Əli", "Μαρία", "Միհրան", "ኃይሌ", "ᏣᎳᎩ", "さくら", "サクラ子", "박 John", "فاطمة", "רחל", "Ngọc", "Đặng", "K\u0259mal"])
        assert.equal(typeof checkName(n), "string", n);
    assert.equal(checkName("  Ada   Lovelace "), "Ada Lovelace"); assert.equal(checkName("O\u2019Brien"), "O'Brien"); assert.equal(checkName("\u{1d4d0}\u{1d4ed}\u{1d4ea} \uff2c"), "Ada L", "letters in fancy dress become plain ones"); assert.equal(checkName("อำนาจ"), "อำนาจ");
});
test("names that are refused", () => {
    const f = "fu" + "ck";
    for (const n of ["", "A", " A ", "x".repeat(25), "12", "...", "A\u202eda", "A\u200bda", "Ad\u0000a", "A\nda", "<b>Ada</b>", "Ada😀", "\u3164\u3164\u3164", "a\u0301\u0301\u0301\u0301\u0301b", 7, null, {}, undefined, f, "x" + f + "x", f.toUpperCase() + " you", [...f].join("."), [...f].join(" "), "xX f4gg" + "0t", "Hitler", "\u{12031}".repeat(6), "\u{13000}\u{13001}", "A\u20ddda", "\u0410da", "A\u0501a", "S\u03c3phie", "\u15b4\u144c\u1455K", [...f].map(c => ({ f: "\ua730", u: "\u1d1c", c: "\u1d04", k: "\u1d0b" })[c]).join("")])
        assert.throws(() => checkName(n), { status: 400 }, JSON.stringify(n));
});
test("looks are made whole", () => {
    const l = checkLook({ body: 99, hair: "1", height: 7, wide: NaN, skin: "ABCDEF", top: "red", wear: ["bag", "gun", "hood", "bag"], cap: -3, evil: "x".repeat(9999), face: "0123456789abcdef", __proto__: { x: 1 } });
    assert.deepEqual([l.v, l.body, l.hair, l.height, l.wide, l.skin, l.top, l.cap, l.face], [1, 7, 0, 1.2, 1, "abcdef", "1a1b1e", 0, null]);
    assert.ok(!("style" in l) && !("denim" in l)); { const m = checkLook({ style: 99, over: 1, denim: 1, low: 6, wear: ["vest"] }); assert.deepEqual([m.style, m.over, m.denim, m.low, m.wear], [5, 3, 1, 6, ["vest"]]); }
    assert.deepEqual(l.wear, ["hood", "bag"]); assert.ok(!("evil" in l) && JSON.stringify(l).length < 2048);
    { const m = checkLook({ hair: 13, glasses: 9, glassC: "C07A28" }), n = checkLook({ hair: 99, glassC: "red" }); assert.deepEqual([m.hair, m.glasses, m.glassC, n.hair, "glasses" in n, "glassC" in n], [13, 5, "c07a28", 15, false, false]); }      // hair of every kind on every body, glasses only where somebody has them
    for (const bad of [null, [], "x", 3, undefined]) assert.throws(() => checkLook(bad), { status: 400 });
    assert.equal(checkSchool("gs"), "gs"); for (const bad of ["yale", "", null, "__proto__", ["gs"]]) assert.throws(() => checkSchool(bad), { status: 400 });
});
