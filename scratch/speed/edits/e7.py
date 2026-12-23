p='src/borders.cpp'; s=open(p).read()
a="cell[ref[k].first * 2] = uint32_t(list.size()) << 8 | uint32_t(q.size());"; assert a in s
s=s.replace(a,"const size_t words = q.size() <= FEW ? 0 : q.size() > 32 ? 64 : 32; if (words) full.push_back({ref[k].first, uint32_t(list.size())}); "+a)
a="list.insert(list.end(), q.begin(), q.end()); k = e; }"; assert a in s
s=s.replace(a,"list.resize(list.size() + words); "+a+"""
    // A square with many lines says for each of its 16 parts which of them can matter there: one bit for each line, within reach on the ground (16 x 32 or 64 bits), then within reach on an upright face. edgesAt() asks only those.
    parallelFor(int(full.size()), [&](int c) {
        const uint32_t at = full[c].second, n = cell[full[c].first * 2] & 255, w = n > 32 ? 2 : 1; const vec2 o{float(X0 + int(full[c].first) % CW), float(Y0 + int(full[c].first) / CW)};
        for (uint32_t k = 0; k < n; k++) { auto& e = E[list[at + 32 * w + k]]; for (int q = 0; q < 16; q++) { const float d = toBox(e.a, e.b, o + vec2{(q & 3) * .25f, (q >> 2) * .25f}, .25f); for (int f = 0; f < 2; f++) if (d < (f ? .053f : .403f)) list[at + (f * 16 + q) * w + (k >> 5)] |= 1u << (k & 31); } }
    }, 64);""")
a="size_t most = 0, cut = 0; const size_t CAP = 40;"; assert a in s
s=s.replace(a,"size_t most = 0, cut = 0; const size_t CAP = 40, FEW = 4 /* so few are asked one by one: edges.glsl */; std::vector<std::pair<uint32_t, uint32_t>> full;")
a="void Renderer::loadEdges(World& w) {"; assert a in s
s=s.replace(a,"""static float toBox(vec2 a, vec2 b, vec2 o, float s) {      // distance from a line to a square: 0 if they touch, else between an end or a corner of one and the other
    auto near = [&](vec2 p) { return length(p - vec2{clampf(p.x, o.x, o.x + s), clampf(p.y, o.y, o.y + s)}); }; const vec2 ab = b - a; const float L2 = std::max(dot(ab, ab), 1e-8f); float best = std::min(near(a), near(b)), lo = 1e9f, hi = -1e9f;
    for (int k = 0; k < 4; k++) { const vec2 c = o + vec2{(k & 1) * s, (k >> 1) * s}, ac = c - a; best = std::min(best, length(ac - ab * clampf(dot(ac, ab) / L2, 0, 1))); const float side = ab.x * ac.y - ab.y * ac.x; lo = std::min(lo, side); hi = std::max(hi, side); }
    const bool over = std::max(a.x, b.x) >= o.x && std::min(a.x, b.x) <= o.x + s && std::max(a.y, b.y) >= o.y && std::min(a.y, b.y) <= o.y + s; return over && lo <= 0 && hi >= 0 ? 0 : best;
}
"""+a)
open(p,'w').write(s)
p='shaders/edges.glsl'; s=open(p).read()
a="// lists the ones that pass near it, so distances are exact."; 
a="""    for (int k = 0; k < n; k++) {
        int i = k0 + k, s = """; assert a in s
s=s.replace(a,"""    uint m0 = n > 31 ? 4294967295u : (1u << uint(n)) - 1u, m1 = n > 32 ? 255u : 0u;      // the lines still to ask, one bit each; where there are many, a quarter of a metre knows which are out of reach
    if (n > 4) { ivec2 q4 = ivec2(fract(p.xy - uEdR.xy) * 4.); int w = n > 32 ? 2 : 1, at = k0 + (q4.y * 4 + q4.x + (ground ? 0 : 16)) * w; m0 = texelFetch(uEdI, ivec2(at & 2047, at >> 11), 0).r; if (w == 2) m1 = texelFetch(uEdI, ivec2((at + 1) & 2047, (at + 1) >> 11), 0).r; k0 += 32 * w; }
    for (int turn = 0; turn < 40 && (m0 | m1) != 0u; turn++) {
        uint m = m0 != 0u ? m0 : m1, bit = m & (~m + 1u); int k = int(floatBitsToUint(float(bit)) >> 23) - (m0 != 0u ? 127 : 95); if (m0 != 0u) m0 ^= bit; else m1 ^= bit;      // the lowest bit set, and its number
        int i = k0 + k, s = """)
open(p,'w').write(s)
