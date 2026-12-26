// Adds the baked parts of the bounce light up for the moment that is shown (see bounce.h).
#include "render.h"
static GLuint vol3(GLenum in, GLenum fmt, GLenum type, int x, int y, int z, const void* d) { GLuint t; glGenTextures(1, &t); glBindTexture(GL_TEXTURE_3D, t); glTexImage3D(GL_TEXTURE_3D, 0, in, x, y, z, 0, fmt, type, d); for (GLenum p : {GL_TEXTURE_MIN_FILTER, GL_TEXTURE_MAG_FILTER}) glTexParameteri(GL_TEXTURE_3D, p, GL_LINEAR); for (GLenum p : {GL_TEXTURE_WRAP_S, GL_TEXTURE_WRAP_T, GL_TEXTURE_WRAP_R}) glTexParameteri(GL_TEXTURE_3D, p, GL_CLAMP_TO_EDGE); return t; }
bool Bounce::have() {
    if (found >= 0) return found; found = 0; if (getenv("NOBASIS")) return false;
    for (int g = 0; g < 2; g++) { Part& p = part[g]; if (!packRead(assetPath("assets/light/sun" + std::to_string(g) + ".pak"), p.raw) || p.raw.size() < 48) return false; memcpy(p.n, &p.raw[0], 12); const size_t n = size_t(p.n[0]) * p.n[1] * p.n[2]; p.at = 48 + (n / 8 / 6 + 1) * 6; p.cell.clear(); for (size_t i = 0; i < n; i++) if (p.raw[48 + i / 8] >> (i & 7) & 1) p.cell.push_back(uint32_t(i)); if (p.raw.size() != p.at + p.cell.size() * 6 * SUNS) return false;
        std::vector<uint8_t> d; for (const char* q : {"sky", "lamps"}) if (!readFile(assetPath("assets/light/gi" + std::to_string(g) + "_" + q + ".pak"), d)) return false; }
    found = 1; return true;
}
void Bounce::put(int slot, int pl) {      // one place of the sun into one of the four slots
    place[slot] = pl; float lum[256]; for (int k = 0; k < 256; k++) lum[k] = k ? std::exp2(k / 16.f - 12) : 0;
    for (int g = 0; g < 2; g++) { Part& p = part[g]; const size_t n = size_t(p.n[0]) * p.n[1] * p.n[2]; std::vector<uint32_t> B(n, 0); std::vector<uint8_t> D(n * 4, 128); const uint8_t* q = &p.raw[p.at + p.cell.size() * 6 * size_t(pl)]; for (uint32_t i : p.cell) { for (int k = 0; k < 3; k++) D[i * 4 + k] = q[k]; const float s = lum[q[3]], r = q[4] / 255.f, b = q[5] / 255.f; B[i] = rgb9e5({s * r, s * std::max(0.f, 1 - r - b), s * b}); q += 6; }
        if (sunB[g][slot]) { glDeleteTextures(1, &sunB[g][slot]); glDeleteTextures(1, &sunD[g][slot]); } sunB[g][slot] = vol3(GL_RGB9_E5, GL_RGB, GL_UNSIGNED_INT_5_9_9_9_REV, p.n[0], p.n[1], p.n[2], B.data()); sunD[g][slot] = vol3(GL_RGBA8, GL_RGBA, GL_UNSIGNED_BYTE, p.n[0], p.n[1], p.n[2], D.data()); }
}
void Bounce::enter(Renderer& R) {      // the renderer has just loaded the sky's part as its own volumes
    if (!fbo) { glGenFramebuffers(1, &fbo); const uint8_t c[4] = {0, 0, 0, 255}; plain = vol3(GL_RGBA8, GL_RGBA, GL_UNSIGNED_BYTE, 1, 1, 1, c); R.pBounce = R.build("fs.vert", "bounce.frag"); }
    for (int g = 0; g < 2; g++) { still[g][0][0] = R.vol[g * 3 + 1]; still[g][0][1] = R.vol[g * 3 + 2]; Volume v; loadVolume(assetPath("assets/light/gi" + std::to_string(g)), "lamps", v); dim[g][0] = v.nx; dim[g][1] = v.ny; dim[g][2] = v.nz; still[g][1][0] = vol3(GL_RGB9_E5, GL_RGB, GL_UNSIGNED_INT_5_9_9_9_REV, v.nx, v.ny, v.nz, v.B.data()); still[g][1][1] = vol3(GL_RGBA8, GL_RGBA, GL_UNSIGNED_BYTE, v.nx, v.ny, v.nz, v.D.data());
    } pair(0, true); pair(1, true); for (int g = 0; g < 2; g++) R.vol[g * 3 + 1] = out[0][g][0], R.vol[g * 3 + 2] = out[0][g][1];
    on = first = true; front = 0; busy = false; again = true; step(R, 1000);
}
void Bounce::pair(int k, bool there) {
    for (int g = 0; g < 2; g++) { auto& o = out[k][g]; if (there == (o[0] != 0)) continue; if (!there) { glDeleteTextures(2, o); o[0] = o[1] = 0; continue; } const int* n = dim[g]; o[0] = vol3(gCan.float32 ? GL_R11F_G11F_B10F : GL_RGBA16F, gCan.float32 ? GL_RGB : GL_RGBA, GL_HALF_FLOAT, n[0], n[1], n[2], nullptr); o[1] = vol3(GL_RGBA8, GL_RGBA, GL_UNSIGNED_BYTE, n[0], n[1], n[2], nullptr); } }
