// The way to the server when it is a bad one: a computer that has slept, a line that died without a word, a server that is away or busy, a crowd. With dev/mock.js for the engine and dev/serve.mjs for the server; takes about 40 seconds.
//   NODE_PATH=$(npm root -g) node web/test/line.mjs [folder for pictures]
import { createRequire } from 'node:module'; import path from 'node:path'; import fs from 'node:fs'; import { start } from '../dev/serve.mjs';
const { chromium } = createRequire(path.join(process.env.NODE_PATH || '/usr/lib/node_modules', 'x.js'))('playwright'), OUT = process.argv[2]; if (OUT) fs.mkdirSync(OUT, { recursive: true });
const site = await start({ mock: true }), browser = await chromium.launch(), sleep = ms => new Promise(r => setTimeout(r, ms)); let good = 0, bad = 0;
const ok = (is, what) => { is ? good++ : bad++; console.log(`${is ? 'ok  ' : 'FAIL'} ${what}`); };
async function until(f, what, ms = 6000) { const end = Date.now() + ms; for (;;) { try { if (await f()) return ok(true, what); } catch { /* not yet */ } if (Date.now() > end) return ok(false, what); await sleep(60); } }
// slept: ms for which performance.now() stood still; lag: ms that every message to the server takes; deaf: from now on this line carries nothing, and nobody says so
const strange = () => { const real = performance.now.bind(performance), send = WebSocket.prototype.send, dead = new WeakSet(); window.odd = { slept: 0, lag: 0, moves: 0, last: null, deafen() { dead.add(this.last); } }; performance.now = () => real() - odd.slept; WebSocket.prototype.send = function (d) { odd.last = this; if (typeof d !== 'string') odd.moves++; if (!dead.has(this)) setTimeout(() => { try { send.call(this, d); } catch { /* closed */ } }, odd.lag); }; };
async function visitor() { const c = await browser.newContext({ viewport: { width: 1280, height: 800 } }), p = await c.newPage(); p.on('pageerror', e => ok(false, 'an error in the page: ' + e.message)); await p.addInitScript(strange); await p.goto(site.url + '?load=300'); await p.waitForSelector('#form:not([hidden])'); return p; }
const online = p => p.waitForFunction(() => morningside.stage === 'campus' && morningside.net.state === 'on', null, { timeout: 15000 }), wrong = p => p.evaluate(() => Math.abs(morningside.net.now() - Date.now() / 1000));
async function join(p, name) { await p.fill('#name', name); await p.selectOption('#school', 'cc'); await p.check('input[name=who][value=man]', { force: true }); await p.click('#enter'); await online(p); }
const id = name => [...site.people.values()].find(p => p.name === name).id;

try {
  const a = await visitor(), b = await visitor(); ok(/never leaves this device/.test(await a.textContent('#studio')) && /everyone on campus can see it/.test(await a.textContent('#studio')) && /everyone may see/.test(await a.textContent('#consentrow')) && /until you delete it/.test(await a.textContent('#kept')), 'the door says what stays here, what is sent, who sees it and for how long');
  await join(a, 'Anna'); await join(b, 'Ben'); await sleep(2000); ok(await wrong(a) < .1, 'the clock is right');
  // ---- an hour of sleep; afterwards the line is slower than it was, so that no answer is as good as the best before
  await a.evaluate(() => { odd.slept = 3600e3; odd.lag = 80; }); await until(async () => await wrong(a) < .1, 'and right again within seconds after an hour of sleep');
  await a.evaluate(() => { odd.slept += 1800e3; }); site.down(true); await sleep(200); site.down(false); await online(a); await until(async () => await wrong(a) < .1, 'also when the connection had to be made anew'); await a.evaluate(() => { odd.lag = 0; });
  // ---- the line is dead and nobody has said so
  const sock = site.online.get(id('Anna')); await a.evaluate(() => { odd.deafen(); odd.slept += 60e3; }); await until(() => { const s = site.online.get(id('Anna')); return s && s !== sock; }, 'a line that died in the sleep is noticed and replaced', 16000); await online(a); await sleep(600);
  // ---- faces while the server is away for a moment
  const look = { ...site.people.get(id('Ben')).look }, face = Buffer.alloc(5000, 7), hash = '0123456789abcdef'; let failed = 0; await a.route('**/api/face/**', r => failed++ < 2 ? failed === 1 ? r.abort() : r.fulfill({ status: 429, body: '{"error":"too much"}' }) : r.fulfill({ status: 200, body: face, contentType: 'application/octet-stream' }));
  await a.evaluate(([id, look, hash]) => { const p = morningside.net.people.get(id); p.look = { ...look, face: hash }; }, [id('Ben'), look, hash]); await until(() => a.evaluate(id => !!morningside.engine.faces.get(id), id('Ben')), 'a face that could not be had at first is asked for again', 14000); ok(failed === 3, `after a pause each time (${failed} questions)`);
  // ---- a crowd: together no more than the server can take
  const rate = async () => { await a.evaluate(() => { odd.moves = 0; document.getElementById('canvas').focus(); }); await a.keyboard.down('w'); await sleep(3000); await a.keyboard.up('w'); return await a.evaluate(() => odd.moves) / 3; };
  const few = await rate(); ok(few > 7 && few < 11, `two people: ${few.toFixed(1)} messages a second from each`); for (let i = 0; i < 198; i++) site.add('Crowd ' + i, 'cc', { body: 0 }, { on: true }); await sleep(300); const many = await rate(); ok(many > 1.5 && many < 3.3, `two hundred people: ${many.toFixed(1)}`);
  const at = await a.evaluate(() => [morningside.engine.me.x, morningside.engine.me.y]); await until(() => { const p = site.people.get(id('Anna')); return Math.hypot(p.x - at[0], p.y - at[1]) < .05; }, 'where one stops is sent all the same');
  // ---- deleting without going to the campus first
  await a.goto(site.url + '?load=300'); await a.waitForSelector('#back:not([hidden])'); if (OUT) await a.screenshot({ path: `${OUT}/back.png` }); await a.click('#backerase'); ok(/Anna/.test(await a.textContent('#askwords')), 'the character can be deleted at the door'); if (OUT) await a.screenshot({ path: `${OUT}/erase.png` }); await a.click('#askyes'); await until(() => a.isVisible('#form'), 'which leads to the empty form'); ok(![...site.people.values()].some(p => p.name === 'Anna') && await a.evaluate(() => !localStorage.getItem('morningside.token') && !localStorage.getItem('morningside.picture')), 'and nothing is left of it'); if (OUT) { await a.screenshot({ path: `${OUT}/door.png`, fullPage: true }); }
} catch (e) { bad++; console.log('FAIL ' + e.stack.split('\n').slice(0, 4).join('\n')); }
await browser.close(); site.close(); console.log(`${good} good, ${bad} bad`); process.exit(bad ? 1 : 0);
