// Rooms behind glass (interior mapping) and distant procedural facades.
vec4 nrm(vec3 c) { vec4 t = texture(uNrm, c); return vec4(t.a, t.g, t.r, 1.); }   // stored as (rough, ny, rough, nx)
vec4 nrmL(vec3 c, float l) { vec4 t = textureLod(uNrm, c, l); return vec4(t.a, t.g, t.r, 1.); }
vec4 nrmG(vec3 c, vec2 gx, vec2 gy) { vec4 t = textureGrad(uNrm, c, gx, gy); return vec4(t.a, t.g, t.r, 1.); }
// The brick of the bond under st: column (two to a pair), course.
vec2 brickId(vec2 st, vec2 bond) { float kd = floor(bond.y * .01), r = floor(st.y * (bond.y - kd * 100.)), x = st.x * bond.x - .5 * mod(r, 2.), c = floor(x); return vec2(c * 2. + (kd < 1.5 ? step(.6667, x - c) : kd > 2.5 && mod(r, 6.) > 4.5 ? step(.5, x - c) : 0.), r); }
// How a brick was set: back from the line of the wall (0 to 1), and leaning a little about both axes (-.5 to .5)
vec3 brickSet(vec2 id) { return vec3(hash12(id + 43.1), hash22(id + 19.7) - .5); }
// Relief of brickwork, all as shares of the depth of the joint or in radians
const float BK_DEPTH = 1., BK_BACK = .30, BK_TILT = .035, BK_SKY = TIER < 2 ? 0. : 1.;
// Height of the sheet at q; single bricks lie back from the line of the wall. bw: the bond, and how far this pixel's face was moved on the sheet
float relief(vec2 q, float layer, float lod, vec4 bw) { float h = textureLod(uAlb, vec3(q, layer), lod).a; return bw.x > 0. && BK_BACK > 0. ? h * (1. - BK_BACK * brickSet(brickId(q - bw.zw, bw.xy)).x) : h; }
// How much of an overcast sky a point in a joint still sees. The brick above hides the high sky, which is the brightest: mortar is dark along its upper edge and light along the lower one.
// deep: metres from the mortar to the face, inv: sheet per metre
float jointSky(vec2 q, float h, float layer, float lod, vec4 bw, float deep, float inv) {
    const vec4 y = vec4(.0012, .003, .006, .010); float u = 0., d = 0., side = 0.; for (int i = 0; i < 4; i++) u = max(u, (relief(q + vec2(0., y[i] * inv), layer, lod, bw) - h) * deep / y[i]);
    for (int i = 1; i < 3; i++) d = max(d, (relief(q - vec2(0., y[i] * inv), layer, lod, bw) - h) * deep / y[i]);
    for (int k = -1; k < 2; k += 2) { float s = max(relief(q + vec2(float(k) * .0025 * inv, 0.), layer, lod, bw) - h, (relief(q + vec2(float(k) * .006 * inv, 0.), layer, lod, bw) - h) * .417) * deep / .0025; side += .5 / sqrt(1. + max(s, 0.) * max(s, 0.)); }
    float cu = u / sqrt(1. + u * u), cd = d / sqrt(1. + d * d); return ((atan(1., u) * .5 + cu * sqrt(1. - cu * cu) * .5 + .6667 * (1. - cu * cu * cu)) / 1.4521 * .8 + (atan(1., d) + cd * sqrt(1. - cd * cd)) / 1.5708 * .2) * side;
}
// How far the courses of a brick wall lie off the level here, in metres: long waves of three millimetres, short ones of one. Taken from the place in the world, so that they run on round the corners.
float courseWave(vec3 p) { vec2 q = p.xy + p.z * vec2(.13, -.09); return .0072 * (vnoise(q * .43 + 5.) - .5) + .0026 * (vnoise(q * 2.1 + 41.) - .5); }
// Brickwork (kBond in world.cpp): every brick of a wall takes its face from some other brick of the sheet that sits the same way in the bond.
vec2 brickPick(vec2 st, vec2 gx, vec2 gy, vec2 bond, out float tone, out vec2 id) {
    tone = 0.; id = vec2(0.); if (bond.x <= 0.) return vec2(0.); float kd = floor(bond.y * .01), C = bond.y - kd * 100., r = floor(st.y * C), x = st.x * bond.x - .5 * mod(r, 2.), c = floor(x), f = x - c, part = kd < 1.5 ? step(.6667, f) : kd > 2.5 && mod(r, 6.) > 4.5 ? step(.5, f) : 0.;
    id = vec2(c * 2. + part, r); vec2 h = hash22(id + 31.7); float dr = kd > 2.5 ? floor(h.y * C / 6.) * 6. : floor(h.y * C); tone = (hash12(id + 7.3) - .5) * smoothstep(1.2, 3., 1. / (C * max(length(gx), length(gy)) + 1e-6));
    return vec2((floor(h.x * bond.x) + .5 * mod(dr, 2.)) / bond.x, dr / C);
}
// Two bricks inside one quad of pixels come from far parts of the sheet. llvmpipe measures anisotropy from that jump, whatever gradients it is handed, and returns the mean
// of the sheet: dark dashes down the middle of the joints. Such quads read one plain level, both here and on real hardware. -1: no seam.
float seamLod(vec2 id, vec2 gx, vec2 gy) { return fwidth(id.x) + fwidth(id.y) > 0. ? max(0., .25 * log2(max(dot(gx, gx) * dot(gy, gy), 1e-24)) + log2(float(textureSize(uAlb, 0).x))) : -1.; }
// Slates of a roof (bid, bond: as brickPick laid them): a few were put in anew and are still dark and clean, some have gone pale or rusty, and here and there one has lost its tail or a corner, so that the one below shows, in shade
void slateWear(vec2 st, vec2 bond, vec2 id, float px, inout vec3 alb, inout float rough) {
    float C = bond.y - floor(bond.y * .01) * 100.; vec2 f = vec2(fract(st.x * bond.x - .5 * mod(id.y, 2.)), fract(st.y * C)), h = hash22(id + 311.), g = hash22(id + 47.); float near = clamp(1.6 - px * 14., 0., 1.);
    float l = dot(alb, vec3(.3, .59, .11)); if (h.x < .030) alb = mix(alb, l * vec3(.62, .68, .80), .85); else if (h.x < .055) alb = mix(alb, l * vec3(1.30, 1.27, 1.20), .8); else if (h.x < .072) alb = mix(alb, l * vec3(1.22, .98, .78), .6);
    if (h.y < .012) { float e = .16 + .34 * g.x + (g.y - .5) * .9 * (f.x - .5) + .05 * (vnoise(vec2(f.x * 7., id.x)) - .5); if (g.y > .55) e = 1.24 * (f.x - .45 - .3 * g.x) * (g.x > .5 ? 1. : -1.); float d = e - f.y, a = smoothstep(-.5 * px, .5 * px, d - .01); alb *= mix(1., mix(.62, .30, smoothstep(.22, 0., d)), a * near); rough = mix(rough, .85, a * near); }
}
// What no sheet can hold: bricks of one firing lie in loose clusters, darker and greyer or lighter; here and there a mended patch in newer brick; faint white
// blooms where lime comes out of the joints and spreads over the brick below. q: metres on the wall, id: the brick, gloss: roughness of the sheet (mortar is the roughest), amt: how mixed the firing is
void brickWear(vec2 q, vec2 id, float tone, float gloss, float amt, float dist, inout vec3 alb) {
    float z = vnoise(id * vec2(.05, .13) + 3.) * .6 + vnoise(id * vec2(.17, .41) + 11.) * .4, face = 1. - smoothstep(.82, .92, gloss), k = smoothstep(.56, .80, z + tone * .45) * amt * face; alb = mix(alb, vec3(dot(alb, vec3(.35, .5, .15))) * vec3(1.0, .74, .80), k * .40); alb *= 1. + tone * .18 - (z - .48) * .24 * amt;
    float nf = smoothstep(90., 55., dist); if (nf > 0.) {
        const vec2 cs = vec2(34., 19.); vec2 rc = floor(id / cs), h = hash22(rc + 57.), g = hash22(rc + 91.); if (h.x < .07) { vec2 d = abs(id + .5 - (rc + mix(vec2(.3), vec2(.7), g)) * cs) - vec2(3. + 6. * g.y, 1.5 + 3. * h.y); if (max(d.x, d.y) < 0.) alb *= mix(vec3(1.), h.y < .6 ? mix(vec3(1.), vec3(1.20, 1.10, 1.02), face) : vec3(.86, .87, .89), nf); }
        {   // joints raked out and filled anew, brick by brick up to a ragged edge: harder, paler and greyer than the old mortar, or sandier; the bricks between them were brushed clean
            const vec2 rs = vec2(46., 34.); vec2 pc = floor(id / rs), a = hash22(pc + 23.), b = hash22(pc + 151.); if (a.x < .085) { vec2 e = (id + .5 - (pc + .32 + .36 * b) * rs) / mix(vec2(5., 4.), vec2(14., 10.), a.y); float in_ = step(length(e) + .7 * (vnoise(id * vec2(.23, .37) + 7.) - .5) + .22 * (hash12(id + 61.) - .5), 1.) * nf;
                float l = dot(alb, vec3(.35, .5, .15)); alb = mix(alb, b.y < .65 ? vec3(.315, .305, .285) * (.86 + .28 * vnoise(q * 37.)) : vec3(.27, .215, .155) * (.86 + .28 * vnoise(q * 37.)), in_ * (1. - face) * .21); alb *= mix(1., 1.03, in_ * face); } }
        float w = smoothstep(.45, .85, vnoise(q * vec2(7., 4.) + 5.) * .45 + vnoise(q * vec2(23., 13.)) * .35 + vnoise(q * vec2(71., 47.)) * .2) * smoothstep(.62, .92, vnoise(q * vec2(.33, .55) + 17.)); alb = mix(alb, vec3(.40, .375, .36), w * mix(.20, .10, face) * nf);
    }
}
// Buell Hall: old paint over brick (sept 654, 1068). The tint is the colour of the paint itself; of the sheet only the light and dark remain. Where the paint runs over a joint the course shows as a thin shade, where it has gone the pale mortar shows.
void paintedBrick(vec2 q, vec2 id, vec3 mean, vec3 paint, float j, float px, bool north, inout vec3 alb) {
    const vec3 L = vec3(.4, .4, .2); float d = clamp(dot(alb, L) / max(dot(mean, L), 1e-4), .4, 1.6), h = hash12(id + 3.), cl = vnoise(q * vec2(1.3, 2.6) + 3.) * .6 + vnoise(q * vec2(4.1, 6.3)) * .4;
    float bare = max(smoothstep(.56, .70, cl + (north ? .16 : 0.) * smoothstep(50.4, 49.6, vP.z) + .12 * smoothstep(2.6, .3, vP.z - 47.)), .12), seen = smoothstep(.030, .012, px), J = mix(.18, j, seen); bare = mix(.45, bare, seen);      // far off the joints melt into the paint, and only their mean share of the colour stays
    alb = paint * mix(1., mix(d, 1., .7 * j), .55) * mix(vec3(1.), mix(vec3(.90, .95, 1.06), vec3(1.10, 1.03, .92), h), .8 * seen);
    alb = mix(alb, vec3(.27, .165, .145), J * bare * .8) * (1. - .30 * J * (1. - bare));
    if (north) alb *= mix(vec3(1.05, 1.14, 1.06), vec3(1.30, 1.55, 1.55), smoothstep(49.2, 51.4, vP.z + .8 * (cl - .5)));      // the side that never sees the sun kept a paler, more orange coat, most of all upstairs (autumn film 1068)
}
// The schist sheet (rubble in tools/cook_walls.py) is four strips that close on all sides: every row of a wall is shifted by its own amount and strings them together in another order.
vec2 rubblePick(vec2 st) { float r = floor(st.y * 4.); vec2 h = hash22(vec2(r, 7.)); float b = mod(floor(h.y * 4.) + floor(st.x + h.x) * (fract(h.y * 37.) < .5 ? 1. : 3.), 4.); return vec2(h.x, (b - r) * .25); }
vec3 lampTint(float s) { return s < .55 ? vec3(1., .79, .48) : s < .85 ? vec3(1., .89, .66) : vec3(.90, .96, .92); }
vec3 homeLamp(float s) { return s < .60 ? mix(vec3(1., .60, .27), vec3(1., .70, .40), s / .60) : s < .88 ? mix(vec3(1., .78, .52), vec3(1., .88, .70), (s - .60) / .28) : vec3(.90, .97, 1.); }      // bulbs of 2700 K before an eye used to some 4000 K, warm white, a few cold ones
// The same for the evening look (gEve in rooms.glsl): most lamps in homes 2700 to 3000 K, some 3500, few cold; at work 3000 to 4000 K. The rooms with a number get theirs from eveningLamp in src/rooms.cpp, by building
vec3 eveLamp(float s, bool home) { return home ? s < .72 ? mix(vec3(1., .68, .35), vec3(1., .79, .48), s / .72) : s < .95 ? vec3(1., .87, .63) : vec3(.88, .97, 1.04) : s < .5 ? vec3(1., .82, .53) : s < .92 ? vec3(1., .91, .72) : vec3(.95, 1., 1.02); }
vec3 dayTint() { return mix(vec3(.60, .87, 1.22), vec3(.95, 1., 1.05), smoothstep(1.1, 1.6, INTERIOR)); }      // little daylight left: blue hour
// how much of a stripe |x| < w a pixel of width e sees
float cov(float x, float w, float e) { return clamp((w - abs(x)) / e + .5, 0., 1.) * min(1., 2. * w / e); }
bool gHome = false;      // the window belongs to a flat or a student's room: no tubes and no ceiling grid, one small warm lamp
bool gLived = false; float gNoon = 0.;      // the same, and the flats that have a room of their own (src/rooms.cpp) too: pictures 39 to 46 are living rooms, bedroom, kitchen, dining room and study. gNoon: 1 by day, 0 from dusk to dawn
#include "rooms.glsl"
// Lamps of rooms that everybody sees into: by day a share of the level of all rooms, after dark they follow the street's lamps, so that behind wide glass more is seen than a white glow
float afterDark(float day, float night) { return mix(ROOMS * day, LAMPS * night, sat(LAMPS / max(ROOMS, 1e-4) * 3000.)); }      // the change is complete once ROOMS is below .72 of the common gain (.34 at night, daylight.cpp): with more, halls and shops keep part of their day
// A room for a pane that has none of its own (roomOf). o, d, S as in roomPicture. kind 0: an office or a room of a flat, chosen by the seed; rooms that go on along the wall: 1 library, 2 studio, 3 lobby, 4 seminar room, 6 reading room of the great library
// Whoever wants a room only writes down which; roomAsked() then draws it. The code of roomPicture (rooms.glsl) is long and drivers copy it to every place that calls it: with five calls it was a fifth of the program.
vec3 askO, askS, askTint, askLamp; float askPic, askDay; bool asked = false, askHall = false;
void askRoom(vec3 o, vec3 S, float pic, vec3 tint, vec3 lamp, float day) { askO = o; askS = S; askPic = pic; askTint = tint; askLamp = lamp; askDay = day; asked = true; }
vec3 roomAsked(vec3 d, float dist) { if (!asked) return vec3(0.); vec3 c = roomPicture(askO, d, askS, askPic, askTint, askLamp, askDay, dist); if (askHall) { c.b = max(c.b, .66 * min(c.r, c.g)); c = vec3(c.r, min(c.g, .64 * c.r + .36 * c.b), c.b) * .86; } return c; }      // entrance halls are painted cream or a warm grey, never lime (films of Mathematics, Earl, Avery)
void roomBehind(vec3 o, vec3 S, float seed, int kind, vec3 lamp) {
    float r = hash11(seed * 3.7), pic, day = 1.; if (kind == 0) { day = .5 + hash11(seed * 12.3); pic = gHome ? P_LIVING + floor(r * 7.) : S.x > 5. ? floor(r * 4.) : P_CELL + floor(r * 2.); pic += step(.5, hash11(seed * 5.9)) * .5; }
    else { pic = kind == 1 ? P_STACKS : kind == 2 ? P_STUDIO : kind == 3 ? (abs(seed - 6.) < .01 ? P_GOLD : P_STONE) : kind == 4 ? P_SEMINAR : P_GREAT; float w = texelFetch(uMat, ivec2(int(pic), ROOMPICS), 0).w, i = floor(o.x / w); o.x -= i * w; S.x = w; pic += mod(i, 2.) * .5; }      // every other bay is mirrored: their walls and bookcases meet
    if (kind != 0) lamp = mix(vec3(dot(lamp, vec3(.25, .6, .15))), lamp, .3);      // the pictures have the colour of their lamps already
    askRoom(o, S, pic, vec3(1.), lamp, day);
}
#ifdef INST
// A shop behind its glass by day. In photographs of Tom's (2012, 2024) and Famiglia (2012) the middle tone behind the panes is 5 to 7 % of that of the wall beside them: one sees the lamps, the street in the glass and little else; shops full of
// tubes (chemists, grocers, telephones) are lighter. At dusk and after dark nothing is taken away
float shopByDay(float pic) { float day = smoothstep(-.03, .12, uSunDir.z); bool tubes = pic == P_GROCERY || pic == P_DRUGS || pic == P_SALON || pic == P_BANK || pic == P_BOUTIQUE; return mix(1., (tubes ? .22 : .16) * (1. + 1.1 * texelFetch(uMat, ivec2(1001, ROOMPICS), 0).g) /* a stop more to try: switch "shopday" */, day); }
// Shops (src/shops.cpp). what: 0 goods on shelves, 1 food, 2 tables and a bar, 3 empty, 4 a counter under a board of prices, 5 clothes, 6 bank, 7 books, 8 bottles, 9 pharmacy, 10 hardware, 11 flowers. o, d, S as in roomBehind
void shopRoom(vec3 o, vec3 S, float seed, int what, vec3 lamp) {      // pictures by trade; a very wide shop is two behind one front
    float r = hash11(seed * 5.3), n = max(1., floor(S.x / 9.5 + .5)), i = clamp(floor(o.x / S.x * n), 0., n - 1.), pic; S.x /= n; o.x -= i * S.x; if (i > 0.) r = fract(r + .37);
    if (what == 4) pic = r < .75 ? P_QUICK : P_CAFE; else if (what == 2) pic = r < .7 ? P_BISTRO : P_DINER; else pic = what > 11 ? (what == 12 ? P_CAFE : what == 13 ? P_DINER : what == 14 ? P_QUICK : P_SALON) : what == 1 || what == 11 ? P_GROCERY : what == 3 ? P_VESTIBULE : what == 5 ? P_BOUTIQUE : what == 6 ? P_BANK : what == 7 ? P_BOOKS : what == 8 ? P_WINE : what == 0 && r < .35 ? P_GROCERY : P_DRUGS;
    askRoom(o, S, pic + .5 * step(.5, hash11(seed * 9.1)), mix(vec3(1.), vec3(1.12, 1., .84), hash11(seed * 3.9)), lamp, 1.);
}
#endif
vec3 interiorRoom(vec2 p, vec2 size, vec3 d, float seed, float lit, float dist) { roomBehind(vec3(p.x, 0., p.y), vec3(size.x, 4. + 2. * hash11(seed * 7.13 + 1.), size.y), seed, 0, (gHome ? mix(vec3(1., .80, .56), vec3(1., .93, .80), hash11(seed * 13.7)) : lampTint(hash11(seed * 13.7))) * lit); return roomAsked(d, dist); }
// What a pane shows of the room behind it. The seed of a window decides (buildings look for seeds that give what the film shows, so these hashes must stay):
// 2.17: below .55 a blind (a quarter of them all the way down, the others over 6.31), above .9 curtains, between them bare; 1.93: lamps on; 4.7: how bright; 13.7: colour of the lamps; 9.1, 5.9: walls
const float CLOTH = .375;      // what comes back of the daylight from a drawn blind of a flat, through the glass and out again. Set so that white cloth in the shade has about .7 of the pale stone beside it, .55 to .85 from window to window: film feb21 at 1294 s, one blind, .52 to .63 and a little cooler than its wall
// A shade that hangs behind its pane as cloth of its own (bk_shade, src/area_blocks.cpp). The model hangs before the pane, which is not seen through, so what the glass takes from the daylight, twice, is taken here (CLOTH).
// q: metres from its lower left corner, S: its size, along: metres along the wall. part 0: a shade that ends above the lower sash, 1: the upper half of a longer one, 2: its lower half
void drawnShade(vec2 q, vec2 S, float part, float along, float z, float px, inout vec3 alb) {
    float sort = floor(part * .25); part -= sort * 4.;      // 0 cloth on a roller, 1 slats on cords, 2 curtains in folds (area_blocks.cpp)
    vec4 e = clamp(vec4((S.y - q.y) * 2.4, min(q.x, S.x - q.x) * 33., abs(q.y - .034) / max(px, .003), (q.y - .034) / px + .5), 0., 1.); bvec2 has = lessThan(abs(vec2(part) - vec2(.5, 1.)), vec2(.6, .1));      // has: a head of its own; no hem
    alb *= CLOTH * vec3(1., .99, .977) * (1. + .07 * sin(along * 5.3 + z * .4) + .05 * sin(along * 12.1 - z * .3)) * (has.x ? .76 + .24 * e.x : 1.) * (.78 + .22 * e.y) * (has.y ? 1. : (1. - (1. - e.z) * min(.28, .0011 / px)) * (.87 + .13 * e.w));      // slack cloth: slow waves across, nearly the same from top to hem; under the head of the window; beside the frame; the bar in the hem
    if (sort > 1.5) { float a = 6.2832 * (q.x / (S.x / floor(S.x * 9. + 1.5)) + .35 * sin(z * 1.1 + along) * q.x); alb *= mix(.80, .80 + .26 * sin(a) + .07 * sin(a * 2.3 + 1.), clamp(1.6 - px * 26., 0., 1.)); }
    else if (sort > .5) { float y = z / .05, near = clamp(1.7 - px * 45., 0., 1.), f = fract(y), cord = min(abs(q.x - S.x * .2), abs(q.x - S.x * .8)); alb *= mix(.80, (.62 + .42 * f) * (1. - .55 * smoothstep(.14, .02, f)), near); alb *= 1. - .25 * clamp(.5 - (cord - .006) / max(px, .002), 0., 1.) * near; }
}
#include "grime.glsl"
float gDirt = 0.; vec2 gWave = vec2(0);
void shadeGlass(int mat, vec3 N0, vec3 V, float dist, out vec3 alb, out float rough, out vec3 emit, out float ao) {
    vec3 T = normalize(vec3(-N0.y, N0.x, 0.) + vec3(1e-5, 0., 0.)); vec3 d = vec3(-dot(V, T), max(dot(V, N0), .02), -V.z), o, S; vec2 lp, ps; float seed, blindP = .55; int kind = 0; bool big = false; ao = 1.; gEve = LAMPS > 0. ? texelFetch(uMat, ivec2(1001, ROOMPICS), 0).r * sat(LAMPS / max(ROOMS, 1e-4) * 3000.) : 0.; vec2 m = vec2(dot(vP.xy, T.xy), vP.z);
#ifdef INST
    seed = vI.z * 911. + 1.; ps = max(vI.xy * 2., vec2(.1)); lp = vec2(vL.x, vL.z) / ps + .5; big = vI.x * 2.6 > 4.6; float r = hash11(seed * 6.9); S = vec3(big ? vI.x * 2.6 : max(ps.x + .7, 3.2 + 4.8 * r), 3.2 + 3.5 * hash11(seed * 7.13 + 1.), max(3., ps.y + .9)); o = vec3(vL.x + vI.x + mix(.3, S.x - ps.x - .3, hash11(seed * 8.7)), 0., vL.z + vI.y + .6);
    bool mine = abs(mod(vI.w, 256.) - 255.) < .5, home = mine && vI.w < 255.5, common_ = vI.w > .5 && !mine;      // 255: src/rooms.cpp, with the number of the room or, for homes far away, none
    if (common_) { kind = int(mod(vI.w, 256.) + .5) - 1; big = true; S = vec3(600., kind == 2 ? 14. : 8., floor(vI.w / 65536.) * .05); o = vec3(m.x + 300., 0., vL.z + mod(floor(vI.w / 256.), 256.) * .05); }      // panes that look into one common room, see World::commonRoom
#else
    ps = vec2(3.4, 3.9); if (IS(LITROOM)) { ps = vec2(6.6, 3.5); m.y -= 49.75; } vec2 cell = floor(m / ps); lp = m / ps - cell; seed = hash12(cell + floor(N0.xy * 7. + .5)) * 911. + 1.; blindP = .15; o = vec3(lp.x * ps.x, 0., lp.y * ps.y); S = vec3(ps.x, 3.2 + 3.5 * hash11(seed * 7.13 + 1.), ps.y);
    if (IS(LITROOM) && vP.z < 57.) { kind = abs(N0.x) > .7 && vP.y < -43.4 ? 3 : 1; S.x = 600.; S.y = kind == 1 ? 7.5 : 6.; o.x = m.x + 300.; }      // Law School: library on the garden, lobby on the plaza
    if (abs(vP.z - 52.) < 2.2 && vP.x > 155. && vP.x < 235. && vP.y < -14.) blindP = 0.;       // and no shades in its storey of glass (1080)
#endif
    if (IS(LITROOM) || IS(CURTAIN)) blindP = 0.; else if (big) blindP = .22;   // shopfronts and studio glass are rarely covered
    float lf = uHour.w > .5 && LAMPS > 0. && vP.y < -205. && vP.y > -225. && abs(vP.x) < 41. ? (LOOK_EYE > 0 ? mix(LITFRAC, .92, sat(LAMPS * 1400.)) : .92) : LITFRAC;      // Butler Library is open all night; at dusk its windows light up one after the other
    float glare = ROOMS, lit = step(1. - lf * mix(.5, 1., smoothstep(.42, .6, lf)), hash11(seed * 1.93)) * (.5 + .8 * hash11(seed * 4.7)) * glare * (lf > .919 ? 2.4 : 1.); if (IS(LITROOM)) lit = kind == 0 ? (.8 + 1.0 * hash11(seed * 4.7)) * glare : kind == 1 ? (abs(N0.x) > .7 ? .10 : .38) * glare : .8 * glare;
    float rs = IS(LITROOM) && kind > 0 ? 3. + float(kind) : seed;
#ifdef INST
    float own = vI.w > 254.5 && !common_ ? floor(vI.w / 256.) : 0.; gHome = home && !big; if (gHome) { float h = hash11(seed * 7.3); lit *= step(.45, hash11(seed * 5.1)) * (.22 + 1.05 * h * h); }      // a lamp at the bed or on a desk in most rooms, the ceiling light in some
    if (common_) { rs = floor(vI.w / 65536.) + float(kind) * 7. + floor(vP.z / 40.); lit = afterDark(.95, 500.); }
#endif
    if (IS(CURTAIN)) lit *= .35; vec3 lamp = (kind == 4 ? vec3(1.05, .98, .66) : kind == 2 ? vec3(1.75, 1.36, .82) : kind == 1 ? vec3(1., .85, .52) : kind == 3 ? vec3(1.15, .80, .46) : gEve > 0. ? mix(gHome ? homeLamp(hash11(rs * 13.7)) : lampTint(hash11(rs * 13.7)), eveLamp(hash11(rs * 13.7), gHome), gEve) : gHome ? homeLamp(hash11(rs * 13.7)) : lampTint(hash11(rs * 13.7))) * lit; bool room = true;
#ifdef INST
    vec3 ro, rS, rt, rl; float rp, rd; if (own > 0.) { if (roomOf(own, N0, vP, ro, rS, rp, rt, rl, rd)) lamp = rl * (rd > 2. ? afterDark(mix(1.3, .2, SUNNY), 1663.) * eyeKeeps() / min(1., 2.7 * eyeKeeps()) : ROOMS); else own = 0.; } bool hall = own > 0. && rd > 2.; if (hall) { rd = (rd - 4.) * .42; big = false; } float coatE = hall ? 0. : vE.w;      // hall: behind a door
    gNoon = smoothstep(-.03, .12, uSunDir.z); gLived = gHome || own > 0. && !hall && rp > 38.9 && rp < 46.9; if (gLived) lamp = mix(lamp, vec3(dot(lamp, vec3(.2126, .7152, .0722))), .45 * gNoon);      // by day the light of the window is stronger in a room than its lamp, and takes most of the orange out of it; dusk and night keep theirs
#endif
#ifdef INST
    int coat = int(coatE * 255. + .5); bool dim = coat == 16 || coat == 17 || coat == 18 || coat == 24 || coat == 25 || coat == 26 || (coatE > .2 && coatE < .3 && coat != 62), night = own > 0. && uHour.w > .5 && LAMPS > 0., stair = gEve > .5 && own > 0. && rp > 48.9 && rp < 49.9; if (night) dim = !hall && !stair /* one column of lamps from the cellar to the roof */ && gByHour < .5 && lf < .919 && hash11(own * 3.17 + 5.3) > LITFRAC * 1.6; /* after dark nobody is in some of the furnished rooms either: about seven in ten burn on a term evening, one in four in the winter recess (tour 2310) */ if (dim) lamp = vec3(0); if (coat == 62 && !night) lamp *= .30;      /* dark as the films show them by day; after dark their lamps burn like any other */
    room = coat != 12 && coat != 14 && coat != 15 && coat != 22 && coat != 21 && coat != 23 && coat != 27 && (coatE < .1 || coatE > .2 && coatE < .3 || dim);      // 22, 16, 19: the coated glass of the Northwest Corner Building, before a plain colour (shade, ceiling), an unlit room, any room; 21: cloth or enamel hung behind a sheet of clear glass; 14, 17: the same as 22 and 16, bluer; 12: a blind of the vertex own colour, 13: green tinted glass (Schapiro); 25, 23: a dark room, a drawn blind behind old greenish panes (Pulitzer, Furnald), 24: strong blue-green mirror (the link between them), 26, 27: teal mirror between the fins of the Law School, before a room or a plain colour
#endif
    vec3 c = vec3(0);
#ifdef INST
    bool shop = common_ && kind == 5; if (shop) { vec4 q = floor(vIC * 255. + .5); int what = int(mod(q.b, 16.)); S = vec3((q.r + q.g) * .08, q.a * .1, 3.5); o = vec3(vL.x + q.r * .08, 0., vL.z + mod(floor(vI.w / 256.), 256.) * .05); shopRoom(o, S, vI.z, what, (what == 2 || what == 13 ? vec3(1., .86, .68) : mix(vec3(1., .97, .92), vec3(1., .91, .78), hash11(vI.z * 7.7))) * floor(q.b / 16.) * afterDark(.15, 166.));
        if (coat == 40) {      // floor, walls and furniture of the shop's first two metres (src/kit_p1_inside.h): they glow by the law of the picture behind them (roomPicture)
            vec2 lv = roomLevel(); vec4 f = texelFetch(uMat, ivec2(int(askPic), ROOMPICS), 0); vec3 a = vC.rgb * vC.rgb; float e = 1. / max(dist * .0016 / max(abs(dot(N0, normalize(vP - uCam.xyz))), .08), .0012), pic = floor(askPic);
            if (N0.z > .9 && vL.z < .01) { if (pic == P_DINER) { vec2 i = floor(vP.xy / .305); a *= mod(i.x + i.y, 2.) > .5 ? 1.75 : .22; } else if (pic == P_BISTRO || pic == P_CAFE || pic == P_BOUTIQUE || pic == P_BOOKS || pic == P_WINE) { float i = floor(vP.x / .13); a *= .82 + .36 * hash12(vec2(i, floor(vP.y / 1.4 + hash11(i) * 5.))); a *= 1. - .35 * cov(fract(vP.x / .13) * .13 - .065 - .063, .002, 1. / e); } else { vec2 i = abs(fract(vP.xy / .6) - .5) * .6; a *= (.92 + .16 * hash12(floor(vP.xy / .6))) * (1. - .30 * cov(.3 - max(i.x, i.y), .003, 1. / e)); } }
            float whole = step(254.5, mod(floor(vI.w / 256.), 256.)), in_ = mix(max(mod(floor(vI.w / 256.), 256.) - 1., 0.) * .1, max(vL.y, 0.), whole), deep = sat(in_ / 2.2), code = floor(vE.x * 255. + .5); a *= .93 + .14 * vnoise(vP.xy * 3.1 + vP.z * 2.7); if (abs(N0.z) < .1 && (code == 1. || code == 128.)) { vec2 q = vec2(vP.x * abs(N0.y) + vP.y * abs(N0.x), vL.z); a *= mix(1., .80, deep) * (.94 + .12 * vnoise(q * 2.3 + pic)); a *= mix(vec3(1.), vec3(.74, .70, .66), step(q.y, .92) * step(.12, q.y)); a *= 1. - .45 * cov(q.y - .92, .016, 1. / e); }      /* side walls: darker away from the glass, a painted dado under a rail */
            if (abs(N0.z) < .1 && (code == 1. || code == 128.) && vL.z > .115) {      // every shopkeeper has painted for himself; one in six left the bricks bare
                float h1 = hash11(vI.z * 23.7), h2 = hash11(vI.z * 41.3); vec3 w = h1 < .30 ? vec3(1.) : h1 < .46 ? vec3(1.25, 1.22, 1.14) : h1 < .60 ? vec3(.62, .80, .70) : h1 < .72 ? vec3(.58, .74, .94) : h1 < .84 ? vec3(1.10, .74, .60) : vec3(.90, .60, .50); float g = dot(a, vec3(.33)); a = min(mix(a, vec3(g), h1 < .30 ? 0. : .70) * w, vec3(.62));
                if (h1 >= .84 && pic != P_BANK && pic != P_DRUGS) { vec2 q = vec2(vP.x * abs(N0.y) + vP.y * abs(N0.x), vL.z) / vec2(.205, .068), i = floor(vec2(q.x + .5 * mod(floor(q.y), 2.), q.y)), f = abs(fract(vec2(q.x + .5 * mod(floor(q.y), 2.), q.y)) - .5); float px2 = 1. / e, m = max(cov(.5 - f.x, .028, px2 / .205), cov(.5 - f.y, .075, px2 / .068)); a = mix(a * (.84 + .30 * hash12(i + 3.)), vec3(g) * 1.10, m * .8); } else a *= mix(1., .90 + .16 * h2, .8); }
            if (code == 3.) { vec2 g = abs(N0.z) > .6 ? vP.yx : vec2(vP.z, vP.x + vP.y); a *= .80 + .26 * vnoise(vec2(g.x * 90., g.y * 3.1)) * sat(e / 120.) + .13 * (1. - sat(e / 120.)) + .16 * vnoise(vec2(g.x * 13., g.y * .9)); }      // grain of wood
            if (N0.z > .9 && vL.z < .01) a = mix(a, vec3(.20), .55 * pow(1. - min(abs(normalize(vP - uCam.xyz).z), 1.), 5.));      // a mopped floor shines towards the lamps at the back
            if (code == 5. && e > 130.) {      // print on packets: a field of colour, a name, lines too small to read
                vec2 g = vec2(vL.x + vL.y, vL.z), c = floor(g / vec2(.062, .11)); float h = hash12(c + 7.), k = sat((e - 130.) / 260.), ln = step(.5, fract(g.y / .0085)) * step(.32, hash12(vec2(floor(g.x / .0055), floor(g.y / .0085)))) * step(fract(g.y / .11), .42); vec3 w = mix(a, vec3(.62), .7 * step(.55, h)); a = mix(a, w, k * step(.46, fract(g.y / .11 + h)) * .8); a *= 1. - .45 * k * ln; a *= .82 + .36 * vnoise(g * 70. + h * 9.); }
            if (code == 2. || code == 4.) a *= mix(1., code == 2. ? 9. : 2.6, sat(dot(askLamp, vec3(4.))));
            float pool = 1.; if (whole > .5 && abs(vI.y) > .5) {      // the light of the lamps that hang in rows, 2.26 m behind each other: pools on the floor, scallops on the walls, the ceiling over shades dark
                bool cord = pic == P_BISTRO || pic == P_CAFE || pic == P_WINE || pic == P_BOOKS || pic == P_QUICK; float sx = abs(vI.y), dx = abs(fract(vL.x / sx + (vI.y > 0. ? .5 : 0.)) - .5) * sx, dy = abs(fract((vL.y - .17) / 2.26) - .5) * 2.26, r2 = dx * dx + dy * dy, up = vL.z - 1.75;
                if (N0.z > .7) pool = cord ? .62 + .80 * exp(-r2 * .95) : .84 + .30 * exp(-dy * dy * .8); else if (N0.z < -.7) pool = cord ? .42 + .22 * exp(-r2 * 3.) : .80 + .55 * exp(-dy * dy * 5.) * smoothstep(1.3, .6, dx); else { float ds = code == 1. ? dy : dx; pool = cord ? .52 + .85 * exp(-ds * ds * 1.3) * exp(-up * up * (up > 0. ? 1.6 : .35)) : .86 + .26 * exp(-ds * ds * .7) * smoothstep(3.6, 2.2, vL.z); } }
            pool *= 1. + 1.2 * sat((pool - 1.) * 2.5) * gNoon;      /* by day goods, walls and ceiling right beside a lamp still show its light, the rest of the shop lies dark */ emit = a * askTint * (askLamp * pool * (min(1., 2.7 * eyeKeeps()) * f.y * lv.x * .0195) + dayTint() * (f.z * INTERIOR * lv.y * .036 * 1.25 * exp(-in_ * .15))) * (code == 2. ? 1. : code == 4. ? mix(shopByDay(pic), 1., .35) : shopByDay(pic)); alb = vec3(0.); rough = .7; return; } if (coat == 41) { emit = roomAsked(d, dist) * shopByDay(floor(askPic)); alb = vec3(0.); rough = .7; return; } }      // the instance colour says how far the side walls are, what is sold and how bright the lamps burn
    else
#endif
#ifdef INST
    if (room && own > 0.) { askRoom(ro, rS, rp, rt, lamp, rd); askHall = hall; } else
#endif
    if (room) roomBehind(o, S, rs, kind, lamp);
#ifdef INST
    int great = coatE > .7 ? 0 : coatE > .5 ? 1 : 2; if (coatE > .3) {      // 0: reading room, 1: dim panelled lobby, 2: the same, brightly lit
        float dl = sat((.0134 - SWITCH) * 2500.); vec3 hl = great == 1 ? vec3(.12, .10, .09) : great == 2 ? vec3(1.9, 1.5, .9) : mix(vec3(1.5, 1.1, .8), vec3(.9), dl); hl *= ROOMS;
        if (great == 0) roomBehind(vec3(m.x + 300., 0., vL.z + vI.y + .9), vec3(600., 11., max(2. * vI.y, 3.5) + 1.9), seed, 6, hl); else askRoom(vec3(vL.x + 4.8, 0., vL.z + vI.y + .9), vec3(9.6, 7., 5.2), great == 1 ? P_LOUNGE : P_STONE, vec3(1.), hl, 1.); }
#endif
    c = roomAsked(d, dist);
#ifdef INST
    if (shop) c *= shopByDay(floor(askPic));
#endif
#ifdef INST
    vec3 greatRoom = c;
#endif
    float b = hash11(seed * 2.17), px = dist * 1.1 / PIXH; vec3 sky = INTERIOR * dayTint(), byDay = vec3(0);
#ifdef INST
    if (dim || shop || hall || stair) b = .8;      // and bare
#endif
    // after dark (nightrooms): a hot place on blind and curtain where the lamp stands behind them, cloth of every thickness, things on the sill, and in homes curtains drawn, window by window as the evening falls
    vec2 hot = vec2(.25 + .5 * hash11(seed * 7.9), .30 + .45 * hash11(seed * 10.3)); float veil = 1.; bool drawn = false;
    if (gEve > 0.) { vec2 r = (lp - hot) * ps / vec2(.62, .74); veil = mix(1., (.30 + 1.5 * exp(-dot(r, r))) * (.45 + .75 * hash11(seed * 14.9)), gEve); drawn = gLived && kind == 0 && b > .74 && b <= .9 && gEve > .15 + .8 * hash11(seed * 6.7);
#ifdef INST
        if (own > 0. && !dim && !hall && !stair && !big && px < .05 && hash11(seed * 15.1) < .42 && ro.z - lp.y * ps.y < 1.2) {      // a plant, or books and boxes: dark before the lit room
            vec2 q = (lp + clamp(d.xz / d.y, vec2(-2.), vec2(2.)) * .12 / ps) * ps; float k = hash11(seed * 15.1) / .42, w = .09 + .17 * hash11(seed * 16.3), x = q.x - mix(w, ps.x - w, hash11(seed * 17.7)), H = k < .45 ? .34 * (1. - x * x / (w * w) * .8) * (.35 + .9 * vnoise(vec2(q.x * 23. + seed, q.y * 19.))) : (.10 + .17 * hash12(vec2(floor(q.x / .052), seed))) * step(.12, hash12(vec2(floor(q.x / .052), seed + 3.))); c *= 1. - .88 * gEve * sat((H - q.y) / px + .5) * sat((w - abs(x)) / px + .5); }
#endif
    }
    if (vP.y > 60. && vP.y < 130. && abs(vP.x) < (vP.y > 118. ? 47. : 33.5)) blindP = .05;      // Uris Hall: bare dark glass (September film, 1246); its long wings have shades (tour 470, 728)
    if (b < blindP) {                                                     // a blind hangs a hand behind the glass: slats, or a roller shade with a bar in its hem; seldom quite level
        vec2 lp0 = lp, ps0 = ps; float cover = b < blindP * .25 ? 1. : .48 + 2.5 * pow(abs(hash11(seed * 6.31) - .5), 3.) * sign(hash11(seed * 6.31) - .5), r7 = hash11(seed * 3.3), r8 = hash11(seed * 8.3); if (b < blindP * .25 && r8 < .75) cover = (r7 < .5 ? .985 : .94) - .16 * hash11(seed * 6.31);      // seldom pulled quite down to the sill
        if (ps.x > 1.75 && ps.y > 2.6) { cover = clamp(cover - (hash12(vec2(seed, step(.5, lp.x))) - .35) * .5, .12, 1.); lp.x = fract(lp.x * 2.); ps.x *= .5; }      // a broad window has two shades, each hung as somebody left it
        vec2 q = lp + clamp(d.xz / d.y, vec2(-2.), vec2(2.)) * .05 / ps; float z = (q.y - (1. - cover) + (q.x - .5) * .05 * (r7 - .5)) * ps.y, in_ = cover > .99 ? 1. : sat(z / px + .5); in_ *= sat((ps.x * .5 - .022 - abs(q.x - .5) * ps.x) / px + .5);      // a shade is a little narrower than its window
        if (in_ > 0.) { vec3 bc = mix(vec3(.34, .42, .42), vec3(.52, .66, .68), smoothstep(.1, .6, r8)); if (r7 >= .5) bc = mix(vec3(.31, .42, .37), vec3(.47, .63, .60), smoothstep(.1, .7, r8)); if (r7 >= .5 && r8 < .16) bc = vec3(.15, .23, .18);      /* roller shades of greenish cloth (tour 1206) */ if (r7 >= .5 && r8 > .92) bc = vec3(.10, .36, .34);
#ifdef INST
            if (coat == 20) bc = mix(vec3(.40, .42, .39), vec3(.62, .62, .58), r8);      // white cloth, East Campus
#endif
            { float r9 = hash11(seed * 9.7), l = dot(bc, vec3(.2126, .7152, .0722)); vec3 cream = vec3(1.10, 1., .80) * l, gray = vec3(l); bc = mix(bc, r9 < .4 ? cream : gray, r9 < .4 ? .55 + r9 : r9 < .75 ? .55 : .25) * (.85 + .3 * hash11(seed * 5.9)); }      // cloth of many years: few of them alike, most nearly grey
            if (gLived) bc = mix(bc, dot(bc, vec3(.2126, .7152, .0722)) * vec3(1., 1., .97), .6 * gNoon);
            bc = mix(bc, dot(bc, vec3(.2126, .7152, .0722)) * vec3(1.07, 1., .86), .85 * smoothstep(.01, .09, LAMPS));      // after dark no shade shows green or blue, lit or not (evenings of 3 to 5 December 2026)
            float sh = .80 + .20 * smoothstep(0., .5, (1. - q.y) * ps.y), open = 0.;
            if (r7 < .5) { float y = z / .05, near = sat(1.5 - px * 45.); vec2 h1 = hash22(vec2(seed, 3.7)), h2 = hash22(vec2(seed, 8.1)); if (h1.x < .45) { vec2 g = vec2((q.x - .15 - .7 * h2.x) * ps.x / .16, (q.y - .25 - .45 * h2.y) * ps.y / .12); y += sin(g.y * 1.4) * 1.5 * exp(-dot(g, g)); }      // pushed apart where somebody looks out
                float f = fract(y), s1 = hash12(vec2(floor(y), seed)); if (s1 > .955) { float a = (q.x - .5) * ps.x * (s1 > .98 ? 9. : -9.); f = fract(f + clamp(a, -.55, .55)); } if (s1 < .03) f = .42 * f; if (s1 < .008) near *= .3;      // single slats that have slipped out of a cord at one end, or lie flat
                sh *= mix(.86, .62 + .46 * f, near); open = .8 * near * cov(f - .03, .05 + .12 * step(.3, r7), px / .05); sh *= 1. - .3 * cov(abs(q.x - .5) * ps.x - ps.x * .32, .012, px); }
            else { sh *= mix(1., .90 + .20 * vnoise(vec2(q.x * ps.x * 3. + seed, q.y * .7)), gLived ? 1.1 : .5); sh *= 1. - .30 * cov(z - .02, .014, px) * step(cover, .99); }
            float day = (r7 < .5 ? .32 : .20) * (gLived ? CLOTH * 1.12 : 1.); vec3 bl = bc * sh * (sky * day + lamp * veil * (gLived ? mix(.030, .006, gNoon) : .030));      /* homes: white cloth a little darker than the limestone beside it, see drawnShade, and at noon a lamp behind it hardly shows; the campus was held against the films */ c = mix(mix(c, min(c, bl * 1.6), in_), bl, in_ * (1. - open)); in_ *= 1. - open;      /* no lamp glares between the slats */ byDay = bc * sh * sky * (day * in_); }
        { float r2 = hash11(seed * 2.9), hem = (1. - cover) * ps.y, y = q.y * ps.y, x = q.x * ps.x, cz = r7 < .5 ? ps.y * (.30 + .35 * hash11(seed * 4.3)) : hem - .09, cx = r7 < .5 ? (r2 < .5 ? .045 : ps.x - .045) + .006 * sin(y * 2.1 + r2 * 9.) : ps.x * .5; bool shown = r7 < .5 || cover < .93; if (shown && y > 0.) {
            float w = cov(x - cx, .0017, px) * step(cz, y) * (r7 < .5 ? 1. : step(y, hem)); w = max(w, r7 < .5 ? cov(x - cx, .007, px) * cov(y - cz, .016, px) : cov(length(vec2(x - cx, y - cz + .012)) - .012, .002, px)); vec3 cc = vec3(.62, .60, .54) * sky * .30; c = mix(c, cc, .85 * w); byDay = mix(byDay, cc, .85 * w); } }      // the cord with its wooden knob, or the ring on the hem of a roller shade
        lp = lp0; ps = ps0;
    } else if ((b > .9 || drawn) && kind == 0 && !IS(LITROOM)) {                   // curtains, drawn to the sides
        float x = (abs(lp.x - .5) - .5) * -ps.x, w = ps.x * (.12 + .16 * hash11(seed * 4.1 + step(.5, lp.x)) + (drawn ? .22 * hash11(seed * 4.9) : 0.)) * (1. - .25 * sin(lp.y * 2.6)), in_ = sat((w - x) / px + .5); if (hash11(seed * 3.9) < .5) { float g = sin(lp.x * ps.x * 34. + 1.7 * sin(lp.x * ps.x * 9. + seed) + .6 * sin(lp.y * 2.3)), n = sat(1.5 - px * 24.); c = mix(c, vec3(.60, .59, .55) * (.80 + .20 * g * n) * (sky * .13 + lamp * veil * .022), (.70 + .10 * g * n) * smoothstep(.0, .02, lp.y)); }      /* half of them with a net behind the glass */ float u = x / max(w, .05) * 9. + sin(lp.y * 5. + seed) * .35, near = sat(1.4 - px * 14.); { float hk = hash11(seed * 7.7 + step(.5, lp.x)), slip = hk < .3 ? .07 * exp(-pow(u - 2. - 18. * hk, 2.) * .35) : 0.; in_ *= sat((lp.y * ps.y - .02 - .10 * hk - .010 * sin(u * 1.6)) / px + .5) * sat(((1. - lp.y) * ps.y - .015 - slip) / px + .5); }      /* a hem above the sill that is never quite level; here and there a hook has slipped off the rail */ c = mix(c, mix(vec3(.50, .43, .35), vec3(.34, .30, .30), hash11(seed * 8.3)) * mix(.75, .52 + .5 * pow(.5 + .5 * sin(u * 3.1), .7), near) * (sky * .10 + lamp * veil * .024), in_);
    }
    if (IS(LITROOM) && kind == 3 && vP.y < -67.9 && vP.z > 50.) c = vec3(.74, .73, .60) * (lamp * (LAMPS > 0. ? .032 : .085) * (.30 + .45 * vnoise(vec2(m.x * .5, vP.z * .9)) + .22 * lp.y + 1.3 * exp(-(vP.y + 72.6) * (vP.y + 72.6) * 1.1 - (vP.z - 52.6) * (vP.z - 52.6) * 5.)) + sky * .08);      // Law School, right of the entrance: a bare wall close behind the glass with a lamp above it (1052)
    vec3 pass = vec3(.86);
#ifdef INST
    if (coatE > .108 && coatE < .2) { float r9 = hash11(seed * 9.7); byDay = c = mix(vec3(.41, .497, .52), r9 < .5 ? vec3(.52, .48, .39) : vec3(.48), .35 + .5 * r9) * (.85 + .3 * hash11(seed * 5.9)) * INTERIOR * .30; }      // sash with its shade drawn
    bool cloth = coat == 12 && min(vC.r, min(vC.g, vC.b)) > .99; if (coat == 12) { vec3 sh = cloth ? vIC.rgb : vC.rgb; byDay = c = sh * sh * INTERIOR * (cloth ? .13 : .40); }      // white: the shades of McKim's halls, whose colour comes with each window; an opaque cloth a hand behind the pane sees little of the sky (September film, 1360 to 1448)
    if (coat == 13 || coat == 20) { vec3 t = coat == 13 ? vec3(.42, .80, .74) : vec3(.66, .86, .78); pass *= mix(sqrt(t), t, gNoon); }      // green glass: daylight goes in and out through it, the light of a lamp within only out
    if (coat == 14 || coat == 27 || coat == 15 || coat == 22 || coat == 23) c = vIC.rgb * vIC.rgb * INTERIOR * (coat == 15 && hash11(seed * 5.3) < .6 ? .62 + .20 * sin(vP.z * 157.) * smoothstep(40., 8., dist) : .75);
    if (coat == 15) byDay = c;      // Low's own shades take the place of the two drawn above, whose gap else stood as a line down the middle of a broad window
    if (night && (coat == 12 || coat == 23 || coatE > .108 && coatE < .2)) c += c / max(INTERIOR * (cloth ? .10 : .30), 1e-4) * lamp * .026;      // a drawn shade before a lit room
    if (coat == 12 || coat == 23 || coatE > .108 && coatE < .2) c = mix(c, dot(c, vec3(.2126, .7152, .0722)) * vec3(1.07, 1., .86), .85 * smoothstep(.01, .09, LAMPS));
    if (coat == 22 && vP.x < -170. && vP.y < 160.) {      // roller shades of Barnard's buildings: cloth a hand behind the glass, narrower than its light, with a bar in the hem
        vec2 q = lp * ps + d.xz / d.y * .06; float e = min(q.x, ps.x - q.x), in_ = sat((e - .014) / px + .5) * sat(q.y / px + .5), near = sat(1.6 - px * 500.); c *= .90 + .16 * vnoise(vec2(q.x * 3.1 + seed, q.y * .35)) - .10 * smoothstep(.25, 0., ps.y - q.y); c *= 1. + near * (.10 * (vnoise(q * vec2(900., 240.)) + vnoise(q * vec2(240., 900.)) - 1.));
        c *= 1. - .30 * cov(q.y - .034, .003, px) - .14 * sat((.034 - q.y) / px + .5); c = mix(sky * vec3(.020, .024, .024), c, in_);
    }
    if (coat == 21) c = vIC.rgb * vIC.rgb * (sky * .05 + (vIC.g > vIC.b + .008 ? 0. : dot(lamp, vec3(.3, .5, .2)) * .011) * vec3(1.10, .98, .74));      // by day the light that falls through the glass shows it (light.frag); after dark a lit room glows through a shade, not through the enamelled band under the floor
    float butler = uHour.w > .5 ? sat(LAMPS * 40.) : 1. - sat((.0134 - SWITCH) * 3000.), rests = sat(SWITCH - 1.);      // 0 by day, 1 after dark; rests: Butler 301 is shut, in the winter recess from midnight to eight (inside::rests in src/burning.inl)
    if (coatE > .3) { byDay = vec3(0); c = greatRoom; if (great == 0) { float shine = smoothstep(.05, .20, max(c.r, c.g) / max(ROOMS, 1e-6)); c = mix(mix(c * vec3(.56, .49, .53), ROOMS * vec3(.075, .042, .011), shine), c, butler) * mix(1., .03 * (1. - shine), rests); if (great == 0) c *= mix(vec3(1.), vec3(1.16, .97, .74), butler); /* the leaded panes glow orange beside the stone (3 December 2026, 18:06) */ } }      // by day the great rooms lie dark behind their panes (sept 36, 1858)
    if (rests < .5 && vP.y < -211. && vP.y > -212. && vP.z > 48.8 && vP.z < 50.2 && abs(vP.x) < 27.) {      // the small square windows under Butler's great ones: a row of desk lamps stands 3 m behind them, 1.9 m apart, their shades at 49.26 m (eleven of them in five films agree within a hand); by day a few burn, seen as they are passed, after dark most
        vec2 q = vP.xz - V.xz * (3. / max(V.y, .05)); float k = floor(q.x / 1.9 + .5), h = hash11(k * 7.7 + 2.), on = k == 4. || k == 7. || k == 8. || k == -7. ? 1. : k == 6. || k == 9. ? .35 : step(h, .55 * butler); q -= vec2(k * 1.9, 49.26); float up = sat(q.y / .20 + .5), e = max(abs(q.x) - mix(.20, .11, up), abs(q.y) - .10);
        c += (vec3(1.2, .30, .14) * mix(ROOMS * .0006, LAMPS * 3., butler) * step(-15., q.x + k * 1.9) + mix(vec3(1., .40, .06), vec3(1., .66, .10), hash11(k * 3.1)) * on * mix(ROOMS * .07, LAMPS * 40., butler) * (sat(.5 - e / max(px * 1.5, .012)) * (1.15 - .5 * up) + .05 * exp(-6. * max(e, 0.)))); }
    if (coat == 64 && night && vP.z > 60.) {      // the ring under St Paul's dome: amber glass with blue and lavender pieces round a medallion, and little light behind it (photograph of 29 September, 18:52; the pattern is invented)
        vec2 q = vL.xz / vI.xy, g = vL.xz / vec2(.145, .19); g.x += .5 * mod(floor(g.y), 2.); vec2 id = floor(g) + seed, f = abs(fract(g) - .5); float near = clamp(1.6 - px * 14., 0., 1.), h = hash12(id), h2 = hash12(id * 1.7 + 9.), r = length(vec2(q.x, (q.y - .2) * vI.y / vI.x)), edge = max(abs(q.x), abs(q.y));
        vec3 a = h < .62 ? mix(vec3(1., .56, .19), vec3(1., .74, .36), h2) : h < .86 ? vec3(.46, .52, .92) : vec3(.62, .20, .09); a = mix(vec3(.84, .54, .32), a, .35 + .65 * near); a = mix(a, vec3(1., .66, .27), .8 * step(.76, edge)); a = mix(a, vec3(.40, .47, .86), .8 * smoothstep(.56, .48, r)); a = mix(a, vec3(1., .60, .22), .8 * smoothstep(.24, .16, r));
        c = a * ROOMS * mix(.014, .0035, smoothstep(.03, .15, LAMPS)) * (.7 + .5 * vnoise(vL.xz * 2.3 + seed)) * (1. - .8 * near * max(smoothstep(.42, .48, f.x), smoothstep(.43, .48, f.y))) * (1. - .7 * near * smoothstep(.05, .02, abs(r - .52)));
    }
    if (big) pass = vec3(.80, .79, .73);
    if (coat == 62) pass = vec3(.56, .64, .64);
    if (coat == 16 || coat == 19) pass = vec3(.64, .78, .73);
    if (coat == 24 || coat == 26) pass = coat == 26 ? vec3(.06, .085, .085) : vec3(.42, .62, .68); if (coat == 27) pass = vec3(.12, .17, .175);
#endif
    if (IS(CURTAIN)) pass = vec3(.40, .70, .82); if (IS(LITROOM)) pass = kind == 3 ? vec3(.36, .47, .44) : vec3(.84, .80, .72);      // thick panes are green
    alb = IS(CURTAIN) ? vec3(.100, .200, .260) : vec3(.070); rough = .02 + .04 * sat(dot(byDay, vec3(1)) / max(dot(c, vec3(1)), 1e-4));      // carries to light.frag how much of the picture is cloth in daylight
    // used as the mirror colour at right angles: a pane reflects from both faces
    float F = .070 + .930 * pow(1. - sat(dot(N0, V)), 3.6); emit = c * (1. - F) * pass;
#ifdef INST
    if (coatE > .3) alb = coatE > .7 ? vec3(.0062, .0050, .0032) : vec3(.034, .037, .036);      // old panes deep in the stone under a colonnade: they hold little of the sky (Butler)
    if (vP.y < -211. && vP.y > -212. && vP.z > 48.8 && vP.z < 50.2 && abs(vP.x) < 27.) alb = vec3(.0110, .0098, .0090);      // the small openings below them too: dull and dark in every film, not bright squares of sky (kid 2202, tour 102)
    { float D = .13 * min(ps.x, ps.y); vec2 w = lp * ps, j = w + D * d.xz / d.y; ao = 1. - sat(max(max(-j.x, j.x - ps.x), j.y - ps.y) / max(px * 2., .02) + .5); }      // seen at a slant a pane set back in the wall mirrors its own jamb and lintel (mirror.frag)
    if (coat == 62) alb = vec3(.100, .145, .180);      // Pupin
    if (coat == 13) alb = vec3(.070, .116, .113); if (coat == 26 || coat == 27) { alb = coat == 26 ? vec3(.017, .027, .018) : vec3(.019, .030, .021); ao = 1.; } if (coat == 20) alb = vec3(.078, .118, .112); if (coat > 22 && coat < 26) { alb = coat == 24 ? vec3(.128, .156, .168) : vec3(.066, .096, .100); ao = 1.; } if (coat > 13 && coat < 20 || coat == 22) { alb = coat == 15 || coat == 18 ? vec3(.040, .043, .044) : vec3(.030, .055, .066); if (coat == 22 || coat == 16 || coat == 19) alb = vec3(.044, .082, .080); if (coat != 15 && coat != 18) ao = 1.; } if (coat == 21) { alb = vIC.rgb * vIC.rgb; rough = .6; ao = 1.; }       // 15, 18: clear old panes (Low Library)
    if (coat == 14 && vIC.r < .1) alb = vec3(.0125, .0155, .0165);      // the panes of Philosophy's porch, deep under their arch: nearly black (kid 1740 to 1756)
    if (coat == 14 && vP.y < -205. && vP.y > -215. && abs(vP.x) < 3.) alb = vec3(.020, .026, .028);      // over Butler's door, dark behind its scales (sept 262)
    if (UPTO(70.) && coat != 21) {
        vec2 S = ps, p = lp * ps, rim = vec2(.055); float id = seed; bool out_ = p.y > ps.y || p.x < 0. || p.x > ps.x; if (abs(vC.b * 255. - 77.) < .5) { vec2 n = max(floor(vC.rg * 255. + .5), 1.), s = ps / n; if (n.y == 2.) s.x = ps.x; vec2 c = step(vec2(.34), s), k = floor(p / s); if (c.x > 0.) { p.x -= k.x * s.x; S.x = s.x; id += k.x * 7.3; rim.x = .03; } if (c.y > 0.) { p.y -= k.y * s.y; S.y = s.y; id += k.y * 3.7; rim.y = .03; } }
        vec2 gu = (vP.xy + N0.xy * .7 - uGzR.xy) * uGzR.zw; float low = 9., px = dist * 1.1 / PIXH / max(dot(V, N0), .15); if (UPTO(14.) && min(gu.x, gu.y) > 0. && max(gu.x, gu.y) < 1.) low = vP.z - p.y - textureLod(uGz, gu, 0.).r;
        bool plain = coat > 11 && coat < 28 && coat != 15 && coat != 18 && coat != 23 && coat != 25 || big; if (out_) S = vec2(0.); gGrubby = vec2(smoothstep(68., 46., dist) * (hall ? .12 : vP.x > 148. && vP.x < 192. && vP.y > -90. && vP.y < -24. ? .22 /* the Law School is washed every year (15 May 2026) */ : 1.), seed); gDirt = grime(p, S, rim.x, low, id, hall ? .26 : plain ? .55 : 1., px); gDirt = 1. - pow(1. - gDirt, 1. / max(dot(V, N0), .3)); if (UPTO(30.)) gWave = waves(p * .5, hash11(seed * 3.7), plain || low < 1.7 ? .05 : hash11(seed * 5.7) < .35 ? .10 : .28, px * .5); if (S.y > 0. && !big) gWave += bedded(p / S, id, plain ? .0032 : .0070, plain ? .010 : 0.);      /* half as many waves and a third of their height: at more than some .1 to the metre a pane shows a tree across the walk several times over, in rings; doors and shop fronts have float glass */
        if (RAIN > 0. && UPTO(25.)) { vec3 w = rainOn(p, S.y > 0. ? S.y - rim.y - p.y : 1., id, RAIN, TIME, px); gWave += w.xy; emit *= 1. - .55 * w.z; gDirt *= (1. - .7 * sat(RAIN)) * (1. - w.z); }
    }
#else
    if (UPTO(70.)) { bool flat_ = vE.w > .005; vec2 p = flat_ ? vUV : m, S = flat_ ? paneSize(vE.xy) : vec2(0.); float px = dist * 1.1 / PIXH / max(dot(V, N0), .15), pane = flat_ ? floor(vP.z - vUV.y + .213) + dot(floor(vP.xy - T.xy * vUV.x + .5), vec2(3.1, 7.7)) : seed; gGrubby.x = smoothstep(68., 46., dist); gDirt = grime(p, S, .012, flat_ ? vE.z * 10.2 : 9., pane, .55, px); gDirt = 1. - pow(1. - gDirt, 1. / max(dot(V, N0), .3)); if (UPTO(30.)) gWave = waves(p * .5, .3, .05, px * .5); if (flat_) gWave += bedded(p / max(S, vec2(.05)), pane, .0036, .010); if (RAIN > 0. && UPTO(25.)) { vec3 w = rainOn(p, S.y > 0. ? S.y - p.y : 1., seed, RAIN, TIME, px); gWave += w.xy; emit *= 1. - .55 * w.z; gDirt *= (1. - .7 * sat(RAIN)) * (1. - w.z); } }
#endif
    emit *= 1. - gDirt; alb *= 1. - gDirt;      // the light that the dirt itself throws back: light.frag
}
void shadeCityWall(inout vec3 N, vec3 V, vec3 T, vec3 B, vec2 uv, float dist, vec3 tint, out vec3 alb, out float rough, out vec3 emit, out float ao, out float cls) {
    int st = int(vE.w * 255. + .5), kind = st & 7; bool shops = (st & 8) != 0, party = (st & 16) != 0; vec2 cellM = vec2(vE.x, vE.y) * 255. / 40.; vec2 m = vec2(dot(vP.xy, T.xy), vP.z); emit = vec3(0); ao = 1.; cls = 0.;
    float layer = kind == 0 ? 1. : kind == 1 ? 2. : kind == 2 ? 4. : kind == 3 ? 3. : kind == 4 ? 23. : kind == 5 ? 25. : kind == 6 ? 0. : 21.; vec2 suv = m * texelFetch(uMat, ivec2(1, int(layer)), 0).x, gx = dFdx(suv), gy = dFdy(suv); float tone; vec2 bid; suv += brickPick(suv, gx, gy, texelFetch(uMat, ivec2(2, int(layer)), 0).zw, tone, bid); if (layer == 21.) suv += rubblePick(suv);
    float sl = seamLod(bid, gx, gy); vec3 c = sl < 0. ? textureGrad(uAlb, vec3(suv, layer), gx, gy).rgb : textureLod(uAlb, vec3(suv, layer), sl).rgb; if (layer == 21.) c *= 2.; vec4 nt = sl < 0. ? nrmG(vec3(suv, layer), gx, gy) : nrmL(vec3(suv, layer), sl); float mv = texture(uAlb, vec3(m * .031, 23.)).g + texture(uAlb, vec3(m * .009 + .3, 23.)).g; alb = c * tint * texelFetch(uMat, ivec2(0, int(layer)), 0).rgb * clamp(1. + (mv / .53 - 1.) * .6, .8, 1.18); rough = nt.b;
    if (kind < 2 || kind == 3 || kind == 6) {               // a century of soot: long runs from the parapet and broad stains, most on the blind party walls
        brickWear(m, bid, tone, nt.b, party ? 1. : .6, dist, alb); 
    }
    vec3 gN = N; vec2 nn = nt.xy * 2. - 1.; N = normalize(N + T * nn.x + B * nn.y); if (kind < 7) rearWall(st >> 5, party, m, cellM, uv, gN, T, dist, alb, N, rough); if (party) return;
    vec2 cell = floor(uv), f = uv - cell; vec2 fw = fwidth(uv); float bseed = floor(tint.r * 917. + tint.g * 311.); bool gf = cell.y < .5; vec2 half2 = vec2(.5 * min(1.25 / cellM.x, .62), .5 * min(1.75 / cellM.y, .66)); vec2 ctr = vec2(.5, .53);
    if (gf && shops) { half2 = vec2(.45, .36); ctr = vec2(.5, .40); }
    vec2 q = abs(f - ctr) - half2; vec2 aa = max(fw * .75, vec2(1e-4)); float in_ = sat(.5 - q.x / aa.x) * sat(.5 - q.y / aa.y);
    vec2 qf = q * cellM; float trim = step(max(qf.x - .03, qf.y - .16), 0.) * (1. - in_) * step(.05, 1. - max(fw.x, fw.y)); trim *= sat(1.5 - fw.y * 8.);
    vec3 cut = vec3(.215, .202, .177) * (.80 + .26 * vnoise(m * vec2(2.3, 7.) + bseed) + .14 * mix(.5, vnoise(m * 53.), sat(1.4 - dist * .06))) * (1. - .30 * smoothstep(.10, .0, abs(qf.y - .02)) * step(0., f.y - ctr.y));      // heads and sills are dressed stone: no brick shows through them; soot in the angle under a head
    alb = mix(alb, cut, trim); N = normalize(mix(N, gN, .94 * trim)); rough = mix(rough, .86, trim);
    float band = smoothstep(.06, .03, abs(f.y - .02) * cellM.y) * step(abs(mod(cell.y, 6.) - 1.), .1); alb = mix(alb, cut * .92, band * .75); N = normalize(mix(N, gN, .8 * band));
    if (gf && shops) { float sg = step(.80, f.y) * step(f.y, .97) * step(.05, f.x) * step(f.x, .95); float h = hash12(vec2(floor(cell.x * .5), bseed)); vec3 sc2 = h < .25 ? vec3(.35, .03, .03) : h < .45 ? vec3(.02, .1, .06) : h < .6 ? vec3(.02, .05, .16) : h < .8 ? vec3(.03) : vec3(.5, .4, .2); alb = mix(alb, sc2, sg); emit += sg * sc2 * LAMPS * 18.; }
    if (in_ > .003) {
        float seed = hash12(cell * 1.37 + bseed) * 911. + 1.; float dpt = .16; vec3 d = vec3(-dot(V, T), max(dot(V, gN), .02), -V.z); vec2 par = d.xz / d.y * dpt / cellM; vec2 f2 = f + par; vec2 q2 = abs(f2 - ctr) - half2; float jamb = step(0., max(q2.x, q2.y)) * step(max(fw.x, fw.y), .2);
        vec2 size = max(cellM, vec2(2.8)); bool shop = gf && shops; float lit = shop ? 1.2 * step(.02, LAMPS + .3) : step(1. - LITFRAC * .9, hash11(seed * 1.93)) * (.4 + .8 * hash11(seed * 4.7)); lit *= ROOMS; gHome = !shop; if (gHome) lit *= step(.45, hash11(seed * 5.1)) * (LAMPS > .1 ? 1. : 1. - .8 * smoothstep(120., 400., dist)); vec3 g = interiorRoom(clamp(f2 * size, vec2(.02), size - .02), size, d, seed, lit, dist); if (shop) g *= 1.6;
        float b = hash11(seed * 2.17); vec2 lp = (f2 - ctr) / half2 * .5 + .5; if (!shop && b < .5 && lp.y > .3 + .6 * b) g = vec3(.6, .57, .5) * (INTERIOR * .15 + lampTint(b * 2.) * lit * .05);
        vec2 fr = abs(q2) * cellM; float mid = shop ? min(abs(fract(lp.x * 2.) - .5) * 1.1, 1.) : abs(lp.y - .5) * half2.y * 2. * cellM.y; float frame = max(step(fr.x, .07) + step(fr.y, .07), step(mid, .035)) * step(max(fw.x, fw.y), .12); vec3 fc = hash11(bseed) < .5 ? vec3(.03, .035, .035) : vec3(.35, .34, .31);
        float F = .07 + .93 * pow(1. - sat(dot(gN, V)), 3.6); vec3 ga = mix(vec3(.070), fc, sat(frame)); vec3 ge = g * (1. - F) * .86 * (1. - sat(frame)); ga = mix(ga, alb * .55, jamb); ge *= 1. - jamb;
        alb = mix(alb, ga, in_); emit = mix(emit, ge, in_); if (in_ > .5) { N = normalize(mix(gN, N, jamb)); rough = mix(mix(.06, .5, sat(frame)), rough, jamb); cls = jamb > .5 || frame > .5 ? 0. : 1.; }
    }
}
