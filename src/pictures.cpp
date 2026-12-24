// What the great glass fronts mirror, in detail. From a point just in front of such a front the surroundings are drawn once when the program starts (colour, slope and distance, no light),
// half a circle wide and from 25 degrees below to 65 above the horizon. shaders/trace.glsl follows a mirrored ray through the 1 m map (mirror.cpp) and then through these pictures: it finds the very
// window, cornice or twig that stands there and lights it by the hour that is shown. Trees change with the season, so pictures that hold trees are drawn again when the leaves change.
#include "load.h"
#include "render.h"
#include "lists.h"
#include "seasons.h"
static const int AW = 4096, AH = 4096, TW = 4, TH = 2;      // the sheet; tiles of one picture, 45 degrees each
struct Spot { vec3 c; float yaw; int x, y, w, tx, ty, tw; bool near = false; };      // half as high as wide; what is solid, and in a second picture (tw 0: none) the trees by themselves: a ray meets them on its way
static const Spot kSpots[] = {
    {{-94.2f, 162.0f, 72.0f}, 0, 0, 0, 2048, 0, 0, 0},                               // Northwest Corner: the hung glass wall, sees Pupin, Schermerhorn, Uris above the trees
    {{-94.6f, 160.5f, 50.2f}, 0, 2048, 0, 2048, 2048, 3072, 1024},                   // and its entrance, sees the plaza
    {{-79.0f, -193.4f, 42.6f}, PI / 2, 2048, 1024, 2048, 0, 3072, 2048},             // Lerner Hall: sees the south lawn, Furnald, Journalism, Low
    {{161.5f, -59.0f, 57.5f}, PI, 0, 2048, 1024, 1024, 2560, 1024, true},             // Law School: sees Bellerophon close by, Kent, Philosophy, Amsterdam Avenue
    {{86.0f, -65.6f, 51.5f}, PI / 2, 1024, 2048, 1024, 2048, 2560, 1024},            // Kent, north front: sees Philosophy, Avery, the chapel
    {{-86.0f, -93.0f, 49.5f}, -PI / 2, 2048, 2048, 1024, 3072, 2560, 1024},          // Dodge, on College Walk: sees Journalism through the trees
    {{-86.0f, -117.0f, 49.5f}, PI / 2, 3072, 2048, 1024, 3072, 3072, 1024},          // Journalism: sees Dodge
    {{163.0f, -59.0f, 51.2f}, PI, 0, 1536, 1024, 1024, 1536, 1024, true},             // Law School, library behind the terrace: the same, from the height of the eye
    {{-197.6f, 67.0f, 42.6f}, 0, 0, 1024, 1024, 1024, 1024, 1024},                    // Milstein Center: sees the lawn of Barnard, Diana, Broadway
    {{97.0f, 40.0f, 54.5f}, PI, 0, 2560, 1024, 2048, 3584, 1024},                    // Fayerweather, on the court: sees Avery
    {{-86.7f, -70.4f, 50.0f}, PI / 2, 3072, 3584, 512, 3584, 3584, 512},            // Dodge, on Low Plaza: sees Lewisohn and the crowns before it; small, the last free piece of the sheet
};
static const int N = int(sizeof kSpots / sizeof *kSpots), SOLID = N * TW * TH;
static void planes(const mat4& m, vec4 p[6]) { for (int k = 0; k < 6; k++) { int r = k / 2; float s = k & 1 ? -1.f : 1.f; p[k] = {m.at(3, 0) + s * m.at(r, 0), m.at(3, 1) + s * m.at(r, 1), m.at(3, 2) + s * m.at(r, 2), m.at(3, 3) + s * m.at(r, 3)}; } }
static bool inside(const vec4 p[6], vec3 lo, vec3 hi) { for (int k = 0; k < 6; k++) if (p[k].x * (p[k].x > 0 ? hi.x : lo.x) + p[k].y * (p[k].y > 0 ? hi.y : lo.y) + p[k].z * (p[k].z > 0 ? hi.z : lo.z) + p[k].w < 0) return false; return true; }
static float away(vec3 e, vec3 lo, vec3 hi) { vec3 d{std::max(0.f, std::max(lo.x - e.x, e.x - hi.x)), std::max(0.f, std::max(lo.y - e.y, e.y - hi.y)), std::max(0.f, std::max(lo.z - e.z, e.z - hi.z))}; return length(d); }
void Renderer::pictures() {      // called once a frame, when the values of the frame are known; draws what is out of date: everything at the first frame, later one tile a frame
    static const bool off = getenv("NOPICS") != nullptr; if (off) return; auto& S = pic; const int total = 2 * SOLID;
    if (!S.col) {
        auto mk = [&](GLuint& t, GLenum in, GLenum f, GLenum ty, int w, int h, bool mips) { glGenTextures(1, &t); glBindTexture(GL_TEXTURE_2D, t); int l = 0; for (; l < (mips ? 6 : 1); l++) glTexImage2D(GL_TEXTURE_2D, l, in, w >> l, h >> l, 0, f, ty, nullptr); glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAX_LEVEL, l - 1); glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, mips ? GL_LINEAR_MIPMAP_LINEAR : GL_NEAREST); glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, mips ? GL_LINEAR : GL_NEAREST); for (GLenum p : {GL_TEXTURE_WRAP_S, GL_TEXTURE_WRAP_T}) glTexParameteri(GL_TEXTURE_2D, p, GL_CLAMP_TO_EDGE); };
        mk(S.col, GL_RGBA8, GL_RGBA, GL_UNSIGNED_BYTE, AW, AH, true); mk(S.dist, GL_R16F, GL_RED, GL_HALF_FLOAT, AW, AH, false); S.prog = build("fs.vert", "picture.frag"); S.fb = fbo({{S.col, AW, AH}, {S.dist, AW, AH}}); ownedF.pop_back(); S.next = 0; S.season = {-9, -9, -9, -9};
    }
    const vec4 y = F.year; if (std::fabs(y.y - S.season.y) + std::fabs(y.z - S.season.z) + std::fabs(y.w - S.season.w) > .12f) { S.season = y; S.next = S.ready ? SOLID : 0; } if (S.next >= total) return;
    if (!S.ready) glFinish(); const double t0 = nowSeconds(); const FrameData keep = F; const float lod = lodPx; const bool first = !S.ready || accum >= 0; int drawn = 0; GLuint T[4], fb = 0; int size = 0;
    glEnable(GL_DEPTH_TEST); glDepthFunc(GL_LEQUAL); glDepthMask(GL_TRUE); glDisable(GL_BLEND);
    for (; S.next < total && (first || drawn == 0); S.next++) {
        const bool wood = S.next >= SOLID; const Spot& s = kSpots[S.next % SOLID / (TW * TH)]; const int q = S.next % (TW * TH), sw = wood ? s.tw : s.w, sx = wood ? s.tx : s.x, sy = wood ? s.ty : s.y; if (!sw) continue; drawn++; const int want = sw / 2;
        if (want != size) { if (fb) { glDeleteTextures(4, T); glDeleteFramebuffers(1, &fb); } size = want; glGenTextures(4, T); const GLenum in[4] = {GL_RGBA8, GL_RGB10_A2, GL_RGBA16F, GL_DEPTH_COMPONENT32F}, f[4] = {GL_RGBA, GL_RGBA, GL_RGBA, GL_DEPTH_COMPONENT}, ty[4] = {GL_UNSIGNED_BYTE, GL_UNSIGNED_INT_2_10_10_10_REV, GL_HALF_FLOAT, GL_FLOAT}; for (int k = 0; k < 4; k++) { glBindTexture(GL_TEXTURE_2D, T[k]); glTexImage2D(GL_TEXTURE_2D, 0, in[k], size, size, 0, f[k], ty[k], nullptr); for (GLenum p : {GL_TEXTURE_MIN_FILTER, GL_TEXTURE_MAG_FILTER}) glTexParameteri(GL_TEXTURE_2D, p, GL_NEAREST); for (GLenum p : {GL_TEXTURE_WRAP_S, GL_TEXTURE_WRAP_T}) glTexParameteri(GL_TEXTURE_2D, p, GL_CLAMP_TO_EDGE); }
            fb = fbo({{T[0], size, size}, {T[1], size, size}, {T[2], size, size}}, T[3]); ownedF.pop_back(); }
        Camera c; c.p = s.c; c.yaw = s.yaw + (q % TW - 1.5f) * PI / 4; c.pitch = (q / TW ? 42.5f : -2.5f) * PI / 180; c.fov = 50; const vec3 up{0, 0, 1}; const mat4 proj = perspective(c.fov * PI / 180, 1, .15f, 6000), view = lookDir(c.p, c.dir(), up), vp = proj * view;
        F.vp = F.curVP = F.prevVP = vp; F.invVP = inverse(vp); F.view = view; F.proj = proj; F.cam = {c.p.x, c.p.y, c.p.z, 0}; F.res = {float(size), float(size), 1.f / size, 1.f / size}; F.jit = {0, 0, float(size), 1}; F.hour.z = 0; lodPx = std::max(1.f, 720.f / size * std::tan(c.fov * PI / 360) / .52f); glBindBuffer(GL_UNIFORM_BUFFER, ubo); glBufferData(GL_UNIFORM_BUFFER, sizeof F, &F, GL_STREAM_DRAW); glBindBufferBase(GL_UNIFORM_BUFFER, 0, ubo);
        glBindFramebuffer(GL_FRAMEBUFFER, fb); glViewport(0, 0, size, size); const float z4[4] = {0, 0, 0, 0}, one = 1; for (int k = 0; k < 3; k++) glClearBufferfv(GL_COLOR, k, z4); glClearBufferfv(GL_DEPTH, 0, &one); vec4 pl[6]; planes(vp, pl); if (occOn) occ.look(c.p);
        glEnable(GL_DEPTH_TEST); glDisable(GL_CULL_FACE); glBindVertexArray(vaoS); static std::vector<int> show; show.clear(); if (!wood) for (auto& ce : cells) if (inside(pl, ce.lo, ce.hi) && !(occOn && occ.hidden(ce.lo, ce.hi))) for (int j = ce.first; j < ce.last; j++) if (inside(pl, chunks[size_t(j)].lo, chunks[size_t(j)].hi)) show.push_back(j); drawStill(show, [&](const Chunk& ch) { return away(c.p, ch.lo, ch.hi); }, c);
        glEnable(GL_CULL_FACE); crowns = wood ? 2 : s.tw ? 3 : 0; picList.pick.clear(); choose(picList.pick, pl, c.p, c.fov / 62.f, false, 700.f); crowns = 1; arrange(picList, picList.pick, nullptr); List* mine = &picList; send(&mine, 1, dynPic); drawInst(picList, pInst[0], [&](Prog& p) { surface(p, c); });
        glDisable(GL_DEPTH_TEST); glDisable(GL_CULL_FACE); Prog& p = S.prog; glUseProgram(p.id); const char* nm[4] = {"uG0", "uG1", "uG2", "uDepth"}; for (int k = 0; k < 4; k++) bind(k, GL_TEXTURE_2D, T[k], p, nm[k]); const int tw = sw / TW, th = sw / 2 / TH, x = sx + q % TW * tw, yy = sy + q / TW * th; glUniform1i(p.u("uWood"), wood); const float a0 = s.yaw + (q % TW - 2) * PI / 4, e0 = (-25.f + 45 * (q / TW)) * PI / 180; glUniform4f(p.u("uAng"), a0, e0, PI / 4 / tw, PI / 4 / th); glUniform2f(p.u("uAt"), float(x), float(yy)); glBindFramebuffer(GL_FRAMEBUFFER, S.fb); glViewport(x, yy, tw, th); glBindVertexArray(vaoE); glDrawArrays(GL_TRIANGLES, 0, 3); glEnable(GL_DEPTH_TEST); load::pump();
    }
    if (fb) { glDeleteTextures(4, T); glDeleteFramebuffers(1, &fb); } F = keep; lodPx = lod; stats[0] = stats[1] = stats[2] = 0;
    if (S.next >= total) { glActiveTexture(GL_TEXTURE0); glBindTexture(GL_TEXTURE_2D, S.col); glGenerateMipmap(GL_TEXTURE_2D); if (!S.ready) { glFinish(); fprintf(stderr, "mirror pictures %.2fs\n", nowSeconds() - t0); } S.ready = true;
        if (const char* e = getenv("PICDUMP")) { std::vector<uint8_t> b(size_t(AW) * AH * 4); glBindFramebuffer(GL_FRAMEBUFFER, S.fb); glReadBuffer(GL_COLOR_ATTACHMENT0); glReadPixels(0, 0, AW, AH, GL_RGBA, GL_UNSIGNED_BYTE, b.data()); if (FILE* f = fopen(e, "wb")) { fwrite(b.data(), 1, b.size(), f); fclose(f); } } }
}
void Renderer::mirrorMaps(Prog& p, int u) {      // the map and the pictures, for mirror.frag and glass.frag: five textures
    bind(u, GL_TEXTURE_2D, texHgt, p, "uHgt"); bind(u + 1, GL_TEXTURE_2D, texWallC, p, "uWall"); bind(u + 2, GL_TEXTURE_2D, texRoofC, p, "uRoof"); glUniform4f(p.u("uMap"), mirR.x, mirR.y, mirR.z, mirR.w); bind(u + 3, GL_TEXTURE_2D, pic.col ? pic.col : texRoofC, p, "uPic"); bind(u + 4, GL_TEXTURE_2D, pic.dist ? pic.dist : texRoofC, p, "uPicD"); glUniform1i(p.u("uPicN"), pic.ready ? N : 0);
    { static std::vector<std::pair<float, vec4>> G; G.clear(); for (auto& l : world->lights) if (l.radius == 15 && l.lumens == 2600 && l.from <= F.hour.x) { const float dx = l.p.x - F.cam.x, dy = l.p.y - F.cam.y, d = dx * dx + dy * dy; if (d < 90 * 90) G.push_back({d, {l.p.x, l.p.y, l.p.z, 1}}); }      // lamps on posts near the eye stand in the panes (lampsIn)
      const size_t n = std::min<size_t>(16, G.size()); std::partial_sort(G.begin(), G.begin() + long(n), G.end(), [](auto& a, auto& b) { return a.first < b.first; }); vec4 g[16]; for (size_t k = 0; k < n; k++) g[k] = G[k].second; glUniform1i(p.u("uGlobes"), int(n)); if (n) glUniform4fv(p.u("uGlobe"), int(n), &g[0].x); }
    if (!pic.ready) return;
    vec4 c[N], r[N], t[N]; for (int k = 0; k < N; k++) { const Spot& s = kSpots[k]; c[k] = {s.c.x, s.c.y, s.c.z, s.yaw}; t[k] = {float(s.tx) / AW, float(s.ty) / AH, float(s.tw) / AW, (s.near ? -1.f : 1.f) * float(std::max(s.tw / 2, 1)) / AH}; r[k] = {float(s.x) / AW, float(s.y) / AH, float(s.w) / AW, float(s.w / 2) / AH}; } glUniform4fv(p.u("uPicC"), N, &c[0].x); glUniform4fv(p.u("uPicR"), N, &r[0].x); glUniform4fv(p.u("uPicT"), N, &t[0].x);
}
void Renderer::reload() { for (Prog* p : {&pGlass, &pMirror}) { glDeleteProgram(p->id); } pGlass = build("gbuffer.vert", "glass.frag", "#define KIND 0\n"); pMirror = build("fs.vert", "mirror.frag"); }
