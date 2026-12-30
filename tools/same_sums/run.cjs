// node run.cjs ENGINE.js TEST: what the page's engine says, without a page; files are read from the folder one stands in
const fs = require('fs'), make = require(require('path').resolve(process.argv[2])), out = [];
make({ file: n => { try { return fs.readFileSync(n); } catch { return null; } }, taken: () => {}, print: l => out.push(l), printErr: l => process.stderr.write(l + '\n') }).then(m => {
  let r = 0; try { r = m.ccall('same', 'number', ['string'], [process.argv[3]]); } catch (e) { r = 'BROKE OFF: ' + (e && e.stack || e); process.exitCode = 1; } fs.writeFileSync(1, out.join('\n') + '\n'); if (typeof r === 'string') console.error(r); });
