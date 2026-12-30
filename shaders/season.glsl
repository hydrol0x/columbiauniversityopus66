// The trees' year (src/seasons.cpp). A crown is one set of leaf cards all year round: here every card decides whether it still hangs, whether it carries leaves, new leaves or flowers, and how far it has turned.
// iE: kind of tree, share of the leaves, age (below 127 growing, 127 full grown, from 128 on turning), share of sprays in flower. aE: number of the card, wind, light it gets, place in the crown.
#ifdef SPRIG
#define CE cE
#else
#define CE aE
#endif
uniform vec4 uLeafT[200];      // five to a kind: young leaf and which picture of it (w), first autumn colour and which flower, full colour and how unevenly the crown turns, the other full colour and the share of the boughs that throw shade, petals and how thickly they stand
// tone.w: 0 plain summer leaf, below 0 young (-1 just unfolded), above 0 how far this card has turned; tone.rgb and full are the colours that belong to it. keep: share of its leaves that still hang. False: nothing is left.
bool seasonCard(inout int mat, inout vec2 uv, out vec4 tone, out vec3 full, out float keep) {
    tone = vec4(0.); full = vec3(0.); keep = 1.; int k = int(iE.x * 255. + .5) * 5; if (k == 0) return true;
    float leaf = iE.y, age = iE.z * 255., own = floor(CE.x * 255. + .5), h = fract(own * .61803 + iS.w * 17.31), g = fract(own * .75488 + iS.w * 41.7 + .3), patchy = uLeafT[k + 2].w, pl = smoothstep(.15, .85, CE.w); bool big = mat == 10;
#ifdef SHADOW
    bool plane = k == 5 || k == 10; float thrown = plane ? .6 : 1.; if (plane) leaf = min(1., leaf * mix(1., 1.4, LATE));      // under the thinned planes of late September lies more shade than their leaves alone would throw: the twigs do the rest (shares of shade on the ground, sept 1590)
#else
    const float thrown = 1.;
#endif
    if ((mat < 3 || big) && (int(CE.w * 255. + .5) & 1) == 1 && fract(own * .38197 + iS.w * 5.3) * .98 < LATE * thrown - .01) return false;      // full and closed until the end of August; by the end of September these have gone (trees.cpp)
#ifdef SHADOW
    if (big && CE.y > .725 && CE.y < .7425) return false;      // the boughs that close the gaps of July (trees.cpp): in seven shadow maps they cost a tenth of the picture, and the ground has shade enough without them
    if ((mat < 3 || big) && fract(own * .23607 + iS.w * 11.9) > (plane ? mix(uLeafT[k + 3].w, 1., LATE) : uLeafT[k + 3].w)) return false;      // the sun finds more ways through a crown than flat boughs leave it: these throw no shade (shares of sunny ground, films of July and September)
#endif
    vec2 l = (uv - floor(uv * 2.) * .5 - .002) / .496; int pic = -1;
    if (g < iE.w * (int(uLeafT[k + 1].w + .5) == 0 ? 1. - .42 * smoothstep(.70, .97, CE.z) : 1.) /* double cherries: at the ends of the shoots the bronze leaves stand over the flowers (April 2026) */) { int f = int(uLeafT[k + 1].w + .5); mat = big ? 29 : f == 4 ? 28 : 27; pic = big ? (f == 0 ? 0 : 1) : f == 4 ? 3 : f; full = uLeafT[k + 4].rgb * (big ? f == 2 ? vec3(1.28, 2.06, 1.70) : f == 3 ? vec3(.83, .77, .79) : f == 4 ? vec3(1., 1.42, 1.13) : vec3(1.) : vec3(1.)) /* of the far pictures there are two, both pink: white flowers stay white from across the lawn */; tone.w = 9.;      // 9: a flower
        float thick = uLeafT[k + 4].w; if (thick < .99) { if (mix(fract(h * 7.31 + g * 3.7), pl, .4) > .35 + .85 * thick) return false; keep = clamp(thick * mix(.65, 1.45, fract(h * 5.3)), 0., 1.); } }      // the crowns of April are open: whole boughs flower late or not at all, and between the clusters twigs and sky show
    else {
        bool seeds = (k == 15 || k == 60) && age < 1. && leaf < .26;      // elms before their leaves: a thin green over all the fine twigs of the crown, none in the shade within it or along the trunk
        float share = min(1., leaf * (seeds ? 3.3 : 1.45)); if (min(.995, mix(h, pl, seeds ? 0. : .35 * patchy)) > share || leaf < .012 || (seeds && CE.z < .42 + .16 * g)) return false; keep = leaf / share;
        if (age < 126.5) { float y = 1. - age / 127.; tone = vec4(uLeafT[k].rgb, -y); if (h * .98 < y) { int s = int(uLeafT[k].w + .5); mat = big ? 29 : 28; pic = big ? (s == 0 ? 3 : 2) : s; tone.w = -1. - y; } }
        else if (age > 128.5) { float t = (age - 128.) / 127., w = (.28 + .47 * patchy) * (.48 * (1. - pl) + .32 * (1. - CE.z) + .20 * g); tone = vec4(uLeafT[k + 1].rgb, max(.001, (t - w) / (1. - w)) + .30 * smoothstep(.75, .15, leaf));      // the sunny top turns first, the skirts and the inside stay green for longer, all end together; the last leaves are the brownest
            full = mix(uLeafT[k + 2].rgb, uLeafT[k + 3].rgb, smoothstep(.15, .85, .55 * fract(iS.w * 7.7) + .45 * pl)); }
    }
    if (tone.w <= 0.) { int n = k / 5; full = vec3(n == 14 || (n > 15 && n < 21) || n == 23 || n == 24 ? 0. : 1. + min(tone.w, 0.)); }      // how much of the light green of May this leaf may show (gbuffer.frag): cherries, pears and crab-apples are full and dark by the end of April (27 April 2026), red leaves never have it, and what is only unfolding has colours of its own
    if (pic >= 0) uv = vec2(pic & 1, pic >> 1) * .5 + .002 + l * .496; return true;
}
// Leaf sprays of a crown are flat pictures. Seen from their edge they would be streaks, where the real spray has depth: they turn towards the eye, so far that hardly one is ever seen from its edge, but never jump.
// uv: corner (bit 0), tile (bit 1), axis (11 + 11 bits), roll (9), length (10), see turning() in trees.cpp. e: the eye in the tree's own frame. face: the normal the spray was given, by which it is lit.
// near: within reach of the eye, where the leaves of the spray stand one by one (src/sprigs.cpp) and the card gives way to them; they are placed in the very frame the card has. A little random, so that a crown does not change along a sphere.
uniform uvec4 uSpray[14];      // src/spray_quads.h
// A card is no larger than the leaves on it: corner a & 1, b & 1 of the square moves in to the outline of the picture the card shows at this time of the year. A third of what was shaded before was empty for nothing.
vec2 sprayCorner(int mat, vec2 uv) {
    int a = int(uv.x), b = int(uv.y), co = (b & 1) == 1 ? a & 1 : 3 - (a & 1), m = mat; vec2 t = vec2((a >> 1) & 1, (b >> 1) & 1) * .5 + .25; vec4 x; vec3 y; float k;
    if (!seasonCard(m, t, x, y, k) || (m > 2 && m != 10 && (m < 27 || m > 29))) return vec2(a & 1, b & 1);
    int i = (m < 3 ? m : m == 10 ? 3 : m - 23) * 4 + int(t.y * 2.) * 2 + int(t.x * 2.); uvec4 w = uSpray[i >> 1]; uvec2 h = (i & 1) == 0 ? w.xy : w.zw; uint s = co < 2 ? h.x : h.y; if ((co & 1) == 1) s >>= 16; return vec2(s & 255u, (s >> 8) & 255u) / 255.;
}
void turnSpray(vec2 to, inout vec3 p, inout vec2 uv, out vec3 face, vec3 e, float s0, out bool near, inout vec3 n) {
    int a = int(uv.x), b = int(uv.y); vec2 co = vec2(a & 1, b & 1), o = vec2((a >> 2) & 2047, (b >> 2) & 2047) / 2047. * 2. - 1.; vec3 d = vec3(o, 1. - abs(o.x) - abs(o.y)); float t = max(-d.z, 0.); d.xy += vec2(d.x >= 0. ? -t : t, d.y >= 0. ? -t : t); d = normalize(d);
    vec3 u = normalize(cross(d, abs(d.z) < .9 ? vec3(0., 0., 1.) : vec3(1., 0., 0.))), w = cross(d, u); float r = float(a >> 13) / 512. * 6.2831853, L = float((b >> 13) & 1023) / 1023. * 4.; vec3 s = u * cos(r) + w * sin(r); face = cross(s, d); near = false;
    uv = vec2((a >> 1) & 1, (b >> 1) & 1) * .5 + .002 + to * .496; vec3 c = p - (s * (co.x - .5) + d * (.5 - co.y)) * L;
#ifdef SHADOW
    p = c + (s * (to.x - .5) + d * (.5 - to.y)) * L;
#else
    vec3 v = e / s0 - c; float far = length(v), on = smoothstep(4., 8., far); near = far * s0 < 7. - 1.4 * fract(CE.x * 157.7); v /= max(far, .01);
    vec3 d2 = normalize(d - v * dot(d, v) * .62 * on), h = cross(d2, v); h /= max(length(h), 1e-3); vec3 f = cross(h, d2), s1 = s - d2 * dot(s, d2); float q = atan(dot(s1, f), dot(s1, h)); q -= .66 * on * sin(2. * q); vec3 s2 = h * cos(q) + f * sin(q);
#ifdef SPRIG
    vec3 f2 = cross(s2, d2); n = s2 * aN.x + d2 * aN.y + f2 * aN.z; p = c + (s2 * aP.x + d2 * (aP.y - .5) + f2 * aP.z) * L + n * (aE.y * L * .05 * min(SWAY, 2.5) * (sin(WINDT * (5. + 3. * aE.z) + aE.z * 91. + dot(c, vec3(1.7))) * (.6 + .4 * sin(WINDT * .9 + dot(c, vec3(.6))))));      // every leaf trembles on its own stalk
#else
    p = c + (s2 * (to.x - .5) + d2 * (.5 - to.y)) * L;
#endif
#endif
}
