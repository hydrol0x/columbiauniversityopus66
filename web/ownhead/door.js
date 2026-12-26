// The part of the door where a photograph becomes a character: both side by side, and what can be changed by hand. Fetched only after somebody chose a photograph, or came back with a head of their own (menu.js). ask.js makes the head, show.js draws it.
//   openRoom(root, {characters, onChange(got | null), onWrong(words)}) -> {make(file, id), show(look, head), settled(): a promise of all that was asked for, stop(), letGo(), busy: a promise while something is being made, got: {look, face, picture} or null}
import { file as here } from '../config.js';
import * as ask from './ask.js';
import { letGo as letCardGo, show as draw, still } from './show.js';
import { letGo as letBodiesGo } from '../portrait.js';

const CM = 175;      // look.height 1 is so tall
// In case the maker of heads gives a code alone
const WORDS = { none: 'We could not find a face in this picture. Please choose one that shows your head from the front.', several: 'There are several people in this picture. Please choose one with only you in it.', small: 'Your head is very small in this picture. Please choose one that was taken from nearer by.', turned: 'You are looking to the side in this picture. Please choose one in which you look into the camera.', dark: 'This picture is too dark. One with more light on your face works better.', hidden: 'Part of your face is covered in this picture. Please choose one that shows all of it.', hand: 'There is a hand in front of your face. Please choose a picture without it.', cut: 'Part of your head is cut off in this picture. Please choose one with all of your hair in it.', unreadable: 'This picture could not be opened. Please choose a JPEG or PNG file.' };
const kind = e => e?.name === 'PhotoError' ? e.message || WORDS[e.code] : 'Your character could not be made on this device. Please try another picture, or pick one of the three characters.';
const make = (tag, more = {}, ...inside) => { const e = document.createElement(tag); for (const [k, v] of Object.entries(more)) k in e && typeof v !== 'string' ? e[k] = v : e.setAttribute(k, v); e.append(...inside); return e; };
const styled = () => document.getElementById('doorcss') ? Promise.resolve() : new Promise(r => { const l = make('link', { id: 'doorcss', rel: 'stylesheet', href: here('ownhead/door.css') }); l.onload = l.onerror = r; document.head.append(l); });

