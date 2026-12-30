// a small WebDriver client: node wd.mjs is not run by itself; used by the others
import { spawn } from 'child_process'; import path from 'path';
export const sleep = t => new Promise(r => setTimeout(r, t));
export async function open(kind, port, { w = 960, h = 600 } = {}) {
  const S = 'SCRATCH/ff', gecko = kind === 'firefox';
  const env = { ...process.env, MOZ_HEADLESS_WIDTH: String(w), MOZ_HEADLESS_HEIGHT: String(h + 90), LIBGL_ALWAYS_SOFTWARE: '1' }; if (gecko) env.PATH = `${S}/env/bin:${env.PATH}`; delete env.HTTPS_PROXY; delete env.HTTP_PROXY; delete env.https_proxy; delete env.http_proxy;
  const d = gecko ? spawn(`${S}/env/bin/geckodriver`, ['--port', String(port), '--log', 'warn'], { env, stdio: ['ignore', 'pipe', 'pipe'] }) : spawn('/usr/bin/WebKitWebDriver', [`--port=${port}`], { env, stdio: ['ignore', 'pipe', 'pipe'] });
  const out = []; d.stdout.on('data', x => out.push(String(x))); d.stderr.on('data', x => out.push(String(x))); await sleep(1500);
  const call = async (m, p, b) => { const r = await fetch(`http://127.0.0.1:${port}${p}`, { method: m, headers: { 'content-type': 'application/json' }, body: b === undefined ? undefined : JSON.stringify(b), signal: AbortSignal.timeout(1500000) }); const j = await r.json(); if (j.value && j.value.error) throw new Error(j.value.error + ': ' + String(j.value.message).slice(0, 400)); return j.value; };
  const caps = gecko ? { browserName: 'firefox', acceptInsecureCerts: true, 'moz:firefoxOptions': { binary: `${S}/env/bin/firefox`, args: process.env.HEADED ? [] : ["-headless"], prefs: { 'webgl.force-enabled': true, 'webgl.disable-fail-if-major-performance-caveat': true, 'dom.max_script_run_time': 0, 'network.proxy.type': 0, 'layout.css.devPixelsPerPx': '1.0', 'devtools.console.stdout.content': true, 'app.update.enabled': false, 'datareporting.policy.dataSubmissionEnabled': false, 'browser.cache.disk.enable': false } } }
    : { browserName: 'MiniBrowser', 'webkitgtk:browserOptions': { binary: '/usr/lib/x86_64-linux-gnu/webkit2gtk-4.1/MiniBrowser', args: ['--automation'] } };
  const s = await call('POST', '/session', { capabilities: { alwaysMatch: caps } }), id = s.sessionId, q = (m, p, b) => call(m, `/session/${id}${p}`, b);
  await q('POST', '/timeouts', { script: 1400000, pageLoad: 1400000, implicit: 0 }); await q('POST', '/window/rect', { width: w, height: h + 90 }).catch(() => 0);
  return { pid: d.pid, out, caps: s.capabilities, go: url => q('POST', '/url', { url }), run: (f, ...a) => q('POST', '/execute/sync', { script: `return (${f}).apply(null, arguments);`, args: a }), wait: (f, ...a) => q('POST', '/execute/async', { script: `const done = arguments[arguments.length - 1], a = [...arguments].slice(0, -1); Promise.resolve((${f})(...a)).then(v => done(v), e => done({ failed: String(e && e.stack || e) }));`, args: a }), shot: async () => Buffer.from(await q('GET', '/screenshot'), 'base64'), close: async () => { await q('DELETE', '').catch(() => 0); d.kill(); } };
}
