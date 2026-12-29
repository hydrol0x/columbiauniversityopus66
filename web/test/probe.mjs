// The telephone test (web/dev/probe.html) from the button to the copied result, with a page that dies in part 1 and one loaded again by hand in part 2. Chromium pretending to be a telephone, with 512 MB as the end: it proves the page, it says nothing of any telephone.
//   NODE_PATH=$(npm root -g) node web/test/probe.mjs PICTURES
import { createRequire } from 'module'; import http from 'http'; import fs from 'fs';
const { chromium, devices } = createRequire(import.meta.url)('playwright');
const S=(process.argv[2]||'/tmp')+'/', html=new URL('../dev/probe.html', import.meta.url);
http.createServer((q,r)=>{r.setHeader('content-type','text/html');r.end(fs.readFileSync(html))}).listen(8099);
const b=await chromium.launch(), c=await b.newContext({...devices['iPhone 13'],permissions:['clipboard-read','clipboard-write']}), U='http://localhost:8099/?most=512&campus';
let p=await c.newPage(); p.on('pageerror',e=>console.log('ERR',e.message));
await p.goto(U); await p.screenshot({path:S+'p1.png'}); const T=Date.now(); await p.tap('#go');
await p.waitForFunction(()=>/part 1/i.test(words.textContent)&&JSON.parse(localStorage['morningside.probe']).on?.card>200,{timeout:60000,polling:50}); await p.screenshot({path:S+'p2.png'});
const cdp=await c.newCDPSession(p); cdp.send('Page.crash').catch(()=>{}); await new Promise(r=>setTimeout(r,1500)); await p.close().catch(()=>{});
p=await c.newPage(); p.on('pageerror',e=>console.log('ERR',e.message)); await p.goto(U); console.log('after death:',await p.textContent('#head')); await p.screenshot({path:S+'p3.png'}); await p.tap('#go');
await p.waitForFunction(()=>JSON.parse(localStorage['morningside.probe']).on?.card>100,{timeout:60000,polling:50}); await p.reload(); console.log('reloaded by hand:',await p.textContent('#head')); await p.tap('#go');
await p.waitForFunction(()=>head.textContent.startsWith('Done'),{timeout:90000}); await p.tap('#go'); await p.waitForTimeout(200); console.log(await p.textContent('#go'),(Date.now()-T)/1000,'s'); await p.screenshot({path:S+'p4.png',fullPage:true});
const gone = await p.evaluate(()=>localStorage.length===0); console.log('left on the telephone:', gone ? 'nothing' : 'SOMETHING'); const same = (await p.evaluate(()=>navigator.clipboard.readText()))===await p.textContent('#text'), text = await p.textContent('#text'); console.log(text);
const good = same && /^Morningside test 2: iPhone, iOS/.test(text) && !/\n/.test(text) && /Together: page 256 \+ graphics \d+ MB then ended/.test(text) && /Graphics alone: 512 MB held/.test(text) && /Page alone: 512 MB held/.test(text) && gone; await p.tap('#on'); await p.waitForFunction(() => location.pathname + location.search === '/'); const plain = await p.isHidden('#on');      // ?campus leads to the trial beside it; without that nobody is led anywhere
console.log(good && plain ? 'well' : 'WRONG'); await b.close(); process.exit(good && plain ? 0 : 1);
