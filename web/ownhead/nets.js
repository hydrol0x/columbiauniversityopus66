// A worker for one piece of work with nets: make.js begins it and ends it when the answer is there. {what: 'see' (eyes.js) | 'look' (points.js), job} -> {said: ...}* and then {got} or {wrong}
const WORK = { see: () => import('./eyes.js'), look: () => import('./points.js') }, moves = g => [...(g.pics || []).flatMap(p => [p.im, p.rgba.buffer, p.L.buffer, ...p.m.map(q => q.a.buffer)]), ...(g.points || []).map(p => p.buffer)];
self.onmessage = async ({ data: { what, job } }) => {
  try { const got = await (await WORK[what]())[what](job, said => self.postMessage({ said })); self.postMessage({ got }, moves(got)); }
  catch (e) { self.postMessage({ wrong: { code: e?.code && e.name === 'PhotoError' ? e.code : null, words: e?.message, why: String(e?.stack || e) } }); }
};
