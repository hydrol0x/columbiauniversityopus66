// Cars modelled through and through: their maps, and the pass that draws their glass over the lit picture. Made by tools/blender/car_export.py, shaded by shaders/auto.glsl and carglass.frag.
#include "cook.h"
#include "render.h"
bool packRead(const std::string& path, std::vector<uint8_t>& raw); bool stillMaking(unsigned id), progBad(unsigned id);      // render.cpp
void Renderer::loadAutos(bool maps) {      // maps false: they come later, and until then the panels have no gaps and the panes no border (a browser: nobody stands beside a car when he comes in)
    const int N = 1024; const size_t a = size_t(N) * N * 4, h = size_t(2048) * 512 * 4;      // of each kind the normals of its body and the border of its panes; the tyre, which they share, comes with the first
    int less = 0; std::vector<uint8_t> nr, r; { std::vector<uint8_t> q; static const char* const F[3] = {"car_sedan", "car_suv", "car_hatch"}; if (!maps) { nr.assign(12, 0); r.assign(16, 0); } else for (size_t k = 0; k < 3; k++) { const std::string f = std::string("assets/models/") + F[k] + ".tex"; const size_t t = k ? h : h * 2; const bool ok = packRead(assetPath(f), q); if (!k) { less = ok && q.size() == (a + t) / 4; /* telephones: half as fine (tools/web_bundle.py) */ nr.assign((a * 3) >> (2 * less), 0); r.assign((h * 4) >> (2 * less), 0); } const size_t A = a >> (2 * less), T = t >> (2 * less), H = h >> (2 * less); if (ok && q.size() >= A + T) { memcpy(&nr[A * k], q.data(), A); memcpy(&r[k ? H * (k + 1) : 0], &q[A], T); } else fprintf(stderr, "%s missing: cars without their maps\n", f.c_str()); } }      // in the order of vehicleKind() in models.cpp
    glActiveTexture(GL_TEXTURE0); auto mk = [&](GLuint& t, GLenum in, int w, int h, GLenum f, GLenum ty, const void* d, GLenum wrap, int most) { if (t) glDeleteTextures(1, &t); glGenTextures(1, &t); glBindTexture(GL_TEXTURE_2D, t); glTexImage2D(GL_TEXTURE_2D, 0, GLint(in), w, h, 0, f, ty, d); glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAX_LEVEL, most); glGenerateMipmap(GL_TEXTURE_2D); glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR_MIPMAP_LINEAR); glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR); glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_S, GLint(wrap)); glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_T, GL_CLAMP_TO_EDGE); };
    if (!maps) mk(texCarN, GL_RG16F, 1, 1, GL_RG, GL_HALF_FLOAT, nr.data(), GL_CLAMP_TO_EDGE, 0), mk(texCarT, GL_RGBA8, 1, 1, GL_RGBA, GL_UNSIGNED_BYTE, r.data(), GL_REPEAT, 0); else
    mk(texCarN, GL_RG16F, N >> less, (N >> less) * 3, GL_RG, GL_HALF_FLOAT, nr.data(), GL_CLAMP_TO_EDGE, 3 - less), mk(texCarT, GL_RGBA8, 2048 >> less, 2048 >> less, GL_RGBA, GL_UNSIGNED_BYTE, r.data(), GL_REPEAT, 5 - less);      // the panels lie 12 dots apart: coarser pictures would mix them
    if (!pCarGlass[3].id) pCarGlass[3] = build("gbuffer.vert", "carglass.frag", "#define INST\n#define CARPANE\n#define KIND 3\n"), pCarShade[3] = build("gbuffer.vert", "carshade.frag", std::string("#define INST\n#define CARSHADE\n#define KIND 3\n") + (web || getenv("STAINALL") ? "#define ALLOUT\n" : ""));
}
// For the page, while somebody walks: 23 megabytes in strips of one, into pictures of their own that take the places of the old ones at the end. k: the car whose file is wanted next
bool Renderer::carBit(int& k) {
    static const char* const F[3] = {"car_sedan", "car_suv", "car_hatch"}; static std::vector<uint8_t> q; static GLuint n = 0, t = 0; static int less = 0, row = 0; static bool in = false; const size_t a = size_t(4) << 20, h = size_t(4) << 20; const int NW = 1024, TW = 2048;
    if (!in) { const std::string f = std::string("assets/models/") + F[k] + ".tex"; const size_t both = a + (k ? h : h * 2); bool ok = packRead(assetPath(f), q); if (!k) less = ok && q.size() == both / 4; ok = ok && q.size() >= both >> (2 * less); if (!ok) { fprintf(stderr, "%s missing: cars without their maps\n", f.c_str()); q.assign(both >> (2 * less), 0); }
        if (!k) { glActiveTexture(GL_TEXTURE0); auto mk = [](GLuint& x, GLenum in1, int w, int h1, GLenum f1, GLenum ty, GLenum wrap, int most) { glGenTextures(1, &x); glBindTexture(GL_TEXTURE_2D, x); glTexImage2D(GL_TEXTURE_2D, 0, GLint(in1), w, h1, 0, f1, ty, nullptr); glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAX_LEVEL, most); glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR_MIPMAP_LINEAR); glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR); glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_S, GLint(wrap)); glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_T, GL_CLAMP_TO_EDGE); };
            mk(n, GL_RG16F, NW >> less, (NW >> less) * 3, GL_RG, GL_HALF_FLOAT, GL_CLAMP_TO_EDGE, 3 - less); mk(t, GL_RGBA8, TW >> less, TW >> less, GL_RGBA, GL_UNSIGNED_BYTE, GL_REPEAT, 5 - less); }
        in = true; row = 0; return true; }
    const int nh = NW >> less, th = (k ? 512 : 1024) >> less, nw = nh, tw = TW >> less; glActiveTexture(GL_TEXTURE0);
    if (row < nh) { const int m = std::min(256, nh - row); glBindTexture(GL_TEXTURE_2D, n); glTexSubImage2D(GL_TEXTURE_2D, 0, 0, nh * k + row, nw, m, GL_RG, GL_HALF_FLOAT, &q[size_t(row) * size_t(nw) * 4]); row += m; return true; }
    if (row < nh + th) { const int at = row - nh, m = std::min(128, th - at); glBindTexture(GL_TEXTURE_2D, t); glTexSubImage2D(GL_TEXTURE_2D, 0, 0, (k ? (512 >> less) * (k + 1) : 0) + at, tw, m, GL_RGBA, GL_UNSIGNED_BYTE, &q[size_t(nh) * size_t(nw) * 4 + size_t(at) * size_t(tw) * 4]); row += m; return true; }
    in = false; std::vector<uint8_t>().swap(q); if (++k < 3) return true; for (GLuint x : {n, t}) glBindTexture(GL_TEXTURE_2D, x), glGenerateMipmap(GL_TEXTURE_2D); for (GLuint* x : {&texCarN, &texCarT}) if (*x) glDeleteTextures(1, x); texCarN = n; texCarT = t; n = t = 0; return false;
}
// Units 13 and 14 belong to the borders of the still world, which no placed thing has. (With those of the leaves and the rooms, 2 and 10, browsers drew no car at all at High: the program for vehicles knows rooms too, and two kinds of texture may not share a unit)
void Renderer::autoMaps(Prog& p) { bind(13, GL_TEXTURE_2D, texCarN, p, "uCarN"); bind(14, GL_TEXTURE_2D, texCarT, p, "uCarT"); }
// The dark under the vehicles: a square under each, multiplied onto the finished ground as leaks are onto walls (render.cpp), before it is lit
void Renderer::carShade() {
    if (const GLuint body = pInst[0][3].id, own = pCarShade[3].id; !own || stillMaking(body) || stillMaking(own) || progBad(body)) return;      // the shade comes with its car, and none without it
    under.draws.clear(); for (auto& d : seenList.draws) { const Proto& P = world->protos[size_t(d.proto)]; if (P.vehicle && P.vehicle < 20) under.draws.push_back(d); } if (under.draws.empty()) return; under.buf = seenList.buf; under.table = seenList.table;
    glDepthMask(GL_FALSE);
#ifdef __EMSCRIPTEN__
    glEnable(GL_BLEND);
#else
    static const bool all3 = getenv("STAINALL") != nullptr; if (all3) glEnable(GL_BLEND); else { for (int k = 1; k < 3; k++) glColorMaski(GLuint(k), 0, 0, 0, 0); glEnablei(GL_BLEND, 0); }
#endif
    glBlendFuncSeparate(GL_DST_COLOR, GL_SRC_COLOR, GL_ZERO, GL_ONE); glEnable(GL_POLYGON_OFFSET_FILL); glPolygonOffset(-1, -6); drawInst(under, pCarShade, [](Prog&) {}, true); glDisable(GL_POLYGON_OFFSET_FILL); glDisable(GL_BLEND); glColorMask(1, 1, 1, 1); glDepthMask(GL_TRUE);
}
void Renderer::carGlass() {
    static const bool off = getenv("NOCARGLASS"); if (off || !pCarGlass[3].id) return; panes.draws.clear(); for (auto& d : seenList.draws) if (world->protos[size_t(d.proto)].clear && d.lod < 2) panes.draws.push_back(d); if (panes.draws.empty()) return; panes.buf = seenList.buf;
    glBindFramebuffer(GL_FRAMEBUFFER, fGlass); glViewport(0, 0, rw, rh); glEnable(GL_DEPTH_TEST); glDepthMask(GL_FALSE); glEnable(GL_BLEND);
    for (int k = 0; k < 2; k++) { k ? glBlendFunc(GL_ONE, GL_ONE) : glBlendFunc(GL_ZERO, GL_SRC_COLOR); drawInst(panes, pCarGlass, [&](Prog& p) { const char* vn[6] = {"uS0", "uB0", "uD0", "uS1", "uB1", "uD1"}; for (int j = 0; j < 6; j++) bind(j, GL_TEXTURE_3D, vol[j], p, vn[j]); mirrorMaps(p, 6); /* 6 to 10. Unit 11 has the copies, where they are read from a picture (lists.cpp: drawInst): the last of the mirror's lay there too, and a browser drew no pane of a car at High */ bind(12, GL_TEXTURE_2D, day.on ? day.tex() : texSky, p, "uSky"); bind(13, GL_TEXTURE_2D, texCarN, p, "uCarN"); glUniform1i(p.u("uPass"), k); }); }
    glDisable(GL_BLEND); glDepthMask(GL_TRUE); glDisable(GL_DEPTH_TEST);
}
