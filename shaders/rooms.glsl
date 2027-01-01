// Rooms behind glass, from pictures of rooms with their distances (tools/blender/rooms.py). Each picture is taken from 1.25 room depths before the middle of an open front, so walls, floor and things all are in it;
// the line of sight is followed through it, and what stands in the room shifts and hides as it should. Layer 2k: the room by its own lamps, alpha the distance from the front; 2k + 1: by daylight, alpha what may be painted (.5) and what shines (1).
uniform sampler2DArray uRooms; uniform int uRoomRow;
const float ROOMF = 1.25; const int ROOMW = 1024, ROOMPER = 341;
// numbers of the pictures, as in src/rooms.cpp
const float P_OFFICE2 = 0., P_PROF = 1., P_CLASS = 2., P_SEMINAR = 3., P_LAB = 4., P_STUDIO = 5., P_OPEN = 6., P_STACKS = 7., P_READING = 8., P_CORRIDOR = 9., P_LOUNGE = 10., P_STONE = 11., P_VESTIBULE = 12., P_GOLD = 13., P_CAFE = 14., P_GREAT = 15., P_CELL = 37., P_LIVING = 39., P_HAM = 30., P_QUICK = 20., P_BISTRO = 21., P_DINER = 22., P_GROCERY = 23., P_DRUGS = 24., P_BOUTIQUE = 25., P_BOOKS = 26., P_WINE = 27., P_BANK = 28., P_SALON = 29.;
vec2 roomUV(vec3 p) { return .5 + (p.xz - .5) * ROOMF / (ROOMF + p.y); }
// o: where the ray enters, metres from the lower left corner of the front; d: its direction, y into the room; S: width, depth, height; pic: number of the picture, + .5 mirrored; tint: paint of the walls; lamp: its lamps, 1 is an office; day: share of the daylight
// How much of a room's lamps and of its daylight the eye gets beside the light outside. Before a sunny front rooms are nearly black (September film: Mathematics 1438, Earl 1502, Havemeyer 1374), under clouds less so,
// when the sun has gone and the street's lamps are not lit yet they stand out, and after dark the level is that of all lamps
vec2 roomLevel() { float dusk = 1. - smoothstep(-.03, .12, uSunDir.z), dark = sat(LAMPS / max(ROOMS, 1e-4) * 3000.); return vec2(mix(mix(mix(.60, .25, SUNNY), 2.5, dusk), 1., dark), mix(.42, .17, SUNNY)); }
// Globes that hang in the entrance halls: a picture cannot show from below what it saw from the front, so they are balls of their own. Metres in the measures of the picture (tools/blender/rooms.py); Butler's stand where two films put them (sept 262 with tour 1764)
const vec4 GLOBES[16] = vec4[](vec4(4.3, 8., 4.3, .20), vec4(1.35, 2.6, 3.9, .22), vec4(7.25, 2.6, 3.9, .22), vec4(1.7, 8., 4.3, .20), vec4(5.12, 2., 3.15, .29), vec4(1.45, 2., 3.15, .29), vec4(8.95, 2., 3.15, .29), vec4(5.2, 6.2, 3.15, .29),
    vec4(2.3, 1.7, 3., .19), vec4(2.3, 4.6, 3., .19), vec4(5.3, 2., 3., .19), vec4(0., 0., -9., .1), vec4(2.12, 1.9, 3.39, .24), vec4(6.5, 1.9, 3.39, .24), vec4(10.88, 1.9, 3.39, .24), vec4(6.5, 4.3, 3.39, .24));
