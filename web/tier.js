// Which kind of device this is, for web_tier of the engine (src/quality.h): 0 a telephone or a weak laptop, 1 an ordinary computer or tablet, 2 a computer with a strong graphics card.
// Only a first guess: the engine draws fewer pixels by itself when pictures come late (src/hold.cpp), and the menu offers all three.
const STRONG = /RTX|GTX\s*(9[78]0|1[0-9]{3})|TITAN|Quadro (P[2-9]|T|RTX)|Radeon (Pro|RX\s*([5-9]\d{3}|[67]\d{2}|5[6-9]\d|Vega))|Arc(\(TM\))? [AB]\d|Apple M\d+ (Pro|Max|Ultra)|Apple M[3-9]/i;
const WEAK = /SwiftShader|llvmpipe|Basic Render|Software|HD Graphics (?!7)|GMA|Mali-(4|T|G[35]\d\b)|Adreno \(TM\) [3-6]\d{2}|PowerVR|Radeon (HD|R[2-7])|GeForce (GT |[2-8]\d{2}M?\b|9[1-4]0MX?\b)/i;
export function deviceTier(renderer, { phone = false, tablet = false, memory = 8, float = true } = {}) {
  if (phone || !float || memory <= 2 || WEAK.test(renderer)) return 0;
  if (tablet) return /Apple|Adreno \(TM\) [78]|Mali-G7[1-9]\d|Immortalis/i.test(renderer) ? 1 : 0;
  return STRONG.test(renderer) && memory > 4 ? 2 : 1;
}
// gl: any WebGL2 context, or none: then one is made and given back
export function guessTier(gl) {
  const mine = !gl; gl ||= document.createElement('canvas').getContext('webgl2'); if (!gl) return null; // no WebGL 2: nothing can be done here
  const info = gl.getExtension('WEBGL_debug_renderer_info'), renderer = String(gl.getParameter(info ? info.UNMASKED_RENDERER_WEBGL : gl.RENDERER)), float = !!gl.getExtension('EXT_color_buffer_float'), half = !!gl.getExtension('EXT_color_buffer_half_float');
  const ua = navigator.userAgent, touch = navigator.maxTouchPoints > 1, phone = navigator.userAgentData?.mobile ?? /iPhone|iPod|Android.*Mobile/.test(ua), tablet = !phone && (/iPad|Android/.test(ua) || (/Macintosh/.test(ua) && touch));
  if (mine) gl.getExtension('WEBGL_lose_context')?.loseContext();
  return !float && !half ? null : { tier: deviceTier(renderer, { phone, tablet, memory: navigator.deviceMemory ?? 8, float }), renderer, phone, tablet };
}
