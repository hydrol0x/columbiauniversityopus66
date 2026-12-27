// Which names that are there already would be refused today? Nothing is changed: whoever has one keeps it.
//   curl -s -H "Authorization: Bearer $ADMIN_KEY" https://campus.<account>.workers.dev/api/people | node server/test/names-now.mjs
import { registerHooks } from "node:module"; import { readFileSync } from "node:fs";
registerHooks({ load(url, context, next) { return next(url, url.endsWith(".json") ? { ...context, importAttributes: { type: "json" } } : context); } }); const { checkName } = await import("../src/check.js");
const { people } = JSON.parse(readFileSync(0, "utf8")); let n = 0; for (const p of people) try { checkName(p.name); } catch (e) { n++; console.log(p.id, JSON.stringify(p.name), e.message); } console.log(`${n} of ${people.length} names would be refused`);