bool globes(int pic, vec3 P, vec3 dir, float tMax, float px, out vec3 c) {      // P, dir: metres and a unit step in the picture's room
    int at = pic == 16 ? 0 : pic == 17 ? 4 : pic == 18 ? 8 : 12; vec4 g = vec4(0.); float t = tMax; c = vec3(0.);
    for (int k = at; k < at + 4; k++) { vec3 q = P - GLOBES[k].xyz; float b = dot(q, dir), h = b * b - dot(q, q) + GLOBES[k].w * GLOBES[k].w; if (h > 0. && -b - sqrt(h) > 0. && -b - sqrt(h) < t) { t = -b - sqrt(h); g = GLOBES[k]; } } if (g.w <= 0.) return false;
    vec3 n = (P + dir * t - g.xyz) / g.w; c = vec3(1., .90, .74) * (.62 + .38 * abs(dot(n, dir))) * mix(.22, 1., smoothstep(.0, .42, abs(dot(n, dir))));      /* darker towards the rim, so that the edge does not break into sparks */ if (at != 4) return true;
    float w = px * t / g.w, a = atan(n.y, n.x) * 1.9099, r = length(n.xy), m = smoothstep(.030 + w, .030, abs(fract(a) - .5) * r / 1.9099); for (int k = 0; k < 2; k++) m = max(m, smoothstep(.045 + w, .045, abs(n.z - (k > 0 ? .52 : .18)))); float f = a * 3.; m = max(m, step(.20, n.z) * step(n.z, .50) * smoothstep(.62, .40, length(vec2(fract(f) - .5, (n.z - .34 + .05 * sin(floor(f) * 2.4)) * 5.))) * smoothstep(.25, .05, w)); m = max(m, max(smoothstep(.95, .97, n.z), smoothstep(-.975, -.985, n.z)));
    c = mix(c, vec3(.030, .020, .012), m * .96); return true;
}
// The bust in Low's vestibule stands free before a hall 14 m deep: in a picture it would smear as one walks past. So it is a body of its own, on its pedestal: a goddess in a helmet, in metres of the room, found by stepping along the ray inside the box round it
float egg(vec3 p, vec3 r) { float a = length(p / r); return a * (a - 1.) / max(length(p / (r * r)), 1e-3); }
float melt(float a, float b, float k) { float h = max(k - abs(a - b), 0.) / k; return min(a, b) - h * h * k * .25; }
float bustAt(vec3 q) {      // q: from the foot of the pedestal
    vec3 a = abs(q - vec3(0., 0., .75)) - vec3(.26, .26, .60); float d = max(a.x, max(a.y, a.z)); a = abs(q - vec3(0., 0., .08)) - vec3(.34, .34, .08); d = min(d, max(a.x, max(a.y, a.z))); a = abs(q - vec3(0., 0., 1.38)) - vec3(.32, .32, .04); d = min(d, max(a.x, max(a.y, a.z)));
    vec3 p = (q - vec3(0., 0., 1.42)) / 1.18, m = vec3(abs(p.x), p.yz); if (p.z < -.05) return d; float b = egg(p - vec3(0., .01, .05), vec3(.105, .095, .06)); b = melt(b, egg(p - vec3(0., .02, .24), vec3(.180, .112, .17)), .05);
    vec3 c = m - vec3(.03, .025, .392), e = vec3(.19, 0., -.075); b = melt(b, length(c - e * sat(dot(c, e) / dot(e, e))) - .060, .06); c = p - vec3(0., .012, .40); c.z -= clamp(c.z, 0., .15); b = melt(b, length(c) - .056, .05);
    float h = melt(egg(p - vec3(0., 0., .632), vec3(.077, .096, .105)), egg(p - vec3(0., -.036, .578), vec3(.050, .058, .054)), .03); h = melt(h, egg(p - vec3(0., -.098, .622), vec3(.012, .020, .034)), .02); h = melt(h, egg(m - vec3(.076, .032, .53), vec3(.028, .040, .085)), .02);
    h = min(h, egg(p - vec3(0., .024, .708), vec3(.098, .128, .088))); h = min(h, egg(p - vec3(0., -.078, .728), vec3(.074, .056, .018))); c = p - vec3(0., .02, .70); h = min(h, max(max(abs(c.x) - .016, abs(length(c.yz) - .140) - .030), -c.z - c.y * 1.2)); return min(d, melt(b, h, .025) * 1.18);
}
bool bustHit(vec3 P, vec3 dir, float tMax, out vec3 night, out vec3 day) {
    night = day = vec3(0.); vec3 o = P - vec3(4.3, 3.7, 0.), i = 1. / (dir + step(abs(dir), vec3(1e-5)) * 1e-5), a = (vec3(-.35, -.35, 0.) - o) * i, b = (vec3(.35, .35, 2.46) - o) * i, lo = min(a, b), hi = max(a, b); float t = max(max(lo.x, lo.y), max(lo.z, 0.)), far = min(min(hi.x, hi.y), min(hi.z, tMax)); if (t >= far) return false;
    float d = 1.; for (int k = 0; k < 26 && t < far; k++) { d = bustAt(o + dir * t); if (d < .0035) break; t += d; } if (d > .010 || t >= far) return false;
    vec3 q = o + dir * t; vec2 h = vec2(.004, -.004); vec3 n = normalize(h.xyy * bustAt(q + h.xyy) + h.yyx * bustAt(q + h.yyx) + h.yxy * bustAt(q + h.yxy) + h.xxx * bustAt(q + h.xxx));
    bool stone = q.z < 1.335; vec3 alb = vec3(.50, .455, .38); vec3 p = (q - vec3(0., 0., 1.42)) / 1.18;
    if (stone) { vec2 u = vec2(q.x + q.y, q.z); float v = abs(vnoise(u * 5. + 3. * vnoise(u * 3.)) - .5), w = abs(vnoise(u * 13. + 9.) - .5); alb = mix(vec3(.006, .015, .010), vec3(.17, .21, .17), smoothstep(.035, .0, v) * .55 + smoothstep(.03, .0, w) * .25); }
    else if (p.z > .12 && p.z < .41 && p.y < .03) { float f = fract((length(vec2(p.x, p.z - .47)) - .05) * 26.); alb *= .72 + .28 * smoothstep(0., .35, f) * smoothstep(1., .8, f); }      // the folds of the cloak
    float up = .5 + .5 * n.z, key = max(dot(n, normalize(vec3(0., -1.2, 2.6 - (q.z - 2.)))), 0.), ring = max(dot(n, vec3(0., .8, .6)), 0.); night = alb * (.42 + .30 * up + 1.35 * key + .35 * ring); day = alb * (.40 + .75 * max(-n.y, 0.) + .30 * ring + .15 * up); return true;
}
float eyeKeeps() { return LAMPS > 0. ? clamp(exp2(.65 * min(0., texelFetch(uMat, ivec2(1000, ROOMPICS), 0).r + 2.8)), .08, 1.) : 1.; }      // how bright the eye sees lamps in rooms (eyeOnRooms in src/rooms.cpp). Broadway -2.2, Butler's door -.8; Low's porch -4, the barred windows of Hamilton -5 to -7
// Rooms after dark as rooms (switch "nightrooms", src/rooms.cpp; gEve 0: as before). Where the lamp stands that gives a furnished room most of its light, metres in the measures of its picture, from P_CELL on: one sees its pool on wall and ceiling from far off, when nothing else of the room is left
float gEve = 0.;
const vec3 BULB[14] = vec3[](vec3(1.7, 2.2, 3.), vec3(1.7, 2.1, 2.6), vec3(3.28, .59, .97), vec3(.45, 3.3, 1.57), vec3(.52, .96, 1.55), vec3(1.85, 4.1, .98), vec3(2.4, 1.5, 1.7), vec3(1.95, 2.4, 2.), vec3(.32, 1.6, 1.12), vec3(.32, .36, 1.6), vec3(.82, 1.24, 1.05), vec3(2.97, .36, 1.6), vec3(3.3, 1.6, 2.9), vec3(2., 2.6, 2.5));
// h: where the ray ends, 0 to 1, as in the picture; q: the same in metres. Near the lamp brighter, away from it darker and redder: what comes there has been thrown back by wood and paint
vec3 evening(int pic, vec3 q, vec3 S) {
    vec3 b = vec3(.5, .42, .88) * S; float wide = 3.4, low = .42; if (pic >= 37) { b = BULB[min(pic - 37, 13)]; wide = pic < 39 ? 2.6 : pic == 42 || pic == 49 ? 2.2 : 1.5; low = pic < 39 || pic == 43 ? .38 : pic == 49 ? .50 : .30; } else if (pic == 1) { b = vec3(6., 1.2, 1.56); wide = 1.8; low = .36; } else if (pic == 33) { b = vec3(4.66, .91, 1.61); wide = 1.8; low = .36; }
    vec3 r = q - b; float g = 1. / (1. + dot(r, r) / (wide * wide)), m = low + 1.75 * g * g; return m * mix(vec3(1.05, .92, .74), vec3(1.), sat(m * 1.1 - .2));
}
vec3 roomPicture(vec3 o, vec3 d, vec3 S, float pic, vec3 tint, vec3 lamp, float day, float dist) {
    vec4 info = texelFetch(uMat, ivec2(int(pic), ROOMPICS), 0); float code = mod(info.x, 256.), hf = floor(info.x / 256.), px = 1.1 / PIXH; bool mir = fract(pic) > .25;
    vec3 p = clamp(o / S, vec3(.002, 0., .002), vec3(.998)), v = d / S; if (mir) { p.x = 1. - p.x; v.x = -v.x; } vec3 av = max(abs(v), vec3(1e-5)), e = (step(vec3(0.), v) - p * sign(v + 1e-9)); e = max(e, vec3(0.)) / av; float t1 = min(e.y, min(e.x, e.z));
    float hw = hf < .5 ? 1. : .5, W = 1024. * hw * exp2(-step(float(textureSize(uRooms, 0).x), 600.)), lod = max(0., log2(px * dist * W / S.x * .85) - LODB), m = .5 * exp2(lod) / W; vec4 fit = vec4(hf > 1.5 ? .5 : 0., 0., hw, 1.);
#define ROOMAT(q) vec3(fit.xy + fit.zw * vec2(clamp((q).x, m, 1. - m), 1. - clamp((q).y, .001, .999)), code)
    vec2 lat = (roomUV(p + v * t1) - roomUV(p)) * vec2(2., 1.); int n = dist < 9. ? int(12. + 18. * min(length(lat), 1.)) : dist < 28. ? int(7. + 8. * min(length(lat), 1.)) : dist < 90. ? 5 : 0; if (max(lamp.r, lamp.b) < 1e-4 && INTERIOR < .4) n = 0;      // more steps for a ray that crosses more of the picture; a dark room after dark is not searched
    // A thin thing (leg of a chair, lamp, sign) is as thin from the side as the picture shows it: the ray passes behind it. Only what is broad in the picture (counter, shelves) has a body of 5 % of the room's depth. Which it is the coarse picture knows, where thin things have melted into what is behind them
    float t = t1, dt = t1 / float(max(n, 1)), st = 1.3 * max(v.y, 0.) * dt + .010, ta = 0., jt = ign(gl_FragCoord.xy + 5.588238 * mod(FRAME, 64.)) - .5; bool hit = false;      // steps begin at another place in every frame, so few of them are enough
    for (int k = 1; k <= n; k++) { float s = k == n ? t1 : dt * (float(k) + jt); vec3 q = p + v * s; vec3 a = ROOMAT(roomUV(q)); float z = textureLod(uRooms, a, lod).a, g = q.y - z; if (g > .008 && g < st + .05 && g < st + .05 * sat(1. - (textureLod(uRooms, a, max(lod, 4.5)).a - z) * 8.)) { t = s; ta = max(dt * (float(k - 1) + jt), 0.); hit = true; break; } }
    if (hit) for (int k = 0, e = dist < 28. ? 5 : 3; k < e; k++) { float s = (t + ta) * .5; vec3 q = p + v * s; if (q.y > textureLod(uRooms, ROOMAT(roomUV(q)), lod).a + .004) t = s; else ta = s; }
    vec3 h = p + v * t; vec3 at = ROOMAT(roomUV(h)); vec4 A4 = textureLod(uRooms, at, lod); float hid = n > 0 ? smoothstep(.010, .030, h.y - A4.a) : smoothstep(.03, .09, h.y - A4.a); if (hid > 0.) { lod = mix(lod, max(lod, hit ? 5. : 6.5), hid); A4 = textureLod(uRooms, at, lod); }      /* floor and walls that something hid from the picture: only their rough colour, no copy of what stood before them */ vec3 A = A4.rgb; vec4 B = textureLod(uRooms, vec3(at.xy, at.z + 1.), lod); if (hit) { A *= 1. - .35 * hid; B.rgb *= 1. - .35 * hid; }      /* the sides of things, which the picture does not show, lie in shade */
#undef ROOMAT
    if (pic > 15.9 && pic < 16.4 && dist < 60.) { vec3 bn, bd; if (bustHit(p * S, v * S, t, bn, bd)) { A.rgb = bn * vec3(.36, .29, .20) / info.y; B = vec4(bd * .75 / info.z, 0.); hid = 1.; } else if (h.z < .004) { vec2 f = max(abs(h.xy * S.xy - vec2(4.3, 3.7)) - .34, vec2(0.)); A.rgb *= 1. - .5 * exp(-length(f) * 6.); B.rgb *= 1. - .5 * exp(-length(f) * 4.); } }
    float shine = smoothstep(.72, .92, B.a) * (1. - hid), paint = sat(B.a * 2.) * (1. - shine); vec3 pt = mix(vec3(1.), tint, paint);
    vec2 lv = roomLevel(); vec3 gl; if ((pic > 15.9 && pic < 18.9 || pic > 29.9 && pic < 30.9) && dist < 60. && globes(int(pic), p * S, v * S, t, 1.1 / PIXH, gl)) return gl * lamp * (.50 * mix(lv.x, 1., .4));
    vec3 lit = A * info.y; float ll = dot(lit, vec3(.2126, .7152, .0722)); lit *= min(1., (.75 + .25 * ll) / max(ll, .01));      // the ceiling over a lamp, all one sees of a high room from below, does not burn
    if (gEve > 0.) { vec3 own = textureLod(uRooms, vec3(fit.xy + fit.zw * .5, code), 6.).rgb + .01; lit *= mix(vec3(1.), evening(int(pic), h * S, S) * mix(vec3(1.), vec3(dot(own, vec3(.2126, .7152, .0722))) / own, pic < 39. ? .55 : .12), gEve); }      // the pictures of old rooms were taken in the light of warm lamps: half of that is taken out again, for the lamp of this room brings its own
    lamp *= min(1., 2.7 * eyeKeeps());      // after dark, near a lit window on a dark wall, the eye gets used to the window too (Renderer::eyeOnRooms)
    return pt * (lit * (1. - shine) * lamp * (lv.x * .0195) + B.rgb * info.z * day * INTERIOR * (lv.y * .036) * dayTint()) + A * shine * lamp * (.50 * mix(lv.x, 1., .4));
}
float gByHour = 0.;      // 1 after roomOf: a room of a house one can walk into. After dark the hour alone says whether it burns, as it does in the true room (src/burning.inl)
// The room of a window that src/rooms.cpp has given one: its number stands in the instance. False if the pane does not lie in the wall the room belongs to.
bool roomOf(float id, vec3 N0, vec3 wp, out vec3 o, out vec3 S, out float pic, out vec3 tint, out vec3 lamp, out float day) {
    int k = int(id + .5); ivec2 at = ivec2((k % ROOMPER) * 3, ROOMPICS + 1 + k / ROOMPER); vec4 a = texelFetch(uMat, at, 0), b = texelFetch(uMat, at + ivec2(1, 0), 0), c = texelFetch(uMat, at + ivec2(2, 0), 0);
    o = vec3(dot(wp.xy, b.zw) - a.x, 0., wp.z - a.z); S = vec3(a.y, b.y, a.w); pic = b.x; tint = c.rgb; day = c.a; vec4 l = texelFetch(uMat, ivec2(k % ROOMW, uRoomRow + k / ROOMW), 0); lamp = l.rgb; gByHour = step(1.5, l.a); return dot(N0.xy, vec2(b.w, -b.z)) > .9;
}
