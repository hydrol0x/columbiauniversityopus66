// Rain and snow as they are drawn. Four steps, none of which runs in dry weather:
//   overhead()  a map of depth seen the way the rain falls: what lies under a roof stays dry. Drawn again when the eye has gone 8 m or the wind has turned.
//   soak()      one pass over the picture before it is lit: wet, puddles, snow (shaders/soak.frag).
//   fall()      drops, flakes and splashes, laid over the picture after the frames have been put together (taa.frag would smear them) and before the camera's curve (shaders/fall.vert).
#include "fall.h"
#include "lists.h"
#include "meter.h"
#include "render.h"
static const float SIDE = 96, REACH = 220;
static vec3 heading(const WeatherNow& w) { const float down = w.snow > w.rain ? 1.15f : 7.f, t = std::min(.62f, w.mean * .9f / down); return normalize(vec3{std::cos(w.blow) * t, std::sin(w.blow) * t, -1}); }
void Renderer::loadGround(const std::vector<uint8_t>& mat, const std::vector<uint8_t>& kerb, const std::vector<float>& lev, const std::vector<float>& z, int w, int h) {      // from silt.cpp: what kind of ground, and how deep water can stand there
    std::vector<uint8_t> px(mat.size() * 2); for (size_t k = 0; k < mat.size(); k++) { const int m = mat[k]; px[k * 2] = m == 255 && !kerb[k] ? 0 : kerb[k] || m == M_STEP || m == M_STEPPINK ? 3 : softMat(m) ? 1 : m == M_ASPHALT ? 2 : 4; px[k * 2 + 1] = uint8_t(255 * clampf((lev[k] - z[k]) / .03f, 0, 1)); }
    glGenTextures(1, &falls.ground); glBindTexture(GL_TEXTURE_2D, falls.ground); glPixelStorei(GL_UNPACK_ALIGNMENT, 1); glTexImage2D(GL_TEXTURE_2D, 0, GL_RG8, w, h, 0, GL_RG, GL_UNSIGNED_BYTE, px.data()); glPixelStorei(GL_UNPACK_ALIGNMENT, 4); for (GLenum p : {GL_TEXTURE_MIN_FILTER, GL_TEXTURE_MAG_FILTER}) glTexParameteri(GL_TEXTURE_2D, p, GL_NEAREST); for (GLenum p : {GL_TEXTURE_WRAP_S, GL_TEXTURE_WRAP_T}) glTexParameteri(GL_TEXTURE_2D, p, GL_CLAMP_TO_EDGE);
}
bool Renderer::unsettled() const { const auto& w = weatherNow(); return !idPass && (w.wet > 0 || w.cover > 0 || w.rain > .01f || w.snow > .01f); }
void Renderer::overhead(const Camera& cam) {
    if (!unsettled()) return; auto& f = falls; const int N = web ? 1024 : 2048;
    if (!f.map) { glGenTextures(1, &f.map); glBindTexture(GL_TEXTURE_2D, f.map); glTexImage2D(GL_TEXTURE_2D, 0, GL_DEPTH_COMPONENT32F, N, N, 0, GL_DEPTH_COMPONENT, GL_FLOAT, nullptr); for (GLenum p : {GL_TEXTURE_MIN_FILTER, GL_TEXTURE_MAG_FILTER}) glTexParameteri(GL_TEXTURE_2D, p, GL_NEAREST); for (GLenum p : {GL_TEXTURE_WRAP_S, GL_TEXTURE_WRAP_T}) glTexParameteri(GL_TEXTURE_2D, p, GL_CLAMP_TO_EDGE);
        f.fMap = fbo({}, f.map); ownedF.pop_back(); f.soak = build("fs.vert", "soak.frag"); f.drops = build("fall.vert", "fall.frag"); f.ok = false; }
    const vec3 dir = heading(weatherNow()); const vec3 c = cam.p + cam.dir() * 14.f; if (f.ok && dot(dir, f.dir) > .9985f && length(vec2{c.x - f.at.x, c.y - f.at.y}) < 8 && std::fabs(c.z - f.at.z) < 25) return;
    f.ok = true; f.dir = dir; f.at = c; const mat4 v = lookDir({0, 0, 0}, dir, {0, 1, 0}); const vec4 q = v * vec4{c.x, c.y, c.z, 1}; const float tx = SIDE / N, x = std::floor(q.x / tx) * tx, y = std::floor(q.y / tx) * tx, r = SIDE / 2; f.m = ortho(x - r, x + r, y - r, y + r, -q.z - REACH * .7f, -q.z + REACH * .3f) * v; f.mi = inverse(f.m);
    vec4 pl[6]; frustum(f.m, pl); auto& L = f.list; L.runs.clear(); L.pick.clear(); for (auto& o : cells) if (seen(pl, o.lo, o.hi)) for (int i = o.first; i < o.last; i++) if (seen(pl, chunks[size_t(i)].lo, chunks[size_t(i)].hi)) L.runs.add(chunks[size_t(i)]);
    const int keep = crowns; crowns = 0; choose(L.pick, pl, cam.p, 1.2f, true, 400.f); crowns = keep; arrange(L, L.pick, nullptr); List* mine = &L; send(&mine, 1, f.dyn);
    glBindFramebuffer(GL_FRAMEBUFFER, f.fMap); glViewport(0, 0, N, N); glEnable(GL_DEPTH_TEST); glDepthMask(GL_TRUE); glDepthFunc(GL_LEQUAL); glClear(GL_DEPTH_BUFFER_BIT); glEnable(GL_POLYGON_OFFSET_FILL); glPolygonOffset(1.f, 2.f); glUseProgram(pShS.id); glUniformMatrix4fv(pShS.u("uLVP"), 1, 0, f.m.m); glDisable(GL_CULL_FACE); glBindVertexArray(vaoS); drawRuns(L.runs);
    drawInst(L, pShI, [&](Prog& p) { glUniformMatrix4fv(p.u("uLVP"), 1, 0, f.m.m); if (&p == &pShI[2]) bind(0, GL_TEXTURE_2D_ARRAY, texLeaf, p, "uLeaf"); }); glDisable(GL_POLYGON_OFFSET_FILL); glEnable(GL_CULL_FACE);
}
void Renderer::rainUniforms(Prog& p, int unit) {
    auto& f = falls; bind(unit, GL_TEXTURE_2D, f.map, p, "uRain"); bind(unit + 1, GL_TEXTURE_2D, texHgt, p, "uHgt"); glUniformMatrix4fv(p.u("uRainM"), 1, 0, f.m.m); glUniform4f(p.u("uMap"), mirR.x, mirR.y, mirR.z, mirR.w); glUniform4f(p.u("uDown"), f.dir.x, f.dir.y, f.dir.z, REACH);
}
void Renderer::soak() {
    const auto& w = weatherNow(); falls.on = unsettled() && (w.wet > 0 || w.cover > 0); if (!falls.on) return; auto& f = falls;
    if (!f.a.id) { f.a = target(GL_RGBA8, rw, rh, GL_RGBA, GL_UNSIGNED_BYTE, false); f.b = target(GL_RGB10_A2, rw, rh, GL_RGBA, GL_UNSIGNED_INT_2_10_10_10_REV, false); f.fSoak = fbo({f.a, f.b}); }
    Prog& p = f.soak; glUseProgram(p.id); bind(0, GL_TEXTURE_2D, g0.id, p, "uG0"); bind(1, GL_TEXTURE_2D, g1.id, p, "uG1"); bind(2, GL_TEXTURE_2D, g2.id, p, "uG2"); bind(3, GL_TEXTURE_2D, depth.id, p, "uDepth"); bind(4, GL_TEXTURE_2D, texGz, p, "uGz"); bind(5, GL_TEXTURE_2D, texSilt, p, "uSilt"); bind(6, GL_TEXTURE_2D, f.ground, p, "uGround"); rainUniforms(p, 7); glUniform4f(p.u("uGzR"), gzR.x, gzR.y, gzR.z, gzR.w); glUniform4f(p.u("uSiltR"), slR.x, slR.y, slR.z, slR.w);
    glDisable(GL_DEPTH_TEST); glDisable(GL_CULL_FACE); pass(p, f.fSoak, rw, rh, true); std::swap(g0, f.a); std::swap(g1, f.b);      // what comes after reads the wet ones; soaked() puts them back
}
void Renderer::soaked() { if (falls.on) { std::swap(g0, falls.a); std::swap(g1, falls.b); falls.on = false; } }
void Renderer::fall(const Camera& cam, float dt) {
    const auto& w = weatherNow(); auto& f = falls; if (idPass || (w.rain <= .01f && w.snow <= .01f) || !f.map) return; const float wx = std::cos(w.blow) * w.wind, wy = std::sin(w.blow) * w.wind; const bool still_ = accum >= 0; if (paused) dt = 0; (void)cam;
    vec3 vr[4], vs[4]; for (int c = 0; c < 4; c++) { const float mm = 1.4f + .9f * c; vr[c] = {wx * .92f, wy * .92f, -(9.65f - 10.3f * std::exp(-.6f * mm))}; vs[c] = {wx * .95f, wy * .95f, -(.75f + .22f * c)}; f.offR[c] = f.offR[c] + vr[c] * dt; f.offS[c] = f.offS[c] + vs[c] * dt; for (auto* o : {&f.offR[c], &f.offS[c]}) { o->x = std::fmod(o->x, 5040.f); o->y = std::fmod(o->y, 5040.f); o->z = std::fmod(o->z, 5040.f); } }      // 5040 m: a whole number of boxes of every size
    if (still_ && !last) return;
    Prog& p = f.drops; glUseProgram(p.id); bind(0, GL_TEXTURE_2D, depth.id, p, "uDepth"); bind(1, GL_TEXTURE_2D, texLights, p, "uLights"); bind(2, GL_TEXTURE_2D, texLG, p, "uLG"); rainUniforms(p, 3); glUniformMatrix4fv(p.u("uRainI"), 1, 0, f.mi.m); glUniform2f(p.u("uOutSize"), float(hw), float(hh));
    glBindFramebuffer(GL_FRAMEBUFFER, fHist[hi]); glViewport(0, 0, hw, hh); glDisable(GL_DEPTH_TEST); glDisable(GL_CULL_FACE); glEnable(GL_BLEND); glBlendFuncSeparate(GL_ONE, GL_ONE_MINUS_SRC_ALPHA, GL_ZERO, GL_ONE); glBindVertexArray(vaoE);
    auto box = [&](int kind, float side, float each, float n, const vec3* off, const vec3* v) { const int k = int(n); if (k < 1) return; glUniform1i(p.u("uKind"), kind); glUniform4f(p.u("uBox"), side, each, 1 / 70.f, 0); if (off) { glUniform3fv(p.u("uOff"), 4, &off[0].x); glUniform3fv(p.u("uVel"), 4, &v[0].x); } glDrawArraysInstanced(GL_TRIANGLE_STRIP, 0, 4, k); gMeter.draws++; gMeter.tris += k * 2; };
    const float less = web ? .5f : 1; if (w.rain > .01f) { const float s = std::sqrt(w.rain / 20) * less; box(0, 9, 1, 9000 * s, f.offR, vr); box(0, 28, 1.6f, 14000 * s, f.offR, vr); box(0, 84, 3.2f, 14000 * s, f.offR, vr); if (w.rain > .8f) box(2, 26, 1, 9000 * std::min(1.2f, w.rain / 18) * less, nullptr, nullptr); }
    if (w.snow > .01f) { const float s = std::pow(w.snow / 4, .7f) * less; box(1, 9, 1, 9000 * s, f.offS, vs); box(1, 28, 1.5f, 20000 * s, f.offS, vs); box(1, 84, 3, 24000 * s, f.offS, vs); }
    glDisable(GL_BLEND);
}
