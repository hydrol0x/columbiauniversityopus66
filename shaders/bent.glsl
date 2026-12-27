// Trees that would reach into a house come to rest softly before its walls (src/tree_walls.cpp, bentBy() there says the same). q: from the foot of the tree in the world's directions; h: -(2 + code), two planes of twelve bits, angle and distance
vec2 bent(vec2 q, float h) {
    int code = int(-h - 1.5); for (int k = 0; k < 2; k++) { int c = k == 0 ? code & 4095 : code >> 12; float d = float(c >> 6) * .2; if (d <= 0.) continue; float t = float(c & 63) * .09817477, soft = min(2.8, d * .62), a = d - soft; vec2 n = vec2(cos(t), sin(t)); float x = dot(q, n); if (x > a) q += n * (a + soft * (1. - exp(-(x - a) / soft)) - x); }
    return q;
}
