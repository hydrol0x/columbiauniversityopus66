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
    vec3 n = (P + dir * t - g.xyz) / g.w; c = vec3(1., .90, .74) * (.62 + .38 * abs(dot(n, dir))); if (at != 4) return true;
    float w = px * t / g.w, a = atan(n.y, n.x) * 1.9099, r = length(n.xy), m = smoothstep(.030 + w, .030, abs(fract(a) - .5) * r / 1.9099); for (int k = 0; k < 2; k++) m = max(m, smoothstep(.045 + w, .045, abs(n.z - (k > 0 ? .52 : .18)))); float f = a * 3.; m = max(m, step(.20, n.z) * step(n.z, .50) * smoothstep(.62, .40, length(vec2(fract(f) - .5, (n.z - .34 + .05 * sin(floor(f) * 2.4)) * 5.))) * smoothstep(.25, .05, w)); m = max(m, max(smoothstep(.95, .97, n.z), smoothstep(-.975, -.985, n.z)));
    c = mix(c, vec3(.030, .020, .012), m * .96); return true;
}
vec3 roomPicture(vec3 o, vec3 d, vec3 S, float pic, vec3 tint, vec3 lamp, float day, float dist) {
    vec4 info = texelFetch(uMat, ivec2(int(pic), ROOMPICS), 0); float code = mod(info.x, 256.), hf = floor(info.x / 256.), px = 1.1 / PIXH; bool mir = fract(pic) > .25;
    vec3 p = clamp(o / S, vec3(.002, 0., .002), vec3(.998)), v = d / S; if (mir) { p.x = 1. - p.x; v.x = -v.x; } vec3 av = max(abs(v), vec3(1e-5)), e = (step(vec3(0.), v) - p * sign(v + 1e-9)); e = max(e, vec3(0.)) / av; float t1 = min(e.y, min(e.x, e.z));
    float hw = hf < .5 ? 1. : .5, W = 1024. * hw * exp2(-step(float(textureSize(uRooms, 0).x), 600.)), lod = max(0., log2(px * dist * W / S.x * .85) - LODB), m = .5 * exp2(lod) / W; vec4 fit = vec4(hf > 1.5 ? .5 : 0., 0., hw, 1.);
#define ROOMAT(q) vec3(fit.xy + fit.zw * vec2(clamp((q).x, m, 1. - m), 1. - clamp((q).y, .001, .999)), code)
    int n = dist < 9. ? 18 : dist < 28. ? 9 : dist < 90. ? 5 : 0; if (max(lamp.r, lamp.b) < 1e-4 && INTERIOR < .4) n = 0;      // a dark room after dark is not searched
    float t = t1, dt = t1 / float(max(n, 1)), th = max(.05, 1.3 * v.y * dt), ta = 0., jt = ign(gl_FragCoord.xy + 5.588238 * mod(FRAME, 64.)) - .5; bool hit = false;      // steps begin at another place in every frame, so few of them are enough
    for (int k = 1; k < n; k++) { float s = dt * (float(k) + jt); vec3 q = p + v * s; float g = q.y - textureLod(uRooms, ROOMAT(roomUV(q)), lod).a; if (g > .012 && g < th) { t = s; ta = max(s - dt, 0.); hit = true; break; } }
    if (hit) for (int k = 0, e = dist < 28. ? 5 : 3; k < e; k++) { float s = (t + ta) * .5; vec3 q = p + v * s; if (q.y > textureLod(uRooms, ROOMAT(roomUV(q)), lod).a + .004) t = s; else ta = s; }
    vec3 h = p + v * t; vec3 at = ROOMAT(roomUV(h)); vec4 A4 = textureLod(uRooms, at, lod); float hid = smoothstep(.03, .09, h.y - A4.a); if (hid > 0.) { lod = mix(lod, max(lod, 5.), hid); A4 = textureLod(uRooms, at, lod); }      /* floor and walls that something hid from the picture: only their rough colour, no copy of what stood before them */ vec3 A = A4.rgb; vec4 B = textureLod(uRooms, vec3(at.xy, at.z + 1.), lod);
#undef ROOMAT
    float shine = smoothstep(.72, .92, B.a) * (1. - hid), paint = sat(B.a * 2.) * (1. - shine); vec3 pt = mix(vec3(1.), tint, paint);
    vec2 lv = roomLevel(); vec3 gl; if ((pic > 15.9 && pic < 18.9 || pic > 29.9 && pic < 30.9) && dist < 60. && globes(int(pic), p * S, v * S, t, 1.1 / PIXH, gl)) return gl * lamp * (.50 * mix(lv.x, 1., .4));
    vec3 lit = A * info.y; float ll = dot(lit, vec3(.2126, .7152, .0722)); lit *= min(1., (.75 + .25 * ll) / max(ll, .01));      // the ceiling over a lamp, all one sees of a high room from below, does not burn
    if (day < 1.5 && !(pic > 15.9 && pic < 18.9 || pic > 29.9 && pic < 30.9)) lamp *= mix(1., mix(.40, 1., smoothstep(4., 30., dist)), sat(LAMPS / max(ROOMS, 1e-4) * 3000.));      // after dark, close to a lit window on a dark wall, the eye gets used to the window and not to the wall
    return pt * (lit * (1. - shine) * lamp * (lv.x * .0195) + B.rgb * info.z * day * INTERIOR * (lv.y * .036) * dayTint()) + A * shine * lamp * (.50 * mix(lv.x, 1., .4));
}
// The room of a window that src/rooms.cpp has given one: its number stands in the instance. False if the pane does not lie in the wall the room belongs to.
bool roomOf(float id, vec3 N0, vec3 wp, out vec3 o, out vec3 S, out float pic, out vec3 tint, out vec3 lamp, out float day) {
    int k = int(id + .5); ivec2 at = ivec2((k % ROOMPER) * 3, ROOMPICS + 1 + k / ROOMPER); vec4 a = texelFetch(uMat, at, 0), b = texelFetch(uMat, at + ivec2(1, 0), 0), c = texelFetch(uMat, at + ivec2(2, 0), 0);
    o = vec3(dot(wp.xy, b.zw) - a.x, 0., wp.z - a.z); S = vec3(a.y, b.y, a.w); pic = b.x; tint = c.rgb; day = c.a; lamp = texelFetch(uMat, ivec2(k % ROOMW, uRoomRow + k / ROOMW), 0).rgb; return dot(N0.xy, vec2(b.w, -b.z)) > .9;
}
