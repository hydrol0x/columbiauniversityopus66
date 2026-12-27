// what the page asks of the graphics card: buffers and textures alive, in bytes, the largest textures by name
(() => {
  const P = WebGL2RenderingContext.prototype, buf = new Map(), tex = new Map(), bound = new Map(), arr = new Map(); let unit = 0x84C0, vao = null;
  const IN = {0x8229: 1, 0x822B: 2, 0x8058: 4, 0x8C43: 4, 0x822D: 2, 0x822F: 4, 0x881A: 8, 0x8814: 16, 0x8C3A: 4, 0x8C3D: 4, 0x8059: 4, 0x81A6: 4, 0x8CAC: 4, 0x81A5: 2, 0x822E: 4, 0x8230: 8, 0x8D76: 8, 0x8D70: 16, 0x823C: 8, 0x8236: 4, 0x8051: 4, 0x8C41: 4, 0x8F97: 4, 0x8D7C: 4, 0x823B: 4, 0x8239: 2, 0x1908: 4, 0x1907: 4, 0x1903: 1};
  const packed = f => (f === 0x83F0 || f === 0x83F1 || f === 0x8C4C || f === 0x8C4D || f === 0x9274 || f === 0x9275) ? .5 : 1, face = t => t >= 0x8515 && t <= 0x851A ? 0x8513 : t;
  const wrap = (n, f) => { const o = P[n]; P[n] = function (...a) { try { f(a); } catch (e) { console.warn('count', n, e.message); } return o.apply(this, a); }; };
  const of = t => bound.get(unit + ':' + face(t)), set = (t, l, bytes, name) => { const o = of(t); if (!o) return; if (!tex.has(o)) tex.set(o, {levels: new Map(), name}); const x = tex.get(o); x.levels.set((t === face(t) ? '' : t) + ':' + l, bytes); if (!l) x.name = name, x.base = bytes; };
  wrap('activeTexture', a => { unit = a[0]; }); wrap('bindTexture', a => bound.set(unit + ':' + a[0], a[1])); wrap('deleteTexture', a => tex.delete(a[0])); wrap('deleteBuffer', a => buf.delete(a[0]));
  wrap('bindVertexArray', a => { vao = a[0]; }); const bb = new Map(), where = t => t === 0x8893 ? 'i' + (vao ? (arr.has(vao) || arr.set(vao, arr.size + 1), arr.get(vao)) : 0) : t; wrap('bindBuffer', a => bb.set(where(a[0]), a[1]));
  wrap('bufferData', a => { const d = a[1], n = typeof d === 'number' ? d : !d ? 0 : a.length > 4 && a[4] ? a[4] * (d.BYTES_PER_ELEMENT || 1) : a.length > 3 && d.BYTES_PER_ELEMENT ? d.byteLength - (a[3] || 0) * d.BYTES_PER_ELEMENT : d.byteLength; const b = bb.get(where(a[0])); if (b) buf.set(b, n); });
  const nm = (w, h, d, f) => w + 'x' + h + (d > 1 ? 'x' + d : '') + ' ' + f.toString(16);
  wrap('texImage2D', a => { if (a.length >= 9) set(a[0], a[1], a[3] * a[4] * (IN[a[2]] || 4), nm(a[3], a[4], 1, a[2])); }); wrap('texImage3D', a => set(a[0], a[1], a[3] * a[4] * a[5] * (IN[a[2]] || 4), nm(a[3], a[4], a[5], a[2])));
  const each = (levels, f) => { for (let l = 0; l < levels; l++) f(l); }, lv = (n, l) => Math.max(1, n >> l), sz = (f, w, h) => IN[f] ? w * h * IN[f] : Math.ceil(w / 4) * Math.ceil(h / 4) * 16 * packed(f);
  wrap('texStorage2D', a => each(a[1], l => set(a[0], l, sz(a[2], lv(a[3], l), lv(a[4], l)), nm(a[3], a[4], 1, a[2])))); wrap('texStorage3D', a => each(a[1], l => set(a[0], l, sz(a[2], lv(a[3], l), lv(a[4], l)) * a[5], nm(a[3], a[4], a[5], a[2]))));
  wrap('compressedTexImage2D', a => set(a[0], a[1], sz(a[2], a[3], a[4]), nm(a[3], a[4], 1, a[2]))); wrap('compressedTexImage3D', a => set(a[0], a[1], sz(a[2], a[3], a[4]) * a[5], nm(a[3], a[4], a[5], a[2])));
  wrap('generateMipmap', a => { const o = tex.get(of(a[0])); if (o && o.levels.size < 3) o.mips = (o.base || 0) * (a[0] === 0x806F ? 1 / 7 : 1 / 3); });
  window.gpu = () => { let b = 0, t = 0; const list = []; for (const v of buf.values()) b += v; for (const x of tex.values()) { let s = x.mips || 0; for (const v of x.levels.values()) s += v; t += s; list.push([s / 1e6, x.name]); } list.sort((x, y) => y[0] - x[0]); return {buffers: +(b / 1e6).toFixed(1), textures: +(t / 1e6).toFixed(1), count: buf.size, biggest: list.slice(0, 46).map(q => q[0].toFixed(1) + ' (' + q[1] + ')').join(', ')}; };
})();
