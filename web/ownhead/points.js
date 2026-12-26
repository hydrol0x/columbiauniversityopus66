// The shape of a head comes from the 729 points of Google's net GLR (small, 4.0), not from MediaPipe's 478, which make every face look more like the usual one. make.js lets it look at the framed faces in a worker of its own (nets.js), when MediaPipe's nets are closed.
//   look({see: MediaPipe's program, net: the weights (blobs), pics: [{im: the framed picture, box: [x0, y0, x1, y1] of MediaPipe's points, lies: {x, y, w, h}: where the photograph lies in it}]}, say(0..1)) -> {points: [Float64Array: x, y in the framed picture and how far off it may be, pixels, for each of the 729]}
// No program of its own: dressed as an "image embedder" (tools/ownhead/half.py, flat) the net runs in MediaPipe's, which is here anyway. Nothing leaves the device.
import { file as here } from '../config.js';
const N = 448, MANY = 729, GROW = 1.2 /* so much larger than what it holds is the cut that the net was taught with */, square = ([x0, y0, x1, y1]) => { const s = Math.max(x1 - x0, y1 - y0) * GROW; return [(x0 + x1 - s) / 2 - .5, (y0 + y1 - s) / 2 - .5, s]; };
async function open(see, net) {
  const url = URL.createObjectURL(see); try {
    const [V, start, weights] = await Promise.all([import(here('vision/vision_bundle.mjs')), import(here('vision/vision_wasm_module_internal.js')), net.arrayBuffer()]); globalThis.ModuleFactory = start.default; return await V.ImageEmbedder.createFromOptions({ wasmBinaryPath: url }, { baseOptions: { modelAssetBuffer: new Uint8Array(weights), delegate: 'CPU' }, runningMode: 'IMAGE', l2Normalize: false, quantize: false });
  } finally { URL.revokeObjectURL(url); }
}
const pad = new OffscreenCanvas(N, N), pen = pad.getContext('2d', { willReadFrequently: true });
function one(net, im, [x, y, s], lies) {      // one cut of the picture. The net counts from the middle of the first pixel, a canvas from its edge: h, and half a pixel on the way back. Outside of the photograph it is black, as the net knows it
  const k = N / s, h = .5 - .5 * k; let src = im, f = 1; while (k * f < .5) { const c = new OffscreenCanvas(Math.max(1, src.width >> 1), Math.max(1, src.height >> 1)), g = c.getContext('2d'); g.imageSmoothingQuality = 'high'; g.drawImage(src, 0, 0, c.width, c.height); src = c; f *= 2; }
  pen.fillStyle = '#000'; pen.fillRect(0, 0, N, N); pen.save(); pen.beginPath(); pen.rect(h + (lies.x - x) * k, h + (lies.y - y) * k, lies.w * k, lies.h * k); pen.clip(); pen.imageSmoothingQuality = 'high'; pen.drawImage(src, h - x * k, h - y * k, im.width * k, im.height * k); pen.restore();
  const all = net.embed(pen.getImageData(0, 0, N, N)).embeddings.map(e => e.floatEmbedding), p = all.find(e => e.length === MANY * 2), v = all.find(e => e.length === MANY); if (!p || !v) throw new Error('the net answers something else'); const o = new Float64Array(MANY * 3); for (let i = 0; i < MANY; i++) { o[i * 3] = p[i * 2] / k + x + .5; o[i * 3 + 1] = p[i * 2 + 1] / k + y + .5; o[i * 3 + 2] = Math.sqrt(v[i]) / k; } return o;
}
const box = p => { const b = [1 / 0, 1 / 0, -1 / 0, -1 / 0]; for (let i = 0; i < p.length; i += 3) { b[0] = Math.min(b[0], p[i]); b[1] = Math.min(b[1], p[i + 1]); b[2] = Math.max(b[2], p[i]); b[3] = Math.max(b[3], p[i + 1]); } return b; }, area = b => Math.max(0, b[2] - b[0]) * Math.max(0, b[3] - b[1]), alike = (a, b) => { const c = area([Math.max(a[0], b[0]), Math.max(a[1], b[1]), Math.min(a[2], b[2]), Math.min(a[3], b[3])]); return c / (area(a) + area(b) - c); };
export async function look({ see, net: weights, pics }, say) {
  const net = await open(see, weights), points = [], tell = k => say((1 + points.length * 2 + k) / (1 + pics.length * 2)); tell(0); try {
    for (const { im, box: first, lies } of pics) {      // the first cut is MediaPipe's, each further one the net's own; after two of them they hardly change any more (.6 of the 448 pixels to where they end), and a third is for those that still do
      let at = square(first), p, was = null; for (let k = 0; k < 3; k++) { p = one(net, im, at, lies); if (!p.every(Number.isFinite)) break; const b = box(p); tell(Math.min(1.9, k + 1)); if (was && alike(was, b) > .95) break; was = b; at = square(b); }
      im.close(); points.push(p); tell(0);
    } return { points };
  } finally { net.close(); }
}
