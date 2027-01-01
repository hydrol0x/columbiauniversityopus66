// Adds the baked parts of the bounce light up for the moment that is shown (see bounce.h).
#include "inflate.h"
#include "render.h"
#include "underpass.h"
#ifdef __EMSCRIPTEN__
#include <emscripten.h>
#endif
static GLuint vol3(GLenum in, GLenum fmt, GLenum type, int x, int y, int z, const void* d) { GLuint t; glGenTextures(1, &t); glBindTexture(GL_TEXTURE_3D, t); glTexImage3D(GL_TEXTURE_3D, 0, in, x, y, z, 0, fmt, type, d); for (GLenum p : {GL_TEXTURE_MIN_FILTER, GL_TEXTURE_MAG_FILTER}) glTexParameteri(GL_TEXTURE_3D, p, GL_LINEAR); for (GLenum p : {GL_TEXTURE_WRAP_S, GL_TEXTURE_WRAP_T, GL_TEXTURE_WRAP_R}) glTexParameteri(GL_TEXTURE_3D, p, GL_CLAMP_TO_EDGE); return t; }
// In a browser the parts come one after the other: 0 this one is still away, 1 it is being unpacked, 2 it can be read
static int here(const std::string& name) {
#ifdef __EMSCRIPTEN__
    return EM_ASM_INT({ return Module.light ? Module.light(UTF8ToString($0)) : 0; }, name.c_str());
#else
    (void)name; return 2;
#endif
}
static std::string sunFile(int k) { char b[40]; snprintf(b, sizeof b, "assets/light/sun_%02d.pak", k); return b; }
static bool lightOnly(const std::string& path, Volume& v) {      // the bounce of a volume without how open its places are
    std::vector<uint8_t> b; if (!packRead(path, b) || b.size() < 48) return false; int h[3]; memcpy(h, &b[0], 12); v.nx = h[0]; v.ny = h[1]; v.nz = h[2]; memcpy(&v.org, &b[12], 12); memcpy(&v.cell, &b[24], 12); const size_t n = size_t(v.nx) * v.ny * v.nz; if (b.size() != 48 + n * 6) return false; lightOf(&b[48], n, v); return true;
}
// Under the bridge over Amsterdam Avenue the stored light of the sun is corrected for the patches of sun as they lie now (underpass.h); NODECK=1 leaves it as it is stored
static struct { GLuint tex = 0; int of[4] = {-1, -1, -1, -1}; std::vector<float> was[4]; } gDeck;
static void deckNow(const Moment& m, const int (&place)[4], const float (&share)[4]) {
    using namespace underpass; const vec2 c = sunCourse(m); const std::vector<float> now = patches(sunOf(c.x, c.y)); for (int k = 0; k < 4; k++) if (share[k] > 0 && gDeck.of[k] != place[k]) { gDeck.was[k] = patches(sunPlace(place[k])); gDeck.of[k] = place[k]; }
    const std::vector<float> f = factor(now, gDeck.was, share); std::vector<uint32_t> t(f.size()); for (size_t k = 0; k < t.size(); k++) t[k] = rgb9e5({f[k], f[k], f[k]}); if (gDeck.tex) glDeleteTextures(1, &gDeck.tex); gDeck.tex = vol3(GL_RGB9_E5, GL_RGB, GL_UNSIGNED_INT_5_9_9_9_REV, NX, NY, NZ, t.data());
}
bool Bounce::have() {
    if (found >= 0) return found; found = 0; if (getenv("NOBASIS")) return false;
#ifdef __EMSCRIPTEN__
    std::vector<uint8_t> all; int size[2]; if (!packRead(assetPath("assets/light/sun_cells.pak"), all) || all.size() < 104) return false; memcpy(size, &all[0], 8); if (size[0] < 48 || size[1] < 48 || all.size() != 8 + size_t(size[0]) + size_t(size[1])) return false;      // which places have light at all; the light itself comes a place of the sun at a time
    for (int g = 0; g < 2; g++) { Part& p = part[g]; const uint8_t* q = &all[g ? 8 + size_t(size[0]) : 8]; memcpy(p.n, q, 12); const size_t n = size_t(p.n[0]) * p.n[1] * p.n[2]; if (48 + (n + 7) / 8 > size_t(size[g])) return false; p.cell.clear(); for (size_t i = 0; i < n; i++) if (q[48 + i / 8] >> (i & 7) & 1) p.cell.push_back(uint32_t(i)); }
#else
    for (int g = 0; g < 2; g++) { Part& p = part[g]; if (!packRead(assetPath("assets/light/sun" + std::to_string(g) + ".pak"), p.raw) || p.raw.size() < 48) return false; memcpy(p.n, &p.raw[0], 12); const size_t n = size_t(p.n[0]) * p.n[1] * p.n[2]; p.at = 48 + (n / 8 / 6 + 1) * 6; p.cell.clear(); for (size_t i = 0; i < n; i++) if (p.raw[48 + i / 8] >> (i & 7) & 1) p.cell.push_back(uint32_t(i)); if (p.raw.size() != p.at + p.cell.size() * 6 * SUNS) return false;
        std::vector<uint8_t> d; for (const char* q : {"sky", "lamps"}) if (!readFile(assetPath("assets/light/gi" + std::to_string(g) + "_" + q + ".pak"), d)) return false; }
#endif
    found = 1; return true;
}
void Bounce::put(int slot, int pl) {      // one place of the sun into one of the four slots
    place[slot] = pl; float lum[256]; for (int k = 0; k < 256; k++) lum[k] = k ? std::exp2(k / 16.f - 12) : 0;
#ifdef __EMSCRIPTEN__
    std::vector<uint8_t> one; if (!packRead(assetPath(sunFile(pl)), one) || one.size() != (part[0].cell.size() + part[1].cell.size()) * 6) { place[slot] = -1; return; }
#endif
    for (int g = 0; g < 2; g++) { Part& p = part[g]; const size_t n = size_t(p.n[0]) * p.n[1] * p.n[2]; std::vector<uint32_t> B(n, 0); std::vector<uint8_t> D(n * 4, 128); 
#ifdef __EMSCRIPTEN__
        const uint8_t* q = &one[g ? part[0].cell.size() * 6 : 0];
#else
        const uint8_t* q = &p.raw[p.at + p.cell.size() * 6 * size_t(pl)];
#endif
        for (uint32_t i : p.cell) { for (int k = 0; k < 3; k++) D[i * 4 + k] = q[k]; const float s = lum[q[3]], r = q[4] / 255.f, b = q[5] / 255.f; B[i] = rgb9e5({s * r, s * std::max(0.f, 1 - r - b), s * b}); q += 6; }
        if (sunB[g][slot]) { glDeleteTextures(1, &sunB[g][slot]); glDeleteTextures(1, &sunD[g][slot]); } sunB[g][slot] = vol3(GL_RGB9_E5, GL_RGB, GL_UNSIGNED_INT_5_9_9_9_REV, p.n[0], p.n[1], p.n[2], B.data()); sunD[g][slot] = vol3(GL_RGBA8, GL_RGBA, GL_UNSIGNED_BYTE, p.n[0], p.n[1], p.n[2], D.data()); }
}
void Bounce::putBit() {
    Bit& b = bit; Part& p = part[b.g]; const size_t n = size_t(p.n[0]) * p.n[1] * p.n[2], first_ = b.g ? part[0].cell.size() * 6 : 0; if (!b.i && !b.sent) {
        if (!b.g) {
#ifdef __EMSCRIPTEN__
            if (!packRead(assetPath(sunFile(b.place)), b.one) || b.one.size() != (part[0].cell.size() + part[1].cell.size()) * 6) { b = Bit(); again = true; return; }
#else
            b.one.clear(); for (Part& q : part) { const uint8_t* a = &q.raw[q.at + q.cell.size() * 6 * size_t(b.place)]; b.one.insert(b.one.end(), a, a + q.cell.size() * 6); }
#endif
            place[b.slot] = -1; }
        b.B.assign(n, 0); b.D.assign(n * 4, 128); }
    if (b.i < p.cell.size()) {
        static float lum[256]; static const bool once = [] { for (int k = 0; k < 256; k++) lum[k] = k ? std::exp2(k / 16.f - 12) : 0; return true; }(); (void)once; const size_t to = std::min(p.cell.size(), b.i + 24000); const uint8_t* q = &b.one[first_ + b.i * 6];
        for (; b.i < to; b.i++) { const uint32_t c = p.cell[b.i]; for (int k = 0; k < 3; k++) b.D[c * 4 + k] = q[k]; const float s = lum[q[3]], r = q[4] / 255.f, l = q[5] / 255.f; b.B[c] = rgb9e5({s * r, s * std::max(0.f, 1 - r - l), s * l}); q += 6; } return; }
    GLuint& t = b.sent ? sunD[b.g][b.slot] : sunB[b.g][b.slot]; if (t) glDeleteTextures(1, &t); t = b.sent ? vol3(GL_RGBA8, GL_RGBA, GL_UNSIGNED_BYTE, p.n[0], p.n[1], p.n[2], b.D.data()) : vol3(GL_RGB9_E5, GL_RGB, GL_UNSIGNED_INT_5_9_9_9_REV, p.n[0], p.n[1], p.n[2], b.B.data());
    if (++b.sent < 2) return; b.sent = 0; b.i = 0; if (++b.g < 2) return; place[b.slot] = b.place; b = Bit(); again = true;
}
void Bounce::enter(Renderer& R) {      // the renderer has just loaded the sky's part as its own volumes
    if (!fbo) { glGenFramebuffers(1, &fbo); const uint8_t c[4] = {0, 0, 0, 255}; plain = vol3(GL_RGBA8, GL_RGBA, GL_UNSIGNED_BYTE, 1, 1, 1, c); R.pBounce = R.build("fs.vert", "bounce.frag"); }
    for (int g = 0; g < 2; g++) { still[g][0][0] = R.vol[g * 3 + 1]; still[g][0][1] = R.vol[g * 3 + 2]; const int* v = R.volN[g]; for (int k = 0; k < 3; k++) dim[g][k] = v[k];
    } pair(0, true); pair(1, true); for (int g = 0; g < 2; g++) R.vol[g * 3 + 1] = out[0][g][0], R.vol[g * 3 + 2] = out[0][g][1];
    lampsAre = 0; lampBit = -1; lampsIn(R); on = first = true; front = 0; busy = false; again = true; step(R, 1000);
}
void Bounce::pair(int k, bool there) {
    for (int g = 0; g < 2; g++) { auto& o = out[k][g]; if (there == (o[0] != 0)) continue; if (!there) { glDeleteTextures(2, o); o[0] = o[1] = 0; continue; } const int* n = dim[g]; o[0] = vol3(gCan.float32 ? GL_R11F_G11F_B10F : GL_RGBA16F, gCan.float32 ? GL_RGB : GL_RGBA, GL_HALF_FLOAT, n[0], n[1], n[2], nullptr); o[1] = vol3(GL_RGBA8, GL_RGBA, GL_UNSIGNED_BYTE, n[0], n[1], n[2], nullptr); } }