export async function openRoom(root, { characters, onChange, onWrong }) {
  await styled(); const field = (id, words, control, out) => make('div', { class: 'field ' + id }, make('label', { for: id }, words), ...(out ? [out] : []), control);
  const shot = make('canvas', { id: 'shotview', role: 'img', 'aria-label': 'Your photograph' }), view = make('canvas', { id: 'headview', 'data-keys': '', tabindex: '0', role: 'slider', 'aria-label': 'Your character. The arrow keys turn it', 'aria-valuemin': '-180', 'aria-valuemax': '180', 'aria-valuenow': '0', 'aria-valuetext': 'as in the photograph' });
  const say = make('p', { id: 'makesay', role: 'status' }), bar = make('i'), making = make('div', { id: 'making', hidden: true }, say, make('div', { class: 'bar', role: 'progressbar', 'aria-label': 'Making your character', 'aria-valuemin': '0', 'aria-valuemax': '100' }, bar)), figure = make('button', { type: 'button', id: 'whole', 'aria-pressed': 'false' }, 'Whole figure'), again = make('button', { type: 'button', id: 'asshot' }, 'As in the photo');
  const photograph = make('figure', { class: 'shot' }, shot, make('figcaption', {}, 'Your photograph')), pair = make('div', { class: 'pair' }, photograph, make('figure', { class: 'mine' }, view, making, make('div', { class: 'views' }, again, figure), make('figcaption', {}, 'Your character')));
  const hair = make('select', { id: 'hair' }), glasses = make('input', { id: 'glasses', type: 'checkbox' }), beard = make('input', { id: 'beard', type: 'checkbox' }), range = (id, min, max, step) => make('input', { id, type: 'range', min: String(min), max: String(max), step: String(step) }), tone = range('tone', -100, 100, 5), wide = range('wide', 88, 112, 1), tall = range('tall', 150, 200, 1), tallsay = make('output', { for: 'tall' }), widesay = make('output', { for: 'wide' }), tonesay = make('output', { for: 'tone' });
  const bodies = make('div', { id: 'bodies', role: 'radiogroup', 'aria-label': 'Body' }); for (const c of characters) bodies.append(make('label', {}, make('input', { type: 'radio', name: 'body', value: c.id }), make('span', {}, c.name)));
  const hand = make('fieldset', { class: 'hand', disabled: true }, make('legend', {}, 'Change by hand'), field('hair', 'Hair', hair), make('div', { class: 'ticks' }, make('label', { class: 'check' }, glasses, make('span', {}, 'Glasses')), make('label', { class: 'check' }, beard, make('span', {}, 'Beard'))), field('tone', 'Skin', tone, tonesay), field('wide', 'Build', wide, widesay), field('tall', 'Height', tall, tallsay), bodies), note = make('p', { id: 'tell', class: 'small', hidden: true }), further = make('div', { id: 'further', hidden: true });
  root.replaceChildren(pair, note, hand, further);

  let job = 0, file = null, more = [], base = null, by = {} /* what was chosen by hand, and nothing else: the rest is for the maker to decide */, got = null, scene = null, busy = null, wish = false, later = 0, wholeUntil = 0, able = null, camera = null, asked = '';      // asked: the choices that the maker was given last
  const free = { hair: false, glasses: false, beard: false };      // which of them the maker could not give when asked
  const progress = (at, words) => { if (at >= 0) { bar.style.transform = `scaleX(${Math.min(1, at)})`; bar.parentNode.setAttribute('aria-valuenow', String(Math.round(Math.min(1, at) * 100))); } if (words && say.textContent !== words) say.textContent = words; };
  const wordsOf = { wide: v => v < 95 ? 'slim' : v > 105 ? 'broad' : 'medium', tall: v => `${v} cm`, tone: v => !+v ? 'as in the photo' : v > 0 ? 'lighter' : 'darker' };
  const tell = () => { for (const [i, o, k] of [[wide, widesay, 'wide'], [tall, tallsay, 'tall'], [tone, tonesay, 'tone']]) { o.textContent = wordsOf[k](i.value); i.setAttribute('aria-valuetext', o.textContent); } };
  function controls() {      // as the head is now
    const l = got?.look; hand.disabled = !l; if (!l) return; if (by.height === undefined) tall.value = Math.round((l.height || 1) * CM); if (by.wide === undefined) wide.value = Math.round((l.wide || 1) * 100); for (const r of bodies.querySelectorAll('input')) r.checked = characters.find(c => c.id === r.value).look.body === l.body;
    const given = JSON.parse(asked || '{}'), q = got.parts || {}, p = { glasses: q.glasses ?? q.GLAS, beard: q.beard ?? q.BEAR }; for (const [k, i] of [['glasses', glasses], ['beard', beard]]) { if (given[k] && !p[k]) free[k] = true; if (by[k] === undefined || free[k]) i.checked = !!p[k]; i.disabled = free[k]; i.parentNode.title = free[k] ? 'There are none in your picture' : ''; } if (!hair.options.length) { hair.append(new Option('From your picture', 'own')); (able?.hairs || []).forEach((n, i) => hair.append(new Option(typeof n === 'string' ? n : n.name, String(i)))); hair.append(new Option('None', 'none')); } if (by.hair === undefined) hair.value = 'own'; tell();
  }
  const choices = () => ({ ...by }), dressed = l => { const c = characters.find(c => c.look.body === by.build) || characters[0]; return { ...c.look, ...l, body: by.build, face: null, ...(by.wide === undefined ? {} : { wide: by.wide }), ...(by.height === undefined ? {} : { height: by.height }) }; };      // the maker knows the colours that it saw; the clothes are those of the character whose body it is
  // The photograph in its frame. The crop that the maker gives has the frame of the first view and is empty where the photograph ends: there it goes on as a dark blur of itself, and both pictures are brought as much nearer (the answer) as makes it fill the width. Until the crop is there: the middle of the picture
  function photo(from, cut) {
    const W = shot.width = 900, H = shot.height = 1200, g = shot.getContext('2d'), w = from.width, h = from.height, small = (a, b) => { const c = document.createElement('canvas'); c.width = a; c.height = b; const q = c.getContext('2d', { willReadFrequently: true }); q.imageSmoothingQuality = 'high'; return [c, q]; }; g.imageSmoothingQuality = 'high';
    if (!cut) { const k = Math.max(W / w, H / h); g.drawImage(from, (W - w * k) / 2, (H - h * k) * (h > w ? .35 : .5), w * k, h * k); return 1; }
    const [a, q] = small(60, 80); q.drawImage(from, 0, 0, 60, 80); const d = q.getImageData(0, 0, 60, 80).data; let x0 = 60, x1 = 0, y0 = 80, y1 = 0; for (let y = 0; y < 80; y++) for (let x = 0; x < 60; x++) if (d[(y * 60 + x) * 4 + 3] > 250) { x0 = Math.min(x0, x); x1 = Math.max(x1, x + 1); y0 = Math.min(y0, y); y1 = Math.max(y1, y + 1); }
    const near = x1 > x0 ? Math.min(1.25, Math.max(1, .5 / Math.max(.4, .5 - Math.max(x0, 60 - x1) / 60))) : 1; if (x1 > x0) { const [b, r] = small(9, 12); r.drawImage(a, x0, y0, x1 - x0, y1 - y0, 0, 0, 9, 12); g.drawImage(b, -60, -60, W + 120, H + 120); g.fillStyle = 'rgba(16,28,38,.62)'; g.fillRect(0, 0, W, H); }
    g.drawImage(from, W * (1 - near) / 2, H * (1 - near) / 2, W * near, H * near); return near;
  }
  // Where the card cannot draw the own head the body is shown as it is without one: a character is made all the same, and others see it whole
  const plainly = () => import('../avatar.js'), blank = () => Object.assign(document.createElement('canvas'), { width: 198, height: 264 });
  async function open(head, look, cam) {
    try { return await draw(view, head, { look, camera: cam }); } catch (e) { console.warn('the own head:', e); note.textContent = 'This browser cannot draw your own head here. On campus the others see it.'; note.hidden = false; const p = await (await plainly()).portrait(view, look, null), stop = typeof p === 'function' ? p : () => p.stop(); return { plain: true, set: async (_, l) => { await p.set?.(l, null); }, first() {}, whole() {}, turned: () => 0, stop }; }
  }
  async function take(r, mine, fresh) {
    const look = dressed(r.look), size = { width: 198, height: 264 }, picture = await (scene?.plain ? Promise.reject(new Error('plain')) : still(r.head, { look, ...size })).catch(async () => { try { return await (await plainly()).still(look, null, size); } catch { return blank(); } }); if (mine !== job) return;
    camera = r.camera || null; if (r.photo) { const near = photo(r.photo, true); photograph.classList.add('cut'); r.photo.close?.(); if (camera) camera = { ...camera, fov: 2 * Math.atan(Math.tan(camera.fov / 2) / near) }; } const was = got; got = { look, parts: r.parts, face: r.head, picture }; note.textContent = typeof r.tell === 'string' ? r.tell : ''; note.hidden = !note.textContent;
    if (!scene) { const s = await open(r.head, look, camera); if (mine !== job) return s.stop(); scene = s; } else { await scene.set(r.head, look); if (fresh || !was) scene?.first(camera); } if (mine !== job) return; controls(); onChange(got);
  }
  function quiet() { scene?.stop(); scene = null; }
  async function run(f, what) {      // one after the other; what is asked for meanwhile is asked for once, at the end
    const mine = ++job; let done; const me = busy = new Promise(r => done = r); view.setAttribute('aria-busy', 'true');
    try { await what(mine); } catch (e) { if (mine === job && !e?.given) { console.warn(e); await f(e); } } finally { if (busy === me) { busy = null; view.removeAttribute('aria-busy'); making.hidden = true; } done(); } if (wish && mine === job) { wish = false; change(); }
  }
  function begin(from, id) {
    if (busy) ask.stop(); file = from; base = id; more = []; by = { build: characters.find(c => c.id === id).look.body }; got = null; free.glasses = free.beard = false; hair.replaceChildren(); tone.value = 0; note.hidden = true; wish = false; clearTimeout(later); quiet(); view.getContext('2d').clearRect(0, 0, 1e4, 1e4); root.classList.remove('alone'); photograph.classList.remove('cut'); shot.getContext('2d').clearRect(0, 0, 1e4, 1e4); controls(); onChange(null); if (innerWidth <= 1040) requestAnimationFrame(() => root.scrollIntoView({ block: 'start', behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' }));
    makeIt(); createImageBitmap(from, { imageOrientation: 'from-image' }).then(b => { if (file === from && !photograph.classList.contains('cut')) photo(b); b.close(); }, () => {});
  }
  const makeIt = () => run(e => { file = null; quiet(); onWrong(kind(e)); }, async mine => {
    making.hidden = false; progress(.02, 'Opening the picture'); ask.able().then(a => { able = a; offer(); }, () => {}); asked = JSON.stringify(choices()); const r = await ask.make(file, { more, choices: choices(), onProgress: (a, w) => { if (mine === job) progress(a * .94, w); } }); if (mine !== job) return; progress(.96, 'Drawing your character'); await take(r, mine, true);
  });
  function change() { if (!file || !got) return; if (busy) { wish = true; return; } run(() => { note.textContent = 'That could not be changed. Your character stays as it was.'; note.hidden = false; controls(); }, async mine => { asked = JSON.stringify(choices()); const r = await ask.again(choices()); if (mine === job) await take(r, mine); }); }
  const soon = ms => { clearTimeout(later); later = setTimeout(change, ms); }, showWhole = yes => { scene?.whole(yes); figure.setAttribute('aria-pressed', String(!!yes)); };
  hand.addEventListener('input', e => {
    const t = e.target; tell(); if (t === hair) by.hair = /^\d+$/.test(hair.value) ? +hair.value : hair.value; else if (t === glasses) by.glasses = glasses.checked; else if (t === beard) by.beard = beard.checked; else if (t === tone) by.tone = tone.value / 100; else if (t.name === 'body') by.build = characters.find(c => c.id === t.value).look.body;
    if (t === wide) by.wide = wide.value / 100; if (t === tall) by.height = tall.value / CM; if (t === wide || t === tall || t.name === 'body') { showWhole(true); clearTimeout(wholeUntil); wholeUntil = setTimeout(() => showWhole(false), 3500); } if (got && (t === wide || t === tall)) { got.look = dressed(got.look); scene?.set(got.face, got.look); onChange(got); } soon(t.type === 'range' ? 260 : 0);
  });
  figure.onclick = () => { clearTimeout(wholeUntil); showWhole(figure.getAttribute('aria-pressed') !== 'true'); }; again.onclick = () => { clearTimeout(wholeUntil); showWhole(false); scene?.first(camera); sayTurn(); };
  const sayTurn = () => { const a = scene?.turned() ?? 0; view.setAttribute('aria-valuenow', String(a)); view.setAttribute('aria-valuetext', Math.abs(a) < 15 ? 'from the front' : Math.abs(a) > 150 ? 'from behind' : `${Math.abs(a)} degrees from its ${a > 0 ? 'left' : 'right'}`); }; view.addEventListener('turned', () => requestAnimationFrame(() => requestAnimationFrame(sayTurn)));

  // ---- NOT USED YET: more pictures of the same head. All of it stands behind `more` of make.js (MORE there): until the maker says that it can use them nothing of this is shown, and no camera is asked for. ?more=1 shows it for trying; makeHead() then gets them as `more`, in the order left, right, and is free to leave them alone.
  function offer() {
    if (!able?.more && new URLSearchParams(location.search).get('more') !== '1') return; if (further.childElementCount) return; further.hidden = false; const pick = make('input', { type: 'file', accept: 'image/*', multiple: true, hidden: true }), two = make('button', { type: 'button' }, 'Add two more pictures'), turn = make('button', { type: 'button', id: 'turnbefore', hidden: !navigator.mediaDevices?.getUserMedia }, 'Turn before the camera'), said = make('p', { class: 'small', role: 'status' });
    further.append(make('p', {}, 'If you like: from the side your character becomes more like you with two more pictures, turned half to the left and half to the right.'), make('div', { class: 'row' }, two, turn, pick), said); two.onclick = () => pick.click(); pick.onchange = () => { const f = [...pick.files].slice(0, 2); pick.value = ''; if (f.length && file) { more = f; said.textContent = `${f.length === 1 ? 'One more picture is' : 'Two more pictures are'} used.`; makeIt(); } };
    turn.onclick = async () => { const { turnBefore } = await import('./turn.js'); const f = await turnBefore(further, turn); if (f && file) { more = f; said.textContent = 'The pictures of your turn are used. They stay on this device.'; makeIt(); } };
  }
  return {
    make: begin, get busy() { return busy; }, get got() { return got; }, get file() { return file; },
    // everything that was changed by hand has arrived in `got`
    async settled() { clearTimeout(later); if (file && got && JSON.stringify(choices()) !== asked) change(); while (busy) await busy; return got; },
    async show(look, head) { const mine = ++job; file = null; got = null; root.classList.add('alone'); making.hidden = true; quiet(); const s = await open(head, look, null); if (mine !== job) return s.stop(); scene = s; },
    stop() { ++job; if (busy) ask.stop(); clearTimeout(later); clearTimeout(wholeUntil); quiet(); busy = null; }, letGo() { ask.stop(); quiet(); letCardGo(); letBodiesGo(); } };
}
