// Wet at once on entering: the map of the rain and the ground go in side by side then. The real page with the real world; each walk a few minutes without a graphics card.
//   NODE_PATH=$(npm root -g) node web/test/wet.mjs SITE [OUT] [--tier 1] [--only evening|noon|slow]        SITE: build-web/site
// Bad: anything the engine calls damaged, an error in the page, or of WebGL; or what the day needs has not come at the end. OUT gets one picture of each. The slow line: 10 Mbit/s.
import { createRequire } from 'node:module'; import fs from 'node:fs'; import path from 'node:path'; import { start } from '../dev/serve.mjs';
const { chromium } = createRequire(path.join(process.env.NODE_PATH || '/usr/lib/node_modules', 'x.js'))('playwright'), args = process.argv.slice(2), value = (n, d) => { const i = args.indexOf('--' + n); return i < 0 ? d : args.splice(i, 2)[1]; }, TIER = value('tier', '1'), ONLY = value('only', ''), [SITE, OUT] = args; if (OUT) fs.mkdirSync(OUT, { recursive: true });
const WALKS = { evening: [1798331400, 5, 0], noon: [1798304400, 5, 0], slow: [1798304400, 9, 10] }, t0 = Date.now(), say = (...a) => console.log(((Date.now() - t0) / 1000).toFixed(0).padStart(5), ...a); let bad = 0;      // 26 December 2026, 19:30 and 12:00 in New York; 5: after rain, 9: heavy rain
const s = await start({ port: 0, site: path.resolve(SITE) });
for (const [name, [at, weather, mbit]] of Object.entries(WALKS)) {
  if (ONLY && name !== ONLY) continue; const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--disable-gpu-watchdog'] }), p = await b.newPage({ viewport: { width: 640, height: 360 } }), was = bad, no = (...a) => { bad++; say('BAD', name + ':', ...a); }; p.setDefaultTimeout(1500000);
  p.on('pageerror', e => no(e.message.slice(0, 200))); p.on('console', m => { const t = m.text(); if (/is damaged|is missing|GL_INVALID|INVALID_/.test(t)) no(t.slice(0, 200)); });
  try {
    if (mbit) { const c = await p.context().newCDPSession(p); await c.send('Network.enable'); await c.send('Network.emulateNetworkConditions', { offline: false, latency: 40, downloadThroughput: mbit * 125000, uploadThroughput: 250000 }); }
    await p.goto(`${s.url}?at=${at}&day=24&tier=${TIER}`); await p.waitForSelector('#form:not([hidden])'); await p.fill('#name', 'Ada'); await p.selectOption('#school', 'cc'); await p.locator('label:has(input[name=who][value=man])').first().click(); await p.click('#enter'); await p.waitForFunction(() => window.morningside?.stage === 'campus');
    await p.evaluate(w => morningside.engine.ccall('web_panel_set', null, ['string', 'string', 'number'], ['Weather', 'Weather', w]), weather); say(name, 'wet'); const lacks = () => p.evaluate(() => morningside.engine._web_lacks()); let z = 0; for (let k = 0; k < 900 && z < 8; k++) { z = await lacks() ? 0 : z + 1; await p.waitForTimeout(1000); } if (z < 8) no('something is still missing');
    if (await p.evaluate(() => document.getElementById('canvas').getContext('webgl2').getError())) no('a WebGL error'); if (OUT) { await p.keyboard.press('h'); await p.waitForTimeout(20000); await p.screenshot({ path: path.join(OUT, name + '.png') }); }
  } catch (e) { no(e.message.split('\n')[0]); }
  await b.close(); say(name, bad === was ? 'good' : 'BAD');
}
s.close(); say(bad ? bad + ' bad' : 'all good'); process.exit(bad ? 1 : 0);
