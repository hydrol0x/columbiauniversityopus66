#!/usr/bin/env python3
"""A net with its weights in 16 bits instead of 32: half the download, and what it says is the same (the segmenter's masks; GLR's points move by .01 of 448 pixels). usage: half.py IN.tflite OUT.tflite [LEAST] [flat]
Each constant of 32 bits that is large enough to matter (LEAST numbers, 64 unless said; GLR wants 4096: its small ones are what it is exact by) becomes one of 16 bits with a DEQUANTIZE before it, as TensorFlow Lite's own converter writes it; XNNPACK takes the two together again when it loads.
The labels that MediaPipe keeps in a zip behind the model are carried along (metadata).
flat: each answer of the net comes as one row of numbers besides, as MediaPipe's "image embedder" wants it: so the program that the page has anyway runs a net that is not one of MediaPipe's (web/ownhead/points.js)."""
import sys, numpy as np, flatbuffers
from ai_edge_litert import schema_py_generated as S
def packed(m): b = flatbuffers.Builder(1 << 24); b.Finish(m.Pack(b), b'TFL3'); return bytes(b.Output())
def flat(raw):
    m = S.ModelT.InitFromObj(S.Model.GetRootAs(raw, 0)); g = m.subgraphs[0]; code = next(i for i, c in enumerate(m.operatorCodes) if max(c.builtinCode, c.deprecatedBuiltinCode) == S.BuiltinOperator.RESHAPE); out = []
    def tensor(shape, kind, buffer, name): t = S.TensorT(); t.shape = np.array(shape, 'i4'); t.type = kind; t.buffer = buffer; t.name = name; g.tensors.append(t); return len(g.tensors) - 1
    for i in list(g.outputs): n = int(np.prod(g.tensors[i].shape)); u = S.BufferT(); u.data = np.frombuffer(np.array([1, n], '<i4').tobytes(), np.uint8); m.buffers.append(u); s = tensor([2], S.TensorType.INT32, len(m.buffers) - 1, b'flat_shape_%d' % n); t = tensor([1, n], S.TensorType.FLOAT32, 0, b'flat_%d' % n); o = S.OperatorT(); o.opcodeIndex = code; o.inputs = np.array([i, s], 'i4'); o.outputs = np.array([t], 'i4'); a = S.ReshapeOptionsT(); a.newShape = np.array([1, n], 'i4'); o.builtinOptions = a; o.builtinOptionsType = S.BuiltinOptions.ReshapeOptions; g.operators.append(o); out.append(t)
    g.outputs = np.array(out, 'i4'); [setattr(x, 'tensorIndex', i) for d in m.signatureDefs or [] for x, i in zip(d.outputs, out)]; return packed(m)
def main(src, dst, least=64, *how):
    raw = open(src, 'rb').read(); size = len(raw); raw = flat(raw) if 'flat' in how else raw; m = S.ModelT.InitFromObj(S.Model.GetRootAs(raw, 0)); code = next((i for i, c in enumerate(m.operatorCodes) if c.builtinCode == S.BuiltinOperator.DEQUANTIZE), None); saved = 0
    if code is None: c = S.OperatorCodeT(); c.builtinCode = S.BuiltinOperator.DEQUANTIZE; c.deprecatedBuiltinCode = S.BuiltinOperator.DEQUANTIZE; c.version = 3; m.operatorCodes.append(c); code = len(m.operatorCodes) - 1
    for g in m.subgraphs:
        new = []; out = set(int(x) for x in g.outputs)
        for i, t in enumerate(list(g.tensors)):
            b = m.buffers[t.buffer].data if t.type == S.TensorType.FLOAT32 and t.buffer else None
            if b is None or len(b) < 4 * int(least) or i in out: continue
            f = np.frombuffer(np.asarray(b, np.uint8).tobytes(), '<f4'); assert np.abs(f).max() < 65000; h = f.astype('<f2'); q = S.TensorT(); q.shape = t.shape; q.type = S.TensorType.FLOAT16; q.name = (t.name if isinstance(t.name, bytes) else t.name.encode()) + b'/half'; u = S.BufferT(); u.data = np.frombuffer(h.tobytes(), np.uint8); m.buffers.append(u); q.buffer = len(m.buffers) - 1; g.tensors.append(q); t.buffer = 0; o = S.OperatorT(); o.opcodeIndex = code; o.inputs = np.array([len(g.tensors) - 1], 'i4'); o.outputs = np.array([i], 'i4'); new.append(o); saved += len(b) // 2
        g.operators = new + list(g.operators)
    used = {t.buffer for g in m.subgraphs for t in g.tensors} | {x.buffer for x in (m.metadata or [])}
    for i, b in enumerate(m.buffers):
        if i not in used: b.data = None
    new = packed(m); z = raw.rfind(b'PK\x05\x06')
    if z >= 0:      # the zip with the labels: its places are counted from the beginning of the file
        import io, zipfile; old = zipfile.ZipFile(io.BytesIO(raw)); t = io.BytesIO(new); t.seek(0, 2)
        with zipfile.ZipFile(t, 'a') as n: [n.writestr(zipfile.ZipInfo(i.filename, (2023, 1, 1, 0, 0, 0)), old.read(i)) for i in old.infolist()]
        data = t.getvalue()
    else: data = new
    open(dst, 'wb').write(data); print('%.2f MB -> %.2f MB' % (size / 1e6, len(data) / 1e6))
if __name__ == '__main__': main(*sys.argv[1:])
