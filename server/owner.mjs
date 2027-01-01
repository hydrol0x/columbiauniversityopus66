#!/usr/bin/env node
// The owner's tools in one command, for Node 18 or newer, with nothing to install (docs/HOSTING.md, "On the day"). The key is read from ADMIN_KEY and never written anywhere; the address from CAMPUS, or the live one.
//   node server/owner.mjs reports            what has been reported, the newest first          close 12 | close all     done with it
//   node server/owner.mjs brake              what is open and what is closed                   brake chat closed        join, chat, voice or photos; closed or open; several at once: brake join closed photos closed
//   node server/owner.mjs lines              public lines of the last hour                     unsay 1766800000000      take one away, on every screen
//   node server/owner.mjs silence 17 1440    neither writing nor speaking for so many minutes   unsilence 17
//   node server/owner.mjs people ada         who has that in the name                          delete 17 --yes          the whole character, for good
//   node server/owner.mjs usage              requests of the last days                         hook                     a trial message to REPORT_HOOK
const LIVE = "https://campus.morningside.workers.dev", BASE = (process.env.CAMPUS || LIVE).replace(/\/+$/, ""), [what = "help", ...rest] = process.argv.slice(2), KEY = process.env.ADMIN_KEY || "";
const stop = words => { console.error(words); process.exit(1); }, clean = v => String(v ?? "").replace(/[\p{Cc}\u202a-\u202e\u2066-\u2069]/gu, " "), number = v => /^\d{1,16}$/.test(v || "") ? v : stop("Which number?"), day = s => s.slice(0, 16).replace("T", " ") + " UTC";
async function ask(method, path, body) {
    let r; try { r = await fetch(BASE + "/api/" + path, { method, headers: { Authorization: "Bearer " + KEY, ...body ? { "Content-Type": "application/json" } : {} }, body: body && JSON.stringify(body) }); } catch { stop("The server cannot be reached: " + BASE); }
    const j = await r.json().catch(() => null); if (!r.ok) stop(`${r.status}: ${clean(j?.error) || "no answer in words"}${r.status === 403 ? " Is ADMIN_KEY right?" : ""}`); return j;
}
const who = p => `${clean(p.name)} (${p.id}${p.school ? ", " + clean(p.school) : ""})`;
function report(r) {
    console.log(`\n#${r.id}  ${day(r.at)}  about ${r.about === "line" ? "a public line" : r.about === "private" ? "private messages" : r.about === "voice" ? "something said aloud" : "the " + r.about}\n  reported: ${who(r.who)}   by: ${who(r.by)}`); if (r.who.face) console.log(`  face: ${BASE}${r.who.face}   (a file for the program, no picture to open)`);
    if (r.line) console.log(`  the line: ${clean(r.line.text)}`); if (r.about === "line" && !r.line) console.log("  the line is not there any more"); if (r.about === "voice") console.log(`  heard: ${r.heard ? day(r.heard) : "the server does not know that it was"}   near: ${r.near.map(who).join(", ") || "nobody"}`);
    for (const l of r.theirs || []) console.log(`    ${l.from === r.who.id ? "them" : "me  "}  ${clean(l.text)}`); if (r.theirs) console.log("    (as the one who reports sent it: it could be made up)"); if (r.about !== "line") return; for (const l of r.lines || []) console.log(`    ${l.who === r.who.id ? ">" : " "} ${who({ id: l.who, name: l.name })}: ${clean(l.text)}`);
}
const DO = {
    async reports() { const { reports } = await ask("GET", "reports"); reports.forEach(report); console.log(reports.length ? `\n${reports.length} open. close NUMBER, close all` : "No reports."); },
    async close() { const all = rest[0] === "all", { gone } = await ask("DELETE", all ? "reports" : "reports/" + number(rest[0])); console.log(gone ? `${gone} closed.` : "There is no such report."); },
    async brake() { const b = {}; for (let i = 0; i < rest.length; i += 2) b[rest[i]] = rest[i + 1]; for (const [k, v] of Object.entries(await ask(rest.length ? "POST" : "GET", "brake", rest.length ? b : undefined))) console.log(k.padEnd(8), v); },
    async lines() { for (const l of (await ask("GET", "lines")).lines.reverse()) console.log(`${l.id}  ${who({ id: l.who, name: l.name })}: ${clean(l.text)}`); },
    async unsay() { await ask("DELETE", "lines/" + number(rest[0])); console.log("Taken away."); },
    async silence() { const r = await ask("POST", "silence/" + number(rest[0]), { minutes: +(rest[1] || 1440) }); console.log(`${r.id} is silent until ${day(new Date(r.until * 1000).toISOString())}.`); },
    async unsilence() { await ask("DELETE", "silence/" + number(rest[0])); console.log("May write and speak again."); },
    async people() { const q = rest.join(" ").toLowerCase(), { online, people } = await ask("GET", "people"), some = people.filter(p => p.name.toLowerCase().includes(q) || String(p.id) === q); for (const p of some) console.log(`${p.online ? "here " : "away "} ${who(p)}${p.look.face ? "  own face" : ""}`); console.log(`${some.length} of ${people.length}; ${online} here now.`); },
    async delete() { const n = number(rest[0]); if (rest[1] !== "--yes") { const p = (await ask("GET", "people")).people.find(p => String(p.id) === n); stop(`This deletes ${p ? who(p) : "number " + n} with face, place and logins, for good. If that is meant: delete ${n} --yes`); } await ask("DELETE", "person/" + n); console.log("Deleted."); },
    async usage() { const { limit, days } = await ask("GET", "usage"); console.log(`limit a day: ${limit || "none"}`); for (const d of days) console.log(`${d.day}  ${String(d.requests).padStart(9)} requests, ${d.hours} hours of speech`); },
    async hook() { const r = await ask("POST", "hook"); console.log(r.sent ? "Sent: look whether it has come." : "Not sent: " + clean(r.why)); },
};
if (!Object.hasOwn(DO, what)) stop("reports, close N|all, brake [join|chat|voice|photos open|closed], lines, unsay N, silence N [minutes], unsilence N, people [name], delete N --yes, usage, hook"); if (KEY.length < 16) stop("Put the key into ADMIN_KEY first:  read -rs ADMIN_KEY && export ADMIN_KEY"); if (/^http:/.test(BASE) && !/^http:\/\/(localhost|127\.0\.0\.1)(:|$)/.test(BASE)) stop("The key goes over https only."); await DO[what]();
