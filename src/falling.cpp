// Rain and snow as they are drawn. Four steps, none of which runs in dry weather:
//   overhead()  a map of depth seen the way the rain falls: what lies under a roof stays dry. Drawn again when the eye has gone 8 m or the wind has turned.
//   soak()      one pass over the picture before it is lit: wet, puddles, snow (shaders/soak.frag).
//   fall()      drops, flakes and splashes, laid over the picture after the frames have been put together (taa.frag would smear them) and before the camera's curve (shaders/fall.vert).
#include "fall.h"
#include "lists.h"
#include "meter.h"
#include "distant.h"
#include "render.h"
static const float SIDE = 96, REACH = 220;
static vec3 heading(const WeatherNow& w) { const float down = w.snow > w.rain ? 1.15f : 7.f, t = std::min(w.snow > w.rain || w.rain <= .01f ? .22f : .45f, w.mean * .9f / down);      /* gusts and eddies carry it under what a steady wind would leave dry */ return normalize(vec3{std::cos(w.blow) * t, std::sin(w.blow) * t, -1}); }
void Renderer::loadGround(const std::vector<uint8_t>& mat, const std::vector<uint8_t>& kerb, const std::vector<float>& lev, const std::vector<float>& z, int w, int h) {      // from silt.cpp: what kind of ground, and how deep water can stand there
    std::vector<uint8_t> px(mat.size() * 2); for (size_t k = 0; k < mat.size(); k++) { const int m = mat[k]; px[k * 2] = m == 255 && !kerb[k] ? 0 : kerb[k] || m == M_STEP || m == M_STEPPINK ? 3 : softMat(m) ? 1 : m == M_ASPHALT ? 2 : 4; { const int i = int(k % size_t(w)), j = int(k / size_t(w)); const float x = slR.x + .5f * i, y = slR.y + .5f * j; if (px[k * 2] >= 2 && x > 80 && x < 118 && y > -182 && y < -153.5f && m != M_PLAZABRICK && m != M_HERRINGBONE && m != M_BRICK_RED) px[k * 2] = 1; }      /* the court with the tables is not shovelled (feb21, 1376 s) */ px[k * 2 + 1] = uint8_t(255 * clampf((lev[k] - z[k]) / .03f, 0, 1)); }
    glGenTextures(1, &falls.ground); glBindTexture(GL_TEXTURE_2D, falls.ground); glPixelStorei(GL_UNPACK_ALIGNMENT, 1); glTexImage2D(GL_TEXTURE_2D, 0, GL_RG8, w, h, 0, GL_RG, GL_UNSIGNED_BYTE, px.data()); glPixelStorei(GL_UNPACK_ALIGNMENT, 4); for (GLenum p : {GL_TEXTURE_MIN_FILTER, GL_TEXTURE_MAG_FILTER}) glTexParameteri(GL_TEXTURE_2D, p, GL_NEAREST); for (GLenum p : {GL_TEXTURE_WRAP_S, GL_TEXTURE_WRAP_T}) glTexParameteri(GL_TEXTURE_2D, p, GL_CLAMP_TO_EDGE);
    // how thick snow lies on lawns and beds, 1 = as deep as it fell: nothing at the rim, and along some of the walks a bank two or three times as thick
    const size_t N = mat.size(); std::vector<float> d(N), t(N * 2); for (size_t k = 0; k < N; k++) d[k] = px[k * 2] == 1 ? 99.f : 0.f; const size_t gw = size_t(w); auto pull = [&](size_t k, size_t a, float s) { d[k] = std::min(d[k], d[a] + s); };
    for (size_t j = 1; j + 1 < size_t(h); j++) for (size_t i = 1; i + 1 < gw; i++) { const size_t k = j * gw + i; pull(k, k - 1, .5f); pull(k, k - gw, .5f); pull(k, k - gw - 1, .7071f); pull(k, k - gw + 1, .7071f); }
    for (size_t j = size_t(h) - 2; j; j--) for (size_t i = gw - 2; i; i--) { const size_t k = j * gw + i; pull(k, k + 1, .5f); pull(k, k + gw, .5f); pull(k, k + gw + 1, .7071f); pull(k, k + gw - 1, .7071f); }
    auto hash = [](int x, int y) { uint32_t n = uint32_t(x) * 374761393u + uint32_t(y) * 668265263u; n = (n ^ (n >> 13)) * 1274126177u; return float((n ^ (n >> 16)) & 0xffff) / 65535.f; }; auto noise = [&](float x, float y) { const int i = int(std::floor(x)), j = int(std::floor(y)); const float u = smoothstep(0, 1, x - i), v = smoothstep(0, 1, y - j); return mixf(mixf(hash(i, j), hash(i + 1, j), u), mixf(hash(i, j + 1), hash(i + 1, j + 1), u), v); };
    for (size_t j = 0; j < size_t(h); j++) for (size_t i = 0; i < gw; i++) { const size_t k = j * gw + i; float a = 0; if (d[k] > 0) { const float x = i * .5f, y = j * .5f, wx = slR.x + x, wy = slR.y + y, some = wx > 80 && wx < 118 && wy > -182 && wy < -153 ? 0.f : smoothstep(.30f, .66f, noise(x / 6, y / 6)); const vec2 p1{wx + 39.5f, wy + 97.5f}, p2{wx + 33.5f, wy + 95.f}; const float heap = std::exp(-dot(p1, p1) / 5.f) + .8f * std::exp(-dot(p2, p2) / 7.f) /* where the ploughs left it (feb21, 178 s) */; a = smoothstep(.2f, 1.1f, d[k]) + 5 * heap * smoothstep(.2f, 1.4f, d[k]) + 3.7f * some * smoothstep(.2f, 1.5f, d[k]) * smoothstep(4.2f, 1.7f, d[k]) * (.40f + .9f * noise(x / 2.1f + 40, y / 2.1f)); } t[k * 2] = z[k]; t[k * 2 + 1] = a; }
    for (int turn = 0; turn < 3; turn++) { std::vector<float> was = t; for (size_t j = 1; j + 1 < size_t(h); j++) for (size_t i = 1; i + 1 < gw; i++) { const size_t k = j * gw + i; if (px[k * 2] == 1) continue; float a = 0; int n = 0; for (int y = -1; y < 2; y++) for (int x = -1; x < 2; x++) { const size_t e = size_t(long(k) + y * long(gw) + x); if (px[e * 2] == 1 || (turn && was[e * 2 + 1] < 0)) { a += was[e * 2]; n++; } } if (n && was[k * 2 + 1] >= 0) { t[k * 2] = a / float(n); t[k * 2 + 1] = -1; } } }      // the height of the lawn goes on past its rim, so that the skin does not climb up a wall or drop to the street
    for (size_t k = 0; k < N; k++) t[k * 2 + 1] = std::max(0.f, t[k * 2 + 1]);
    glGenTextures(1, &falls.thick); glBindTexture(GL_TEXTURE_2D, falls.thick); glTexImage2D(GL_TEXTURE_2D, 0, GL_RG16F, w, h, 0, GL_RG, GL_FLOAT, t.data()); for (GLenum p : {GL_TEXTURE_MIN_FILTER, GL_TEXTURE_MAG_FILTER}) glTexParameteri(GL_TEXTURE_2D, p, GL_LINEAR); for (GLenum p : {GL_TEXTURE_WRAP_S, GL_TEXTURE_WRAP_T}) glTexParameteri(GL_TEXTURE_2D, p, GL_CLAMP_TO_EDGE);
}
bool Renderer::unsettled() const { const auto& w = weatherNow(); return !idPass && (w.wet > 0 || w.cover > 0 || w.rain > .01f || w.snow > .01f); }
void Renderer::overhead(const Camera& cam) {
    if (!unsettled()) return; auto& f = falls; const int N = web ? 1024 : 2048;
    if (!f.map) { glGenTextures(1, &f.map); glBindTexture(GL_TEXTURE_2D, f.map); glTexImage2D(GL_TEXTURE_2D, 0, GL_DEPTH_COMPONENT32F, N, N, 0, GL_DEPTH_COMPONENT, GL_FLOAT, nullptr); for (GLenum p : {GL_TEXTURE_MIN_FILTER, GL_TEXTURE_MAG_FILTER}) glTexParameteri(GL_TEXTURE_2D, p, GL_NEAREST); for (GLenum p : {GL_TEXTURE_WRAP_S, GL_TEXTURE_WRAP_T}) glTexParameteri(GL_TEXTURE_2D, p, GL_CLAMP_TO_EDGE);
        f.fMap = fbo({}, f.map); ownedF.pop_back(); f.soak = build("fs.vert", "soak.frag"); f.drops = build("fall.vert", "fall.frag"); f.ok = false; }
    const vec3 dir = heading(weatherNow()); const vec3 c = cam.p + cam.dir() * 14.f; if (f.ok && dot(dir, f.dir) > .9985f && length(vec2{c.x - f.at.x, c.y - f.at.y}) < 8 && std::fabs(c.z - f.at.z) < 25) return;
    f.ok = true; f.dir = dir; f.at = c; const mat4 v = lookDir({0, 0, 0}, dir, {0, 1, 0}); const vec4 q = v * vec4{c.x, c.y, c.z, 1}; const float tx = SIDE / N, x = std::floor(q.x / tx) * tx, y = std::floor(q.y / tx) * tx, r = SIDE / 2; f.m = ortho(x - r, x + r, y - r, y + r, -q.z - REACH * .7f, -q.z + REACH * .3f) * v; f.mi = inverse(f.m);
    vec4 pl[6]; frustum(f.m, pl); auto& L = f.list; L.runs.clear(); L.pick.clear(); for (auto& o : cells) if (seen(pl, o.lo, o.hi)) for (int i = o.first; i < o.last; i++) if (seen(pl, chunks[size_t(i)].lo, chunks[size_t(i)].hi)) L.runs.add(chunks[size_t(i)]);
    const int keep = crowns; crowns = 3; choose(L.pick, pl, cam.p, 1.2f, true, 400.f); standing(L.pick); crowns = keep; arrange(L, L.pick, nullptr); List* mine = &L; send(&mine, 1, f.dyn);
    glBindFramebuffer(GL_FRAMEBUFFER, f.fMap); glViewport(0, 0, N, N); glEnable(GL_DEPTH_TEST); glDepthMask(GL_TRUE); glDepthFunc(GL_LEQUAL); glClear(GL_DEPTH_BUFFER_BIT); glEnable(GL_POLYGON_OFFSET_FILL); glPolygonOffset(1.f, 2.f); glUseProgram(pShS.id); glUniformMatrix4fv(pShS.u("uLVP"), 1, 0, f.m.m); glUniform1i(pShS.u("uTable"), Slabs::TABLE); glDisable(GL_CULL_FACE); glBindVertexArray(vaoS); drawRuns(L.runs, squares.get()); Distant::cast(*this, f.m.m, pl, -1);
    drawInst(L, pShI, [&](Prog& p) { glUniformMatrix4fv(p.u("uLVP"), 1, 0, f.m.m); if (&p == &pShI[2]) bind(0, GL_TEXTURE_2D_ARRAY, texLeaf, p, "uLeaf"); }); glDisable(GL_POLYGON_OFFSET_FILL); glEnable(GL_CULL_FACE);
}
void Renderer::lying(const Camera& cam) {
    auto& f = falls; if (idPass || weatherNow().depth < .06f || !f.thick) return; if (!f.lying.id) f.lying = build("lying.vert", "lying.frag"); Prog& p = f.lying; glUseProgram(p.id); bind(0, GL_TEXTURE_2D, f.thick, p, "uThick"); glUniform4f(p.u("uSiltR"), slR.x, slR.y, slR.z, slR.w); glBindVertexArray(vaoE); glDisable(GL_CULL_FACE); const int n = 256;
    for (float s : {.15f, .60f}) { const float g = s * 4; glUniform4f(p.u("uNet"), std::floor(cam.p.x / g) * g, std::floor(cam.p.y / g) * g, s, s < .5f ? float(n) : -float(n)); glDrawArraysInstanced(GL_TRIANGLE_STRIP, 0, 2 * (n + 1), n); gMeter.draws++; gMeter.tris += 2 * n * n; } glEnable(GL_CULL_FACE);
}
void Renderer::rainUniforms(Prog& p, int unit) {
    auto& f = falls; bind(unit, GL_TEXTURE_2D, f.map, p, "uRain"); bind(unit + 1, GL_TEXTURE_2D, texHgt, p, "uHgt"); glUniformMatrix4fv(p.u("uRainM"), 1, 0, f.m.m); glUniform4f(p.u("uMap"), mirR.x, mirR.y, mirR.z, mirR.w); glUniform4f(p.u("uDown"), f.dir.x, f.dir.y, f.dir.z, REACH);
}
void Renderer::soak() {
    const auto& w = weatherNow(); falls.on = unsettled() && (w.wet > 0 || w.cover > 0); if (!falls.on) return; auto& f = falls;
    if (!f.a.id) { f.a = target(GL_RGBA8, rw, rh, GL_RGBA, GL_UNSIGNED_BYTE, false); f.b = target(GL_RGB10_A2, rw, rh, GL_RGBA, GL_UNSIGNED_INT_2_10_10_10_REV, false); f.fSoak = fbo({f.a, f.b}); }
    Prog& p = f.soak; glUseProgram(p.id); bind(0, GL_TEXTURE_2D, g0.id, p, "uG0"); bind(1, GL_TEXTURE_2D, g1.id, p, "uG1"); bind(2, GL_TEXTURE_2D, g2.id, p, "uG2"); bind(3, GL_TEXTURE_2D, depth.id, p, "uDepth"); bind(4, GL_TEXTURE_2D, texGz, p, "uGz"); bind(5, GL_TEXTURE_2D, texSilt, p, "uSilt"); bind(6, GL_TEXTURE_2D, f.ground, p, "uGround"); rainUniforms(p, 7); bind(9, GL_TEXTURE_2D, f.thick, p, "uThick"); static const int show = getenv("SOAKSHOW") ? atoi(getenv("SOAKSHOW")) : 0; glUniform1i(p.u("uShow"), show); glUniform4f(p.u("uGzR"), gzR.x, gzR.y, gzR.z, gzR.w); glUniform4f(p.u("uSiltR"), slR.x, slR.y, slR.z, slR.w);
    glDisable(GL_DEPTH_TEST); glDisable(GL_CULL_FACE); pass(p, f.fSoak, rw, rh, true); std::swap(g0, f.a); std::swap(g1, f.b);      // what comes after reads the wet ones; soaked() puts them back
}
// The drops are laid over a copy: in the picture that is handed on to the next frame they would leave pale ghosts of themselves, and in every mirror
void Renderer::overCopy() {
    auto& f = falls; if (f.dry.w != hw || f.dry.h != hh || !f.fDry) { if (f.fDry) { glDeleteFramebuffers(1, &f.fDry); glDeleteTextures(1, &f.dry.id); } f.dry = target(GL_RGBA16F, hw, hh, GL_RGBA, GL_HALF_FLOAT, true); owned.pop_back(); f.fDry = fbo({f.dry}); ownedF.pop_back(); }
    glDisable(GL_SCISSOR_TEST); glBindFramebuffer(GL_READ_FRAMEBUFFER, fHist[hi]); glBindFramebuffer(GL_DRAW_FRAMEBUFFER, f.fDry); glBlitFramebuffer(0, 0, hw, hh, 0, 0, hw, hh, GL_COLOR_BUFFER_BIT, GL_NEAREST); std::swap(hist[hi], f.dry); std::swap(fHist[hi], f.fDry); f.dryAt = hi;      // until soaked()
}
void Renderer::soaked() { if (const int k = falls.dryAt; k >= 0) { std::swap(hist[k], falls.dry); std::swap(fHist[k], falls.fDry); falls.dryAt = -1; } if (falls.on) { std::swap(g0, falls.a); std::swap(g1, falls.b); falls.on = false; } }
void Renderer::airLight() {      // halos of the lamps, and the stroke of lightning
    const auto& w = weatherNow(); auto& f = falls; const bool halo = F.misc.z > 0 && F.fog.x > .0012f, bolt = w.flash > .02f && w.boltDist < 3500; if (idPass || (!halo && !bolt) || (accum >= 0 && !last)) return; if (!f.glow.id) f.glow = build("glow.vert", "glow.frag");
    Prog& p = f.glow; glUseProgram(p.id); bind(0, GL_TEXTURE_2D, depth.id, p, "uDepth"); bind(1, GL_TEXTURE_2D, texLights, p, "uLights"); glUniform2f(p.u("uOutSize"), float(hw), float(hh)); glBindFramebuffer(GL_FRAMEBUFFER, fHist[hi]); glViewport(0, 0, hw, hh); glDisable(GL_DEPTH_TEST); glDisable(GL_CULL_FACE); glEnable(GL_BLEND); glBlendFuncSeparate(GL_ONE, GL_ONE, GL_ZERO, GL_ONE); glBindVertexArray(vaoE);
    if (halo) { glUniform1i(p.u("uKind"), 0); const int n = int(world->lights.size()); glDrawArraysInstanced(GL_TRIANGLE_STRIP, 0, 4, n); gMeter.draws++; gMeter.tris += 2 * n; }
    if (bolt) { glUniform1i(p.u("uKind"), 1); glUniform4f(p.u("uBolt"), std::cos(w.boltDir) * w.boltDist, std::sin(w.boltDir) * w.boltDist, w.flash * 14 * f.day, std::fmod(w.boltDist * 7.31f, 97.f)); glDrawArraysInstanced(GL_TRIANGLE_STRIP, 0, 4, 64 + 5 * 24); gMeter.draws++; gMeter.tris += 2 * 184; }
    glDisable(GL_BLEND);
}
void Renderer::lighten() {      // the whole sky lights up: as much light by day as by night, so by day it is a flicker and by night the campus stands there white
    const auto& w = weatherNow(); const float now = F.sh[0].x * .2126f + F.sh[0].y * .7152f + F.sh[0].z * .0722f; falls.day = 1.2f; if (getenv("FLASHLOG")) fprintf(stderr, "ambient %g flash %g dist %g\n", now, w.flash, w.boltDist); if (w.flash <= 0) return;
    const float g = w.flash * std::min(30.f, falls.day / std::max(now, 1e-6f)); for (auto& s : F.sh) { s.x *= 1 + g; s.y *= 1 + g; s.z *= 1 + 1.1f * g; } F.bounce.x *= 1 + g; F.bounce.y *= 1 + g; F.bounce.z *= 1 + 1.1f * g; F.sh[4].w = g; F.sh[5].w = std::cos(w.boltDir); F.sh[6].w = std::sin(w.boltDir);
}
void Renderer::fall(const Camera& cam, float dt) {
    airLight(); const auto& w = weatherNow(); auto& f = falls; if (idPass || (w.rain <= .01f && w.snow <= .01f) || !f.map) return; const float wx = std::cos(w.blow) * w.wind, wy = std::sin(w.blow) * w.wind; const bool still_ = accum >= 0; if (paused) dt = 0;
    // seen while walking or running the drops come towards one: their streaks lie along the way they go past the eye
    static vec3 was, go; if (dt > 1e-4f) { const vec3 v = (cam.p - was) * (1 / dt); const float s = length(v); go = go + ((s < 12 ? v : vec3{0, 0, 0}) - go) * std::min(1.f, dt * 8); } if (still_) go = {0, 0, 0}; was = cam.p;
    vec3 vr[4], vs[4]; for (int c = 0; c < 4; c++) { const float mm = (const float[4]){.9f, 1.5f, 2.3f, 3.3f}[c]; vr[c] = {wx * .92f, wy * .92f, -(9.65f - 10.3f * std::exp(-.6f * mm))}; vs[c] = {wx * .95f, wy * .95f, -(.75f + .22f * c)}; f.offR[c] = f.offR[c] + vr[c] * dt; f.offS[c] = f.offS[c] + vs[c] * dt; for (auto* o : {&f.offR[c], &f.offS[c]}) { o->x = std::fmod(o->x, 5040.f); o->y = std::fmod(o->y, 5040.f); o->z = std::fmod(o->z, 5040.f); } }      // 5040 m: a whole number of boxes of every size
    if (still_ && !last) return;
    overCopy();      // before the textures below: the first time it makes the copy, which must not stay on one of their units
    Prog& p = f.drops; glUseProgram(p.id); bind(0, GL_TEXTURE_2D, depth.id, p, "uDepth"); bind(1, GL_TEXTURE_2D, texLights, p, "uLights"); bind(2, GL_TEXTURE_2D, texLG, p, "uLG"); rainUniforms(p, 3); glUniformMatrix4fv(p.u("uRainI"), 1, 0, f.mi.m); glUniform2f(p.u("uOutSize"), float(hw), float(hh));
    glUniform3f(p.u("uGo"), go.x, go.y, go.z);
    glBindFramebuffer(GL_FRAMEBUFFER, fHist[hi]); glViewport(0, 0, hw, hh); glDisable(GL_DEPTH_TEST); glDisable(GL_CULL_FACE); glEnable(GL_BLEND); glBlendFuncSeparate(GL_ONE, GL_ONE_MINUS_SRC_ALPHA, GL_ZERO, GL_ONE); glBindVertexArray(vaoE);
    auto box = [&](int kind, float side, float each, float n, const vec3* off, const vec3* v) { const int k = int(n); if (k < 1) return; glUniform1i(p.u("uKind"), kind); glUniform4f(p.u("uBox"), side, each, 1 / 50.f, w.rain); if (off) { glUniform3fv(p.u("uOff"), 4, &off[0].x); glUniform3fv(p.u("uVel"), 4, &v[0].x); } glDrawArraysInstanced(GL_TRIANGLE_STRIP, 0, 4, k); gMeter.draws++; gMeter.tris += k * 2; };
    const float less = web ? .5f : 1; if (w.rain > .01f) { const float s = std::sqrt(w.rain / 20) * less; box(0, 9, 1, 9000 * s, f.offR, vr); box(0, 28, 1.15f, 36000 * s, f.offR, vr); box(0, 84, 2.f, 34000 * s, f.offR, vr); if (w.rain > .8f) box(2, 26, 1, 9000 * std::min(1.2f, w.rain / 18) * less, nullptr, nullptr); }
    if (w.snow > .01f) { const float s = std::pow(w.snow / 4, .7f) * less; box(1, 9, 1, 34000 * s, f.offS, vs); box(1, 28, 1.6f, 60000 * s, f.offS, vs); box(1, 84, 3, 44000 * s, f.offS, vs); }
    glDisable(GL_BLEND);
}
