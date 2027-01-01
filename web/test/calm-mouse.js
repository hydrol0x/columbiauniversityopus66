// For browsers without a window. When a page there catches the mouse, Chromium sets it back to the middle again and again and reports each time: 60,000 movements a second,
// 900 MB of them after two minutes, which no real mouse does. So in tests the page only believes that the mouse is caught; movements come from the test as events.
(() => {
  let by = null; const tell = () => document.dispatchEvent(new Event('pointerlockchange'));
  Object.defineProperty(Document.prototype, 'pointerLockElement', { configurable: true, get: () => by });
  Element.prototype.requestPointerLock = function () { by = this; setTimeout(tell); return Promise.resolve(); };
  Document.prototype.exitPointerLock = () => { if (by) { by = null; setTimeout(tell); } };
})();
