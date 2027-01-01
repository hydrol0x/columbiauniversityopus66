// What is stopped and what is not (src/words.js). Runs without the server. harmless.txt: lines that people write; tries.mjs: ways round it.
import test from "node:test"; import assert from "node:assert/strict"; import { readFileSync } from "node:fs";
import { FULL_LIST } from "./stand/cloud.mjs"; import { DISGUISES, LINES, STRONG, plain } from "./tries.mjs";
const { judge, swearing } = await import("../src/words.js");
const harmless = readFileSync(new URL("harmless.txt", import.meta.url), "utf8").trim().split("\n"), hide = s => plain(s).slice(0, 60);      // what a failing test prints does not spell anything out either

test(`${harmless.length} harmless lines pass`, () => { assert.ok(harmless.length >= 300); assert.deepEqual(harmless.filter(l => judge(l)), []); assert.deepEqual(harmless.filter(l => judge(l, { name: true })), [], "as names"); });
test("all of them one after the other in short lines", () => { let before = ""; const bad = []; for (const l of harmless) { if (judge(l, { before })) bad.push(before + " + " + l); before = l.length <= 12 ? (before + " " + l).slice(-60) : ""; } assert.deepEqual(bad, []); });
test(`${STRONG.length * Object.keys(DISGUISES).length} tries are caught`, () => {
    const through = []; let n = 0; for (const [how, f] of Object.entries(DISGUISES)) for (const w of STRONG) { n++; if (judge(f(w)) !== "slur") through.push(how + ": " + plain(w)); } assert.ok(n >= 300); assert.deepEqual(through, []);
});
test(`${LINES.length} threats and insults are caught`, () => assert.deepEqual(LINES.filter(l => !judge(l)).map(hide), []));
test("what somebody found who tried to get round it", () => { const found = readFileSync(new URL("found.txt", import.meta.url), "utf8").trim().split("\n"); assert.ok(found.length > 80); assert.deepEqual(found.filter(l => !judge(plain(l))), []); });
test("whoever offers help or tells of a threat is not stopped", () => { for (const l of ["call 988 if you want to kill yourself", "someone said i will kill you, i'm scared", "please don't ever kill yourself", "saying kys is not ok", "he told me \"kill yourself\" and i blocked him", "hitler wanted to kill the jews"]) assert.equal(judge(l), null, l); });
test("spelled over several lines", () => {
    for (const w of STRONG) { const c = [...w]; assert.equal(judge(c.at(-1), { before: c.slice(0, -1).join(" ") }), "slur", hide(w)); const at = /^(av|sn|re|ph)/.test(plain(w)) ? 2 : 1; assert.equal(judge(w.slice(at), { before: w.slice(0, at) }), "slur", hide(w)); }
    assert.equal(judge(plain("lbhefrys"), { before: plain("xvyy") }), "threat"); assert.equal(judge("hello", { before: "h e l l" }), null); assert.equal(judge("see you", { before: plain("avttre") }), null, "what stood in the line before is not counted twice");
});
test("swearing is marked, and only swearing", { skip: !FULL_LIST && "the package with the list is not installed" }, () => {
    const s = plain("jung gur shpx vf guvf fu1g"); assert.deepEqual(swearing(s), [[9, 13], [22, 26]]); assert.equal(judge(s), null); for (const l of ["Hancock", "class pass grass", "Dick Cavett", "Bích Ngọc", "Scunthorpe", "summa cum laude", "cocktail", "title", "assess", "shiitake"]) assert.deepEqual(swearing(l), [], l);
});
test("it is quick, whatever is sent", () => { for (const l of ["n".repeat(200), "n ".repeat(100), "ni".repeat(100), "n*".repeat(100), "\u0301".repeat(200), "|\\".repeat(100), "you are such a ".repeat(13), "i will ".repeat(28), "kill you all ".repeat(16), "gas you all all ".repeat(12), "just just die ".repeat(14), "i hate the ".repeat(18)]) { const t = performance.now(); judge(l, { before: l.slice(0, 80) }); swearing(l); assert.ok(performance.now() - t < 60, `${l.slice(0, 8)}: ${performance.now() - t} ms`); } });