void Bounce::leave(Renderer& R) { if (!on) return; on = false; for (int g = 0; g < 2; g++) { R.vol[g * 3 + 1] = R.vol[g * 3 + 2] = 0; for (int k = 0; k < 2; k++) for (int j = 0; j < 2; j++) { glDeleteTextures(1, &still[g][k][j]); glDeleteTextures(1, &out[k][g][j]); still[g][k][j] = out[k][g][j] = 0; } } }
void Bounce::aim(Renderer& R, const Moment& m, vec3 sun, vec3 sky, vec3 lamps) { (void)R; if (getenv("NOBACK")) sun = sky = lamps = {}; /* for comparisons with the tracer: the sky's own light alone */ cSun = sun * (1 / BASE_SUN); cSky = sky; cLamps = lamps * (1 / BASE_LAMPS); mom = m; again = true; }
void Bounce::begin(Renderer& R) {
    (void)R; again = false; busy = true; at = 0; wSun = cSun; wSky = cSky; wLamps = cLamps; int id[4]; float w[4]; sunShares(mom, id, w); bool used[4] = {}, done[4] = {}; for (int k = 0; k < 4; k++) wShare[k] = 0;
    for (int k = 0; k < 4; k++) for (int s = 0; s < 4; s++) if (!used[s] && !done[k] && place[s] == id[k]) { used[s] = done[k] = true; wShare[s] = w[k]; }
    for (int k = 0; k < 4; k++) if (!done[k]) for (int s = 0; s < 4; s++) if (!used[s]) { put(s, id[k]); used[s] = done[k] = true; wShare[s] = w[k]; break; }
}
void Bounce::step(Renderer& R, int slices) {
    if (!on) return; if (!busy) { if (!again) { if (out[1 - front][0][0] && nowSeconds() - rest > 15) pair(1 - front, false); return; } pair(1 - front, true); begin(R); } auto& p = R.pBounce; glUseProgram(p.id); glUniform4f(p.u("uShare"), wShare[0], wShare[1], wShare[2], wShare[3]); glUniform3f(p.u("uSunC"), wSun.x, wSun.y, wSun.z); glUniform3f(p.u("uSkyC"), wSky.x, wSky.y, wSky.z); glUniform3f(p.u("uLampC"), wLamps.x, wLamps.y, wLamps.z); { const vec2 c = sunCourse(mom); const vec3 d = sunOf(c.x, c.y); glUniform3f(p.u("uToSun"), d.x, d.y, d.z); static const float lit = getenv("LEAFLIT") ? float(atof(getenv("LEAFLIT"))) : getenv("NOTREEMAP") ? -1.f : .75f; glUniform1f(p.u("uLit"), lit); } const int total = dim[0][2] + dim[1][2];
    for (int last = -1; slices > 0 && at < total; at++, slices--) {
        const int g = at < dim[1][2] ? 1 : 0, z = g ? at : at - dim[1][2]; if (g != last) { last = g; static const char* nb[6] = {"uB0", "uB1", "uB2", "uB3", "uBS", "uBL"}; static const char* nd[6] = {"uD0", "uD1", "uD2", "uD3", "uDS", "uDL"}; for (int k = 0; k < 6; k++) { R.bind(k * 2, GL_TEXTURE_3D, k < 4 ? sunB[g][k] : still[g][k - 4][0], p, nb[k]); R.bind(k * 2 + 1, GL_TEXTURE_3D, k < 4 ? sunD[g][k] : still[g][k - 4][1], p, nd[k]); }
            R.bind(12, GL_TEXTURE_3D, R.canopy.tex[g] ? R.canopy.tex[g] : plain, p, "uLeaves"); R.bind(13, GL_TEXTURE_2D, R.texHgt, p, "uHgt"); const vec4 mr = R.texHgt ? R.mirR : vec4{0, 0, 0, 0}; glUniform4f(p.u("uMap"), mr.x, mr.y, mr.z, mr.w); glUniform3f(p.u("uOrg"), R.volOrg[g].x, R.volOrg[g].y, R.volOrg[g].z); glUniform3f(p.u("uSize"), 1 / R.volInv[g].x, 1 / R.volInv[g].y, 1 / R.volInv[g].z); const float cs[2] = {4, 24}; const int* n = part[g].n; const float fz = g ? 6.f / 12 : .5f; glUniform3f(p.u("uFit"), 1 / (R.volInv[g].x * float(n[0]) * cs[g]), 1 / (R.volInv[g].y * float(n[1]) * cs[g]), dim[g][2] * fz / n[2]); }
        const int b = 1 - front; glBindFramebuffer(GL_FRAMEBUFFER, fbo); glFramebufferTextureLayer(GL_FRAMEBUFFER, GL_COLOR_ATTACHMENT0, out[b][g][0], 0, z); glFramebufferTextureLayer(GL_FRAMEBUFFER, GL_COLOR_ATTACHMENT1, out[b][g][1], 0, z); const GLenum two[2] = {GL_COLOR_ATTACHMENT0, GL_COLOR_ATTACHMENT1}; glDrawBuffers(2, two); glUniform1f(p.u("uSlice"), (z + .5f) / dim[g][2]); R.pass(p, fbo, dim[g][0], dim[g][1]);
    }
    if (at >= total) { front = 1 - front; for (int g = 0; g < 2; g++) { R.vol[g * 3 + 1] = out[front][g][0]; R.vol[g * 3 + 2] = out[front][g][1]; } busy = false; rest = nowSeconds(); }
}
