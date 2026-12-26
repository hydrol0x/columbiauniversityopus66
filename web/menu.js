// The door: who one is (name, school, a head from a photo or one of three ready-made characters), and the way back in for those who have been here.
import { list as schools } from './schools.js';
import { store } from './net.js';
import { file } from './config.js';

const $ = i => document.getElementById(i), PHONE = matchMedia('(pointer:coarse)').matches;
let avatar = null, room = null; export const faces = () => avatar ||= import('./avatar.js').catch(e => { avatar = null; throw e; });      // for the older kind of face ("FACE" 1): whoever has one, or meets one
export const isHead = b => b?.length > 8 && b[0] === 72 && b[1] === 69 && b[2] === 65 && b[3] === 68;      // a whole head ("HEAD" 2, docs/OWNHEADS.md) in its place
export const letFaces = () => { avatar?.then(m => m.letGo?.(), () => {}); room?.then(r => r.letGo(), () => {}); };      // the walk begins: all of this memory is for the campus now

export async function createMenu(net, { onEnter, onSave, onCancel }) {
  const characters = await (await fetch(file('characters.json'))).json(), ready = id => characters.find(c => c.id === id), sameLook = (a, b) => JSON.stringify({ ...a, face: null }) === JSON.stringify({ ...b, face: null });
  const readyOf = look => look && !look.face && characters.find(c => sameLook(c.look, look) || c.look.body === look.body)?.id;
  const form = $('form'), name = $('name'), school = $('school'); let mode = 'new';
  // what the photo has become: file, look, face (bytes, or null while it is the one that the server already has), busy: whether it is being made
  let own = {}, turnNo = 0, stopBust = null;

  for (const s of schools.all) school.add(new Option(s.name.includes(s.short) ? s.name : `${s.short}, ${s.name}`, s.id));
  for (const c of characters) {
    const l = document.createElement('label'); l.className = 'tile'; const i = Object.assign(document.createElement('input'), { type: 'radio', name: 'who', value: c.id }), p = document.createElement('span'), m = Object.assign(new Image(), { src: file(`portraits/${c.id}.jpg`), alt: '', draggable: false }), t = document.createElement('span');
    p.className = 'pic'; t.className = 'cap'; t.textContent = c.name; p.append(m); l.append(i, p, t); $('tiles').append(l);
  }
  $('shoot').hidden = !PHONE;
  const who = () => form.elements.who.value, err = (id, words, field) => { $(id).textContent = words || ''; field?.toggleAttribute('aria-invalid', false); if (field) words ? field.setAttribute('aria-invalid', 'true') : field.removeAttribute('aria-invalid'); };

  // ---- the head. Everything that makes and shows it (web/ownhead, the bodies, the maker itself) is fetched when a photo has been chosen, or when somebody comes back with such a head; nobody else loads a byte of it
  const bring = () => room ||= import('./ownhead/door.js').then(m => m.openRoom($('room'), { characters, onWrong(words) { own = {}; $('ownthumb').hidden = true; $('ownicon').style.display = ''; err('whoerr', words); studio(); }, onChange(got) { if (!own.file) return; own.look = got?.look || null; own.face = got?.face || null; own.busy = !got; if (got) thumb(got.picture); studio(); } })).catch(e => { room = null; throw e; });
  async function bust(canvas, look, face) { stopBust?.(); stopBust = null; const no = ++turnNo, r = await (await faces()).portrait(canvas, look, face); const stop = typeof r === 'function' ? r : () => r?.stop?.(); if (no !== turnNo) stop(); else stopBust = stop; }
  const still = () => { turnNo++; stopBust?.(); stopBust = null; room?.then(r => r.stop(), () => {}); };
  function thumb(from) { const c = $('ownthumb'), g = c.getContext('2d'), k = Math.max(c.width / from.width, c.height / from.height); g.clearRect(0, 0, c.width, c.height); g.drawImage(from, (c.width - from.width * k) / 2, (c.height - from.height * k) / 2, from.width * k, from.height * k); c.hidden = false; $('ownicon').style.display = 'none'; }
  function studio() {
    const on = who() === 'own', large = on && !!(own.file || own.whole); $('studio').hidden = !on; $('panel').classList.toggle('photo', on); $('panel').classList.toggle('large', large); $('studio').classList.toggle('large', large); $('studio').classList.toggle('empty', !own.look && !own.busy); $('ask').hidden = !!(own.look || own.busy);
    $('room').hidden = !large; $('bustbox').hidden = large || !own.look; $('consentrow').hidden = !own.file; $('pick').textContent = own.look || own.busy ? 'Another picture' : 'Choose a photo'; $('shoot').hidden = !PHONE || !!(own.look || own.busy);
  }
  function make(file, base) {
    still(); const me = own = { file, busy: true, look: null, face: null }; err('whoerr', ''); studio();
    bring().then(r => { if (own === me) r.make(file, base); }, e => { console.warn(e); if (own !== me) return; own = {}; err('whoerr', 'What makes the character could not be fetched. Please check the connection and choose the photo again.'); studio(); });
  }
  const take = e => { const f = e.target.files[0]; e.target.value = ''; if (!f) return; form.elements.who.value = 'own'; $('consent').checked = false; make(f, ready(own.last)?.id || characters[0].id); };
  $('file').addEventListener('change', take); $('camera').addEventListener('change', take); $('pick').onclick = () => $('file').click(); $('shoot').onclick = () => $('camera').click();
  $('tiles').addEventListener('change', () => { if (who() !== 'own') own.last = who(); err('whoerr', ''); studio(); });
  $('tiles').addEventListener('click', e => { if (e.target.value === 'own' && e.detail && !own.look && !own.busy) $('file').click(); });      // by hand only: the arrow keys pass over this choice too
  addEventListener('dragover', e => { if (!$('door').hidden) e.preventDefault(); }); addEventListener('drop', e => { if ($('door').hidden) return; e.preventDefault(); const f = [...e.dataTransfer.files].find(f => f.type.startsWith('image/')); if (f && !form.hidden) take({ target: { files: [f] } }); });

  // ---- the form
  const clean = s => s.normalize('NFC').replace(/[\p{Cc}\p{Cf}\p{Zl}\p{Zp}]/gu, '').replace(/\s+/g, ' ').trim();
  school.addEventListener('change', () => { school.classList.toggle('none', !school.value); if (school.value) err('schoolerr', '', school); }); name.addEventListener('input', () => { if ($('nameerr').textContent && clean(name.value)) err('nameerr', '', name); }); $('consent').addEventListener('change', () => err('whoerr', ''));
  function check() {
    const n = clean(name.value); let first = null; const bad = (id, words, field) => { err(id, words, field); if (words) first ||= field; };
    bad('nameerr', !n ? 'Please enter your name.' : [...n].length < 2 || [...n].length > 24 ? 'A name has 2 to 24 characters.' : '', name); bad('schoolerr', school.value ? '' : 'Please choose your school. Guests choose “Visiting”.', school);
    const w = who(); let words = '', at = form.elements.who[0]; if (!w) words = 'Please choose a character.'; else if (w === 'own' && !own.look) words = 'Choose a photo first, or pick one of the three characters.', at = $('pick'); else if (w === 'own' && own.file && !$('consent').checked) words = 'Please confirm that you may use this photo.', at = $('consent');
    err('whoerr', words); if (words) first ||= at; first?.focus(); first?.scrollIntoView({ block: 'nearest' }); return first ? null : { name: n, school: school.value };
  }
  const small = () => { try { const c = document.createElement('canvas'); c.width = 132; c.height = 176; const g = c.getContext('2d'); g.fillStyle = '#23394a'; g.fillRect(0, 0, 132, 176); g.drawImage($('ownthumb'), 0, 0, 132, 176); return c.toDataURL('image/jpeg', .82); } catch { return null; } };
  function busy(on, words) { const b = $('enter'); b.disabled = on; b.textContent = words || (mode === 'new' ? 'Enter campus' : 'Save'); }
  form.addEventListener('submit', async e => {
    e.preventDefault(); err('formerr', ''); if (who() === 'own' && own.file && room) { busy(true, 'Making your character'); try { await (await room).settled(); } catch { /* it has been told */ } busy(false); } const base = check(); if (!base) return;
    const w = who(), mine = w === 'own', what = { ...base, look: mine ? own.look : ready(w).look }; if (mine ? own.file : mode !== 'new') what.face = mine ? own.face : null;
    busy(true, mode === 'new' ? 'One moment' : 'Saving'); store.set('picture', mine ? own.file ? small() : store.get('picture') : null);
    try { if (mode === 'new') await onEnter(what); else await onSave(what); still(); } catch (e) { err('formerr', e.message || 'That did not work. Please try again.'); if (e.status === 400 && /name/i.test(e.message)) err('nameerr', '', name), name.setAttribute('aria-invalid', 'true'); } finally { busy(false); }
  });
  $('cancel').onclick = () => { still(); onCancel(); };

  // ---- what the door shows
  function fill(p) {
    name.value = p?.name || ''; school.value = schools.has(p?.school) ? p.school : ''; school.classList.toggle('none', !school.value); own = {}; $('ownthumb').hidden = true; $('ownicon').style.display = ''; $('consent').checked = false; for (const [i, f] of [['nameerr', name], ['schoolerr', school], ['whoerr'], ['formerr']]) err(i, '', f);
    if (p?.look?.face) { own = { look: p.look, face: null }; form.elements.who.value = 'own'; const pic = store.get('picture'); if (pic) { const i = new Image(); i.onload = () => thumb(i); i.src = pic; } net.face(p).then(async b => { if (own.look !== p.look || own.file) return; if (!isHead(b)) return bust($('bust'), p.look, b); own.whole = true; studio(); await (await bring()).show(p.look, b); }).catch(e => console.warn(e)); } else form.elements.who.value = readyOf(p?.look) || (p ? characters[0].id : '');
    if (p && !own.look) own.last = who(); studio();
  }
  function show(m, p) {
    mode = m; still(); $('form').hidden = m === 'back'; $('back').hidden = m !== 'back'; $('cancel').hidden = m === 'new'; $('have').hidden = m !== 'new'; $('mast').hidden = false; busy(false); err('backsay', '');
    if (m === 'back') {
      $('backname').textContent = p.name; $('backschool').textContent = schools.short(p.school); const c = $('backface'), g = c.getContext('2d'), i = new Image(), pic = p.look?.face ? store.get('picture') : null; g.clearRect(0, 0, c.width, c.height); i.onload = () => { const k = Math.max(c.width / i.width, c.height / i.height); g.drawImage(i, (c.width - i.width * k) / 2, (c.height - i.height * k) / 2, i.width * k, i.height * k); };
      if (pic || !p.look?.face) i.src = pic || file(`portraits/${readyOf(p.look) || characters[0].id}.jpg`); else net.face(p).then(async b => { if (!isHead(b)) return bust(c, p.look, b); const m = await import('./ownhead/show.js'), s = await m.still(b, { look: p.look, width: c.width, height: c.height }).catch(async () => (await faces()).still(p.look, null, { width: c.width, height: c.height })); if (mode === 'back') g.drawImage(s, 0, 0); }).catch(() => {});
    } else fill(p);
  }
  return { show, still, get own() { return own; }, get mode() { return mode; }, get empty() { return !name.value.trim() && !who() && !own.file; }, say: w => err('backsay', w), warn: w => err('formerr', w) };
}