// At the start all of it at once
void Bounce::lampsSent(Renderer& R, const Volume (&v)[2], const GLuint (&t)[2][2], int whole) {
    lampsAre = 1 + whole; for (int g = 0; g < 2; g++) { for (int j = 0; j < 2; j++) { if (still[g][1][j] && still[g][1][j] != plain) glDeleteTextures(1, &still[g][1][j]); still[g][1][j] = t[g][j]; } lampFit[g][0] = 1 / (R.volInv[g].x * float(v[g].nx) * v[g].cell.x); lampFit[g][1] = 1 / (R.volInv[g].y * float(v[g].ny) * v[g].cell.y); } again = true;
}
static GLuint lampTex(const Volume& v, int j) { return j ? vol3(GL_RGBA8, GL_RGBA, GL_UNSIGNED_BYTE, v.nx, v.ny, v.nz, v.D.data()) : vol3(GL_RGB9_E5, GL_RGB, GL_UNSIGNED_INT_5_9_9_9_REV, v.nx, v.ny, v.nz, v.B.data()); }
static std::string lampFile(int g, int whole) { return g ? "assets/light/gi1_lamps.pak" : whole ? "assets/light/gi0_lamps.pak" : "assets/light/gi0_lamps_half.pak"; }
void Bounce::lampsIn(Renderer& R) {
    Volume v[2]; for (int whole = 1; whole >= 0; whole--) if (lampsAre <= whole && here(lampFile(0, whole)) == 2 && here(lampFile(1, 0)) == 2 && lightOnly(assetPath(lampFile(0, whole)), v[0]) && lightOnly(assetPath(lampFile(1, 0)), v[1])) { const GLuint t[2][2] = {{lampTex(v[0], 0), lampTex(v[0], 1)}, {lampTex(v[1], 0), lampTex(v[1], 1)}}; return lampsSent(R, v, t, whole); }
    for (int g = 0; g < 2; g++) for (int j = 0; j < 2; j++) if (!still[g][1][j]) still[g][1][j] = plain; for (int k : {1, 0}) if (here(lampFile(0, k)) == 1 || (here(lampFile(0, k)) == 2 && here(lampFile(1, 0)) == 1)) lampBit = 1;      // black until they come: they do not burn, or the page would have waited for them
}
// While somebody walks: some milliseconds of it with each picture. The whole takes a quarter of a second, and more on a slow computer. True: there is more
bool Bounce::lampsBit(Renderer& R, bool drop) {
    static struct { int whole = -1, g = 0, step = 0; std::vector<uint8_t> d, t; Inflate z; bool flat = false; Volume v[2]; GLuint tex[2][2] = {}; size_t i = 0; uint8_t was[6] = {}; } L; const double until = nowSeconds() + .003;
    auto over = [&] { for (auto& a : L.tex) for (GLuint& q : a) if (q) glDeleteTextures(1, &q), q = 0; for (auto& q : L.v) q = Volume(); std::vector<uint8_t>().swap(L.d); std::vector<uint8_t>().swap(L.t); L.whole = -1; L.g = L.step = 0; return false; };
    if (drop) return over(); if (L.whole < 0) { bool soon = false; for (int k = 1; k >= 0 && L.whole < 0; k--) if (lampsAre <= k) { const int a = here(lampFile(0, k)), b = a ? here(lampFile(1, 0)) : 0; if (a == 2 && b == 2) L.whole = k; else soon |= b > 0; } if (L.whole < 0) return soon; /* a helper of the page is still at it: asked again with the next picture */ }
    if (L.step == 0) { uint32_t h[2]; if (!readFile(assetPath(lampFile(L.g, L.whole)), L.d) || L.d.size() < 8) return over(); memcpy(h, L.d.data(), 8); if ((h[1] & 0x7fffffff) != 6 || h[0] < 48 || h[0] % 6 || h[0] > 400u << 20) return over(); L.flat = h[1] >> 31; if (L.flat) { if (L.d.size() != size_t(h[0]) + 8) return over(); L.t.swap(L.d); L.i = 0; L.step = 2; return true; } /* unpacked beside the page already (web/loader-worker.js) */ L.t.resize(h[0]); L.z.begin(&L.d[8], L.d.size() - 8, L.t.data(), L.t.size()); L.step = 1; return true; }
    if (L.step == 1) { while (L.z.step(1 << 17)) if (nowSeconds() > until) return true; if (!L.z.whole()) return over(); std::vector<uint8_t>().swap(L.d); L.i = 0; memset(L.was, 0, 6); L.step = 2; return true; }
    if (L.step == 2) {      // the same as unpack() and lightOf(), but row by row, and without the ten to forty megabytes between them
        Volume& v = L.v[L.g]; const size_t rows = (L.flat ? L.t.size() - 8 : L.t.size()) / 6; auto row = [&](size_t i, uint8_t* q) { if (L.flat) memcpy(q, &L.t[8 + i * 6], 6); else for (size_t k = 0; k < 6; k++) q[k] = L.was[k] = uint8_t(L.was[k] + L.t[k * rows + i]); };
        if (!L.i) { uint8_t b[48]; for (; L.i < 8; L.i++) row(L.i, b + L.i * 6); int h[3]; memcpy(h, b, 12); v.nx = h[0]; v.ny = h[1]; v.nz = h[2]; memcpy(&v.org, b + 12, 12); memcpy(&v.cell, b + 24, 12); if (h[0] < 1 || h[1] < 1 || h[2] < 1 || size_t(v.nx) * v.ny * v.nz != rows - 8) return over(); v.B.resize(rows - 8); v.D.resize((rows - 8) * 4); return true; }
        static float lum[256]; if (!lum[1]) for (int k = 1; k < 256; k++) lum[k] = std::exp2(k / 16.f - 12);
        while (L.i < rows) { for (const size_t end = std::min(rows, L.i + 8192); L.i < end; L.i++) { uint8_t q[6]; row(L.i, q); const size_t c = L.i - 8; for (int k = 0; k < 3; k++) v.D[c * 4 + size_t(k)] = q[k]; const float s = lum[q[3]], r = q[4] / 255.f, b = q[5] / 255.f; v.B[c] = rgb9e5({s * r, s * std::max(0.f, 1 - r - b), s * b}); } if (nowSeconds() > until) return true; }
        std::vector<uint8_t>().swap(L.t); L.step = 3; return true; }
    if (L.step < 5) { L.tex[L.g][L.step - 3] = lampTex(L.v[L.g], L.step - 3); if (++L.step == 5) { std::vector<uint32_t>().swap(L.v[L.g].B); std::vector<uint8_t>().swap(L.v[L.g].D); if (!L.g) L.g = 1, L.step = 0; } return true; }
    lampsSent(R, L.v, L.tex, L.whole); for (auto& a : L.tex) for (GLuint& q : a) q = 0; over(); return lampsAre < 2;      // half of them: perhaps the whole has come meanwhile
}
void Bounce::arrived(Renderer& R) { if (!on) return; if (lampsAre < 2) lampBit = 1; again = true; }
void Bounce::leave(Renderer& R) { if (!on) return; on = false; if (gDeck.tex) glDeleteTextures(1, &gDeck.tex), gDeck.tex = 0; lampsBit(R, true); lampBit = -1; for (int g = 0; g < 2; g++) { R.vol[g * 3 + 1] = R.vol[g * 3 + 2] = 0; for (int k = 0; k < 2; k++) for (int j = 0; j < 2; j++) { if (still[g][k][j] != plain) glDeleteTextures(1, &still[g][k][j]); glDeleteTextures(1, &out[k][g][j]); still[g][k][j] = out[k][g][j] = 0; } } }
void Bounce::aim(Renderer& R, const Moment& m, vec3 sun, vec3 sky, vec3 lamps) { (void)R; if (getenv("NOBACK")) sun = sky = lamps = {}; /* for comparisons with the tracer: the sky's own light alone */ cSun = sun * (1 / BASE_SUN); cSky = sky; cLamps = lamps * (1 / BASE_LAMPS); mom = m; const auto same = [](vec3 a, vec3 b) { return length(a - b) <= .002f * std::max(length(a), length(b)); }; const vec2 c = sunCourse(m) - sunCourse(wMom); if (first || !same(cSun, wSun) || !same(cSky, wSky) || !same(cLamps, wLamps) || std::fabs(c.x) + std::fabs(c.y) > .002f) again = true; /* or what was begun last is this very light: many ask again though nothing has changed */ }
void Bounce::begin(Renderer& R, bool whole) {
    (void)R; again = false; int id[4]; float w[4], sum = 0; sunShares(mom, id, w); bool gone[4] = {}, soon = false;
    for (int k = 0; k < 4; k++) { bool in = false; for (int s = 0; s < 4; s++) in |= place[s] == id[k]; const int h = in || w[k] <= 0 ? 2 : here(sunFile(id[k])); soon |= h == 1; gone[k] = h == 0; if (!gone[k]) sum += w[k]; }
    if (soon) { again = true; return; } if (sum <= 0 && w[0] + w[1] + w[2] + w[3] > 0 && gone[0] + gone[1] + gone[2] + gone[3]) {      // nothing of this hour is here yet: the light that is there stays; at the very start the nearest that has come stands in
        if (!first) { again = true; return; } int best = -1; float far = 9; const vec3 S = sunAt(mom); for (int k = 0; k < SUNS; k++) if (const float d = length(sunPlace(k) - S); d < far && here(sunFile(k)) == 2) far = d, best = k; if (best >= 0) id[0] = best, w[0] = sum = 1, w[1] = w[2] = w[3] = 0, gone[0] = false; } if (sum > 0) for (int k = 0; k < 4; k++) w[k] = gone[k] ? 0 : w[k] / sum;      // what is still away is a small share: the others stand in for it until it comes
    if (!whole && !first) for (int k = 0; k < 4; k++) if (w[k] > 0) {      // the next place comes in bits, into one of the four that this hour does not ask for; until it is there the light that is there stays
        bool in = false; for (int s = 0; s < 4; s++) in |= place[s] == id[k]; if (in) continue; for (int s = 0; s < 4; s++) { bool free = true; for (int j = 0; j < 4; j++) free &= w[j] <= 0 || place[s] != id[j]; if (free) { bit = Bit(); bit.slot = s; bit.place = id[k]; again = true; return; } } }
    busy = true; at = 0; wMom = mom; wSun = cSun; wSky = cSky; wLamps = cLamps; bool used[4] = {}, done[4] = {}; for (int k = 0; k < 4; k++) wShare[k] = 0;
    for (int k = 0; k < 4; k++) for (int s = 0; s < 4; s++) if (!used[s] && !done[k] && place[s] == id[k]) { used[s] = done[k] = true; wShare[s] = w[k]; }
    for (int k = 0; k < 4; k++) if (!done[k] && w[k] > 0) for (int s = 0; s < 4; s++) if (!used[s]) { put(s, id[k]); used[s] = done[k] = true; wShare[s] = w[k]; break; }
    first = false;
    static const bool off = getenv("NODECK"); if (!off) deckNow(mom, place, wShare);
}
void Bounce::step(Renderer& R, int slices) {
    if (!on) return; if (lampBit > 0 && !lampsBit(R)) lampBit = -1; if (bit.slot >= 0) { do putBit(); while (slices >= 1000 && bit.slot >= 0); if (bit.slot >= 0) return; } if (!busy) { if (!again) { if (out[1 - front][0][0] && nowSeconds() - rest > 15) pair(1 - front, false); return; } pair(1 - front, true); begin(R, slices >= 1000); if (!busy) return; } auto& p = R.pBounce; glUseProgram(p.id); glUniform4f(p.u("uShare"), wShare[0], wShare[1], wShare[2], wShare[3]); glUniform3f(p.u("uSunC"), wSun.x, wSun.y, wSun.z); glUniform3f(p.u("uSkyC"), wSky.x, wSky.y, wSky.z); glUniform3f(p.u("uLampC"), wLamps.x, wLamps.y, wLamps.z); { const vec2 c = sunCourse(mom); const vec3 d = sunOf(c.x, c.y); glUniform3f(p.u("uToSun"), d.x, d.y, d.z); static const float lit = getenv("LEAFLIT") ? float(atof(getenv("LEAFLIT"))) : getenv("NOTREEMAP") ? -1.f : .75f; glUniform1f(p.u("uLit"), lit); } const int total = dim[0][2] + dim[1][2];
    for (int last = -1; slices > 0 && at < total; at++, slices--) {
        const int g = at < dim[1][2] ? 1 : 0, z = g ? at : at - dim[1][2]; if (g != last) { last = g; static const char* nb[6] = {"uB0", "uB1", "uB2", "uB3", "uBS", "uBL"}; static const char* nd[6] = {"uD0", "uD1", "uD2", "uD3", "uDS", "uDL"}; for (int k = 0; k < 6; k++) { R.bind(k * 2, GL_TEXTURE_3D, k < 4 ? sunB[g][k] ? sunB[g][k] : plain : still[g][k - 4][0], p, nb[k]); R.bind(k * 2 + 1, GL_TEXTURE_3D, k < 4 ? sunD[g][k] ? sunD[g][k] : plain : still[g][k - 4][1], p, nd[k]); }
            R.bind(12, GL_TEXTURE_3D, R.canopy.tex[g] ? R.canopy.tex[g] : plain, p, "uLeaves"); R.bind(13, GL_TEXTURE_2D, R.texHgt, p, "uHgt"); R.bind(14, GL_TEXTURE_3D, gDeck.tex ? gDeck.tex : plain, p, "uDeck"); { using namespace underpass; glUniform3f(p.u("uDeckLo"), LO.x, LO.y, LO.z); const float on = gDeck.tex && g == 0 ? 1.f : 0.f; glUniform3f(p.u("uDeckInv"), on / (HI.x - LO.x), on / (HI.y - LO.y), on / (HI.z - LO.z)); } glUniform2f(p.u("uLampFit"), lampFit[g][0], lampFit[g][1]); const vec4 mr = R.texHgt ? R.mirR : vec4{0, 0, 0, 0}; glUniform4f(p.u("uMap"), mr.x, mr.y, mr.z, mr.w); glUniform3f(p.u("uOrg"), R.volOrg[g].x, R.volOrg[g].y, R.volOrg[g].z); glUniform3f(p.u("uSize"), 1 / R.volInv[g].x, 1 / R.volInv[g].y, 1 / R.volInv[g].z); const float cs[2] = {4, 24}; const int* n = part[g].n; const float fz = g ? 6.f / 12 : .5f; glUniform3f(p.u("uFit"), 1 / (R.volInv[g].x * float(n[0]) * cs[g]), 1 / (R.volInv[g].y * float(n[1]) * cs[g]), dim[g][2] * fz / n[2]); }
        const int b = 1 - front; glBindFramebuffer(GL_FRAMEBUFFER, fbo); glFramebufferTextureLayer(GL_FRAMEBUFFER, GL_COLOR_ATTACHMENT0, out[b][g][0], 0, z); glFramebufferTextureLayer(GL_FRAMEBUFFER, GL_COLOR_ATTACHMENT1, out[b][g][1], 0, z); const GLenum two[2] = {GL_COLOR_ATTACHMENT0, GL_COLOR_ATTACHMENT1}; glDrawBuffers(2, two); glUniform1f(p.u("uSlice"), (z + .5f) / dim[g][2]); R.pass(p, fbo, dim[g][0], dim[g][1]);
    }
    if (at >= total) { for (int c = 0; c < 3; c++) was[c] = inUse[c] > 0 && wSky[c] > 0 ? clampf(inUse[c] / wSky[c], .5f, 2.f) : 1.f; inUse = wSky; turned = true; front = 1 - front; for (int g = 0; g < 2; g++) { R.vol[g * 3 + 1] = out[front][g][0]; R.vol[g * 3 + 2] = out[front][g][1]; } busy = false; rest = nowSeconds(); }
}
