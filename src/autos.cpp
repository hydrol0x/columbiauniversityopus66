// Cars modelled through and through: their maps, and the pass that draws their glass over the lit picture. Made by tools/blender/car_export.py, shaded by shaders/auto.glsl and carglass.frag.
#include "render.h"
bool packRead(const std::string& path, std::vector<uint8_t>& raw); bool stillMaking(unsigned id), progBad(unsigned id);      // render.cpp
void Renderer::loadAutos() {
    const int N = 1024; const size_t a = size_t(N) * N * 4, h = size_t(2048) * 512 * 4;      // of each kind the normals of its body and the border of its panes; the tyre, which they share, comes with the first
    std::vector<uint8_t> nr(a * 3), r(h * 4); { std::vector<uint8_t> q; static const char* const F[3] = {"car_sedan", "car_suv", "car_hatch"}; for (size_t k = 0; k < 3; k++) { const std::string f = std::string("assets/models/") + F[k] + ".tex"; const size_t t = k ? h : h * 2; if (packRead(assetPath(f), q) && q.size() >= a + t) { memcpy(&nr[a * k], q.data(), a); memcpy(&r[k ? h * (k + 1) : 0], &q[a], t); } else fprintf(stderr, "%s missing: cars without their maps\n", f.c_str()); } }      // in the order of vehicleKind() in models.cpp
    glActiveTexture(GL_TEXTURE0); auto mk = [&](GLuint& t, GLenum in, int w, int h, GLenum f, GLenum ty, const void* d, GLenum wrap, int most) { glGenTextures(1, &t); glBindTexture(GL_TEXTURE_2D, t); glTexImage2D(GL_TEXTURE_2D, 0, GLint(in), w, h, 0, f, ty, d); glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAX_LEVEL, most); glGenerateMipmap(GL_TEXTURE_2D); glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR_MIPMAP_LINEAR); glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR); glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_S, GLint(wrap)); glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_T, GL_CLAMP_TO_EDGE); };
    mk(texCarN, GL_RG16F, N, N * 3, GL_RG, GL_HALF_FLOAT, nr.data(), GL_CLAMP_TO_EDGE, 3); mk(texCarT, GL_RGBA8, 2048, 2048, GL_RGBA, GL_UNSIGNED_BYTE, r.data(), GL_REPEAT, 5);      // the panels lie 12 dots apart: coarser pictures would mix them
    pCarGlass[3] = build("gbuffer.vert", "carglass.frag", "#define INST\n#define CARPANE\n#define KIND 3\n"), pCarShade[3] = build("gbuffer.vert", "carshade.frag", std::string("#define INST\n#define CARSHADE\n#define KIND 3\n") + (web || getenv("STAINALL") ? "#define ALLOUT\n" : ""));
}
// Units 13 and 14 belong to the borders of the still world, which no placed thing has. (With those of the leaves and the rooms, 2 and 10, browsers, and it seems Macs, drew no body of a car, only the panes over it: the program for vehicles knows rooms too, and two kinds of texture may not share a unit)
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
