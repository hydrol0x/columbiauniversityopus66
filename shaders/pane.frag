// The room as a large pane mirrors it by night (InsideArt::reflect): drawn once more behind the pane, plainly: the colour of each thing and the light that lies in its corners. A pane gives back a twentieth, there grain and gloss are not missed
in vec3 vP, vN, vE; in vec2 vUV; flat in vec4 vM; in vec3 vC; in vec4 vX; layout(location = 0) out vec4 o; uniform vec4 uPl, uGlow; uniform float uVitre; uniform vec3 uDay;
void main() {
    if (dot(vP, uPl.xyz) > uPl.w - .004) discard;      // it stands beyond the glass
    if (uVitre > .5) { float nv = max(abs(dot(normalize(vN), normalize(uCam.xyz - vP + 2. * uPl.xyz * (uPl.w - dot(uCam.xyz, uPl.xyz))))), .12); o = vec4(pow(vC * vC, vec3(.45 / nv)) * mix(.55, 1., smoothstep(.12, .55, nv)), 1.); return; }      // glass on the shelves: it takes from what stands behind it, most at its rim
    int kind = int(vM.x + .5); vec3 base = vC * vC, c = base * vE * vX.w; if (kind == F_GLOW || kind == F_SHADE) c = vM.z > .5 && vM.z < 1.5 ? base * uDay * vM.y * .1 : base * vM.y * .1 * uGlow.x * (uGlow.y > .5 ? min(.8, (.50 + .012 * vM.y) / max(vM.y * dot(base, vec3(.3, .6, .1)), .1)) /* in a mirror held as the lamp itself is (inside.frag) */ : .6);
    o = vec4(c, 1.); }
