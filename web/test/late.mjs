// Whoever comes in later: do they see somebody who has long been sitting still as seated? Three pages without graphics (dev/mock.js) and the real server; half a minute.
//   NODE_PATH=$(npm root -g) node web/test/late.mjs        (server/node_modules by npm ci in server/)
import { createRequire } from 'node:module'; import path from 'node:path'; import { start } from '../dev/serve.mjs'; import { Server } from '../../server/test/help.mjs';
const { chromium } = createRequire(path.join(process.env.NODE_PATH || '/usr/lib/node_modules', 'x.js'))('playwright'), sleep = ms => new Promise(r => setTimeout(r, ms)), SITS = 16, X = 22.95, Y = -127.05; let bad = 0;
const server = new Server({ BEAT: 30, DAY_REQUESTS: 0 }); await server.start(); const at = encodeURIComponent(server.url.replace('127.0.0.1', 'localhost') + '/'), mock = await start({ mock: true }), b = await chromium.launch();
try {
  const come = async (name, who) => { const p = await (await b.newContext()).newPage(); await p.goto(`${mock.url}?load=200&server=${at}`); await p.waitForSelector('#form:not([hidden])'); await p.fill('#name', name); await p.selectOption('#school', 'cc'); await p.locator(`label:has(input[name=who][value=${who}])`).first().click(); await p.click('#enter'); await p.waitForFunction(() => morningside.stage === 'campus' && morningside.net.state === 'on'); return p; };
  const sees = async (p, what) => { const q = await p.evaluate(([x, y]) => [...morningside.engine.people.values()].map(q => ({ state: q.state, x: q.x, y: q.y })).find(q => Math.hypot(q.x - x, q.y - y) < .1), [X, Y]), ok = q?.state === SITS; if (!ok) bad++; console.log(ok ? 'ok  ' : 'BAD ', what, q ? `state ${q.state}, ${SITS} is seated` : 'nobody is there'); };
  const mei = await come('Mei', 'woman'); await sleep(4000); const early = await come('Early', 'man'); await mei.evaluate(([x, y]) => Object.assign(morningside.engine.me, { x, y, z: 41.49, sits: true }), [X, Y]); await sleep(3000); await sees(early, 'who was there when she sat down:');
  const late = await come('Late', 'man'); await sleep(3000); await sees(late, 'who came in later:'); await sees(early, 'who was there, afterwards:');
} catch (e) { bad++; console.log('BAD  broke off:', e.message.split('\n')[0]); } finally { await b.close(); mock.close(); await server.stop(); server.clean(); }
process.exit(bad ? 1 : 0);
