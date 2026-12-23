struct Bump { float z, a, r, h; };      // knots and old pruning scars on the trunk: height, angle, reach, swelling
static uint8_t enc(float r) { return uint8_t(clampf(std::sqrt(r / .6f) * 255 + .5f, 1, 255)); }
static void tubeV(Mesh& m, const Seg& s, int sides, int nodes, const Habit& h, float flare, const std::vector<Bump>& bumps, float fat = 1) {
    int n = int(s.p.size()), c = std::max(1, std::min(n - 1, nodes)); std::vector<int> ix; for (int k = 0; k <= c; k++) ix.push_back(k * (n - 1) / c); vec3 u{1, 0, 0}; float vv = 0; uint32_t base = uint32_t(m.v.size()); int rep = std::max(1, int(2 * PI * s.r[0] / 1.2f + .5f)); const float wd[5] = {0, .07f, .28f, .5f, .7f}, wind = s.stub ? 0 : wd[s.level]; bool pl = h.bark == M_BARK_PLANE;
    for (size_t k = 0; k < ix.size(); k++) {
        vec3 a = s.p[ix[k ? k - 1 : 0]], b = s.p[ix[std::min(k + 1, ix.size() - 1)]], p = s.p[ix[k]], d = normalize(b - a); u = normalize(u - d * dot(u, d) + vec3{1e-5f, 0, 1e-5f}); vec3 w = cross(d, u); if (k) vv += length(p - s.p[ix[k - 1]]); float r = s.r[ix[k]] * fat; float inner = clampf(.55f + .45f * length(vec2{p.x, p.y}) / (h.R * .8f) + .35f * clampf(1 - p.z / h.base, 0, 1), .55f, 1);
        float f = smoothstep(.040f, .010f, s.r[ix[k]]), up = pl ? mixf(.74f, 1.10f, smoothstep(.5f, 5.5f, p.z)) : mixf(1.f, .86f, smoothstep(1.5f, 5, p.z)); Tint t{uint8_t(std::min(255.f, mixf(h.bt.r * up, h.tt.r, f))), uint8_t(std::min(255.f, mixf(h.bt.g * up, h.tt.g, f))), uint8_t(std::min(255.f, mixf(h.bt.b * up * (pl ? mixf(.90f, 1.f, smoothstep(.5f, 5, p.z)) : 1), h.tt.b, f)))};
        for (int j = 0; j <= sides; j++) {
            float a1 = 2 * PI * (j % sides) / sides; vec3 e = u * std::cos(a1) + w * std::sin(a1); float rr = r; if (s.level == 0) { float z = clampf(1 - p.z / .9f, 0, 1.3f); rr *= 1 + flare * z * z * z * (1 + .5f * std::cos(a1 * 5 + 1.3f)) + .045f * std::sin(a1 * 3 + p.z * .7f) + .03f * std::sin(a1 * 7 - p.z * 1.9f); for (auto& q : bumps) { float da = std::remainder(a1 - q.a, 2 * PI) * r, dz = p.z - q.z; rr += q.h * std::exp(-(da * da + dz * dz) / (q.r * q.r)); } }
            Vtx v{}; v.p = p + e * rr; v.n = packN(e); v.u = 1.2f * rep * j / sides; v.v = vv; v.c[0] = t.r; v.c[1] = t.g; v.c[2] = t.b; v.mat = uint8_t(h.bark); v.ex[0] = 128; v.ex[1] = uint8_t(wind * 255); v.ex[2] = uint8_t(inner * 255); v.ex[3] = enc(r); m.v.push_back(v);
        }
    }
    for (size_t k = 0; k + 1 < ix.size(); k++) for (int j = 0; j < sides; j++) { uint32_t a = base + uint32_t(k * (sides + 1) + j), b = a + 1, q = a + sides + 1, d = q + 1; for (uint32_t i : {a, b, d, a, d, q}) m.i.push_back(i); }
    if (s.stub) { uint32_t a = base + uint32_t((ix.size() - 1) * (sides + 1)); for (int j = 1; j + 1 < sides; j++) for (uint32_t i : {a, a + j, a + j + 1}) m.i.push_back(i); }
}
