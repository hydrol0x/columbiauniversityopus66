// The trees' year (src/seasons.cpp). A crown is one set of leaf cards all year round: here every card decides whether it still hangs, whether it carries leaves, new leaves or flowers, and how far it has turned.
// iE: kind of tree, share of the leaves, age (below 127 growing, 127 full grown, from 128 on turning), share of sprays in flower. aE: number of the card, wind, light it gets, place in the crown.
uniform vec4 uLeafT[150];      // five to a kind: young leaf and which picture of it (w), first autumn colour and which flower, full colour and how unevenly the crown turns, the other full colour, petals
// tone.w: 0 plain summer leaf, below 0 young (-1 just unfolded), above 0 how far this card has turned; tone.rgb and full are the colours that belong to it. keep: share of its leaves that still hang. False: nothing is left.
bool seasonCard(inout int mat, inout vec2 uv, out vec4 tone, out vec3 full, out float keep) {
    tone = vec4(0.); full = vec3(0.); keep = 1.; int k = int(iE.x * 255. + .5) * 5; if (k == 0) return true;
    float leaf = iE.y, age = iE.z * 255., own = floor(aE.x * 255. + .5), h = fract(own * .61803 + iS.w * 17.31), g = fract(own * .75488 + iS.w * 41.7 + .3), patchy = uLeafT[k + 2].w, pl = smoothstep(.15, .85, aE.w); bool big = mat == 10;
    vec2 l = (uv - floor(uv * 2.) * .5 - .002) / .496; int pic = -1;
    if (g < iE.w) { int f = int(uLeafT[k + 1].w + .5); mat = big ? 29 : f == 4 ? 28 : 27; pic = big ? (f == 0 ? 0 : 1) : f == 4 ? 3 : f; full = uLeafT[k + 4].rgb; tone.w = 9.; }      // 9: a flower
    else {
        float share = min(1., leaf * 1.45); if (min(.995, mix(h, pl, .35 * patchy)) > share || leaf < .012) return false; keep = leaf / share;
        if (age < 126.5) { float y = 1. - age / 127.; tone = vec4(uLeafT[k].rgb, -y); if (h * .98 < y) { int s = int(uLeafT[k].w + .5); mat = big ? 29 : 28; pic = big ? (s == 0 ? 3 : 2) : s; tone.w = -1. - y; } }
        else if (age > 128.5) { float t = (age - 128.) / 127., w = (.25 + .45 * patchy) * (.45 * pl + .30 * (1. - aE.z) + .25 * g); tone = vec4(uLeafT[k + 1].rgb, max(.001, (t - w) / (1. - w)) + .30 * smoothstep(.75, .15, leaf));      // parts of the crown start later, all end together; the last leaves are the brownest
            full = mix(uLeafT[k + 2].rgb, uLeafT[k + 3].rgb, smoothstep(.15, .85, .55 * fract(iS.w * 7.7) + .45 * pl)); }
    }
    if (pic >= 0) uv = vec2(pic & 1, pic >> 1) * .5 + .002 + l * .496; return true;
}
