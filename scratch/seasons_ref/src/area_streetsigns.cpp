// Sheet-metal signs of the streets: name blades, speed limit, parking and standing rules, the banners on Broadway's median. Only the plates and their lettering; posts belong to props.cpp and street_nyc.py.
// Layouts from the walking tour: blades at 2202 and 2294 s, the speed limit plate at 16 and 2188 s, the standing sign under the blade at 2202 s, banners at 2290 and 2344 s.
#include "campus.h"
#include "lettering.h"
namespace {
const Tint GREEN{0, 112, 78}, WHITE{236, 240, 238}, RED{190, 30, 44}, PGREEN{0, 112, 72}, SHEET{222, 226, 226}, INKD{34, 36, 40};
Type T(int face, float cap, Tint t, float sx, int lod, int align = 0, float track = 0) { Type q; q.face = face; q.cap = cap; q.ink = t; q.sx = sx; q.lod = lod; q.align = align; q.track = track; return q; }
void rect(MeshBuilder& b, float x0, float z0, float x1, float z1, float y, Tint t) { b.tint = t; b.quad({x0, y, z0}, {x1, y, z0}, {x1, y, z1}, {x0, y, z1}, M_SIGN); }
void border(MeshBuilder& b, float x0, float z0, float x1, float z1, float in, float wd, float y, Tint t) { x0 += in; x1 -= in; z0 += in; z1 -= in; rect(b, x0, z0, x1, z0 + wd, y, t); rect(b, x0, z1 - wd, x1, z1, y, t); rect(b, x0, z0 + wd, x0 + wd, z1 - wd, y, t); rect(b, x1 - wd, z0 + wd, x1, z1 - wd, y, t); }
void arrow(MeshBuilder& b, float x, float z, float half, float th, float y, Tint t, int dir) {      // dir -1 left, 1 right, 0 both ways
    b.tint = t; float a = dir <= 0 ? x - half + th * 2.2f : x - half, c = dir >= 0 ? x + half - th * 2.2f : x + half; b.quad({a, y, z - th / 2}, {c, y, z - th / 2}, {c, y, z + th / 2}, {a, y, z + th / 2}, M_SIGN); if (dir <= 0) b.tri({x - half, y, z}, {a + .001f, y, z - th * 1.5f}, {a + .001f, y, z + th * 1.5f}, M_SIGN); if (dir >= 0) b.tri({x + half, y, z}, {c - .001f, y, z + th * 1.5f}, {c - .001f, y, z - th * 1.5f}, M_SIGN);
}
// ---- street name blades: white on green with a fine line round the edge, St and Av small and raised, both faces
struct Name { std::string pre, body, suf; };
Name nameOf(std::string s) {
    Name n; std::vector<std::string> w; s += '_'; std::string q; for (char c : s) if (c == '_') { if (!q.empty()) w.push_back(q); q.clear(); } else q += c; static const std::map<std::string, std::string> A{{"street", "St"}, {"avenue", "Av"}, {"place", "Pl"}, {"drive", "Dr"}, {"boulevard", "Blvd"}, {"circle", "Cir"}};
    if (w.size() > 1) { auto it = A.find(w.back()); if (it != A.end()) { n.suf = it->second; w.pop_back(); } } if (w.size() > 1 && w[0] == "west" && std::isdigit((unsigned char)w[1][0])) { n.pre = "W"; w.erase(w.begin()); }
    for (auto& t : w) { if (std::isdigit((unsigned char)t[0])) while (!t.empty() && !std::isdigit((unsigned char)t.back())) t.pop_back(); else if (t == "saint") t = "St"; else t[0] = char(std::toupper(t[0])); n.body += (n.body.empty() ? "" : " ") + t; } return n;
}
void blade(MeshBuilder& b, const Name& n, int l, bool caps) {
    const float H = .23f, cap = caps ? .150f : .132f, sx = caps ? .80f : .74f, z0 = caps ? .040f : .052f; Type t = T(T_ROAD, cap, WHITE, sx, l, -1, .07f), s = T(T_ROAD, caps ? cap : cap * .56f, WHITE, sx, l, -1, .05f); std::string body = n.body, suf = n.suf; for (auto& c : suf) c = char(std::toupper(c)); if (caps) for (auto& c : body) c = char(std::toupper(c));
    float wp = n.pre.empty() ? 0 : typeWidth(n.pre.c_str(), t) + .055f, wb = typeWidth(body.c_str(), t), ws = suf.empty() ? 0 : typeWidth(suf.c_str(), s) + (caps ? .055f : .035f), len = wp + wb + ws, W = std::max(.72f, len + .13f) / 2; plate(b, -W, W, 0, H, -.0025f, .0025f, M_SIGN, GREEN, l ? 0 : .012f);
    for (int f = 0; f < 2; f++) { Spot o; float e = f ? 1.f : -1.f; o.r = {-e, 0, 0}; o.n = {0, e, 0}; auto at = [&](float x, float z) { Spot q = o; q.o = {-e * x, e * .0036f, z}; return q; }; float x = -len / 2; if (wp > 0) type(b, at(x, z0), n.pre.c_str(), t); type(b, at(x + wp, z0), body.c_str(), t); if (ws > 0) type(b, at(x + len - ws + (caps ? .055f : .035f), caps ? z0 : z0 + cap - s.cap), suf.c_str(), s);
        if (l < 2) { b.tint = WHITE; auto Q = [&](float a, float c, float d, float g) { vec3 p[4] = {at(a, c).o, at(d, c).o, at(d, g).o, at(a, g).o}; b.quad(p[0], p[1], p[2], p[3], M_SIGN); }; float i = .009f, w = .006f; Q(-W + i, i, W - i, i + w); Q(-W + i, H - i - w, W - i, H - i); Q(-W + i, i + w, -W + i + w, H - i - w); Q(W - i - w, i + w, W - i, H - i - w); } }
    b.tint = {};
}
void armBlade(MeshBuilder& b, const Name& n, int l) {                    // the large plate that hangs from a mast arm: 46 cm high, a white edge, all letters of one height on one line (16 s)
    const float H = .457f, cap = .245f; std::string s = n.pre.empty() ? n.body : n.pre + " " + n.body; if (!n.suf.empty()) s += " " + n.suf; Type t = T(T_ROAD, cap, WHITE, .80f, l, 0, n.suf.empty() ? .20f : .07f); const float len = typeWidth(s.c_str(), t), W = std::max(1.56f, len / .62f) / 2; plate(b, -W, W, 0, H, -.003f, .003f, M_PAINT, {222, 228, 226}, l ? 0 : .02f);
    for (int f = 0; f < 2; f++) { Spot o; float e = f ? 1.f : -1.f; o.r = {-e, 0, 0}; o.n = {0, e, 0}; o.o = {0, e * .0050f, (H - cap) / 2}; b.tint = GREEN; const float i = .016f, y = e * .0040f; vec3 p[4] = {{-e * (-W + i), y, i}, {-e * (W - i), y, i}, {-e * (W - i), y, H - i}, {-e * (-W + i), y, H - i}}; b.quad(p[0], p[1], p[2], p[3], M_SIGN); type(b, o, s.c_str(), t); } b.tint = {};
}
// ---- rules for drivers
void speed(MeshBuilder& b, int l) {                                      // 91 x 95 cm CITY SPEED LIMIT 25 over a plate of 34 cm PHOTO ENFORCED (16 s in 4K); weathered sheeting that the sky behind makes grey
    const Tint S{150, 151, 153}; const float y = -.0060f, H = .650f; plate(b, -.457f, .457f, H - .955f, H, -.004f, .004f, M_PAINT, S, l ? 0 : .030f); plate(b, -.457f, .457f, -H, H - .985f, -.004f, .004f, M_PAINT, S, l ? 0 : .025f); if (l < 2) { border(b, -.457f, H - .955f, .457f, H, .006f, .016f, -.0055f, INKD); border(b, -.457f, -H, .457f, H - .985f, .006f, .014f, -.0055f, INKD); }
    auto L = [&](const char* s, float cap, float down, float fit, float d = 0) { Type t = T(T_ROAD, cap, INKD, .95f, l, 0, .05f); t.sx = 1; t.track = d; t.sx = fit / typeWidth(s, t); type(b, {{0, y, H - down}}, s, t); }; L("CITY", .124f, .189f, .37f, .08f); L("SPEED", .124f, .341f, .515f, .06f); L("LIMIT", .124f, .479f, .42f, .08f); L("25", .318f, .892f, .68f, .06f); L("PHOTO", .100f, 1.150f, .47f, .06f); L("ENFORCED", .100f, 1.268f, .77f, .06f);
    b.tint = {104, 108, 114}; b.quad({.45f, .0046f, -.64f}, {-.45f, .0046f, -.64f}, {-.45f, .0046f, .64f}, {.45f, .0046f, .64f}, M_PAINT); b.tint = {};      // bare aluminium behind
}
void rules(MeshBuilder& b, int l) {                                      // the two plates of a parking post, in the frame of the model parking_sign
    const float y = -.0190f, x0 = -.152f, x1 = .152f; for (int k = 0; k < 2; k++) { float z = k ? 1.90f : 2.42f; Tint c = k ? PGREEN : RED; plate(b, x0, x1, z, z + .457f, -.018f, -.0135f, M_SIGN, SHEET, l ? 0 : .02f); if (l > 1) { rect(b, -.12f, z + .13f, .12f, z + .40f, y, Tint{uint8_t(k ? 150 : 214), uint8_t(k ? 190 : 150), uint8_t(k ? 172 : 152)}); continue; }
        border(b, x0, z, x1, z + .457f, .008f, .004f, y, c); auto L = [&](const char* s, float cap, float h, float sx) { Type t = T(T_ROAD, cap, c, sx, l, 0, .03f); float w = typeWidth(s, t); if (w > .262f) t.sx *= .262f / w; type(b, {{0, y, z + h}}, s, t); };
        if (k) { L("2 HOUR", .058f, .362f, .85f); L("METERED", .036f, .306f, .85f); L("PARKING", .036f, .256f, .85f); L("9 AM - 7 PM", .034f, .188f, .80f); L("EXCEPT SUNDAY", .024f, .144f, .80f); } else { L("NO", .058f, .366f, .95f); L("STANDING", .046f, .300f, .85f); L("7 AM - 10 AM", .034f, .222f, .80f); L("4 PM - 7 PM", .034f, .176f, .80f); L("MON THRU FRI", .024f, .134f, .80f); }
        arrow(b, 0, z + .070f, .105f, .018f, y, c, k ? 0 : 1); }
    b.tint = {};
}
void standing(MeshBuilder& b, int l) {                                   // the flag on the corner mast under the street name: two lines and an arrow (2202)
    plate(b, 0, .46f, 0, .305f, -.0025f, .0025f, M_SIGN, SHEET, l ? 0 : .02f); for (int f = 0; f < 2; f++) { Spot o; float e = f ? 1.f : -1.f; o.r = {-e, 0, 0}; o.n = {0, e, 0}; o.o = {.23f, e * .0036f, .205f}; Type t = T(T_ROAD, .056f, RED, .80f, l); type(b, o, "NO STANDING", t); o.o.z = .122f; type(b, o, "ANYTIME", t); }
    arrow(b, .23f, .062f, .17f, .022f, -.0036f, RED, 1); b.tint = {};
}
void keepOld(World& w, const char* name, const std::function<bool(const Vtx&)>& drop, const std::function<void(MeshBuilder&, int)>& add) {      // new plates on an old post: takes the marked triangles out of the model and adds what is drawn here
    int id = w.proto(name); if (id < 0) return; Proto& p = w.protos[size_t(id)];
    for (int l = 0; l < p.nlod; l++) { Mesh& m = p.lod[l]; std::vector<uint32_t> i; for (size_t k = 0; k + 2 < m.i.size(); k += 3) if (!drop(m.v[m.i[k]])) i.insert(i.end(), {m.i[k], m.i[k + 1], m.i[k + 2]}); MeshBuilder b; add(b, l); uint32_t n = uint32_t(m.v.size()); m.v.insert(m.v.end(), b.v.begin(), b.v.end()); for (uint32_t q : b.i) i.push_back(n + q); m.i = std::move(i); }
}
void banner(MeshBuilder& b, int l) {                                     // blue cloth with a white foot, hung on the side x > 0 of a median post; lettering invented, the film shows only where it stands
    const float a = .10f, c = .80f, z0 = 4.36f, z1 = 6.40f, zf = 4.78f; const Tint BL{50, 62, 178}, WH{226, 232, 242}; for (int f = 0; f < 2; f++) { float e = f ? 1.f : -1.f, y = e * .004f; auto Q = [&](float x0, float h0, float x1, float h1, Tint t, float d) { b.tint = t; float yy = y + e * d; if (f) b.quad({x1, yy, h0}, {x0, yy, h0}, {x0, yy, h1}, {x1, yy, h1}, M_FABRIC); else b.quad({x0, yy, h0}, {x1, yy, h0}, {x1, yy, h1}, {x0, yy, h1}, M_FABRIC); };
        Q(a, z0, c, zf, WH, 0); Q(a, zf, c, z1, BL, 0); if (l > 1) continue; Q(a + .22f, z0 + .10f, c - .22f, z0 + .13f, {70, 76, 92}, .002f); Q(a + .32f, z0 + .13f, c - .32f, z0 + .32f, {70, 76, 92}, .002f); Q(a + .06f, zf + .10f, c - .06f, zf + .115f, WH, .002f);
        Spot o; o.r = {0, 0, 1}; o.u = {e, 0, 0}; o.n = {0, e, 0}; o.o = {(a + c) / 2 - e * .02f, y + e * .003f, (zf + z1) / 2 + .03f}; Type t = T(T_GEO, .125f, WH, .95f, l); t.m = M_FABRIC; type(b, o, "MORNINGSIDE", t); o.o.x -= e * .17f; t.face = T_GEOL; t.cap = .085f; t.track = .25f; type(b, o, "HEIGHTS", t); }
    b.tint = {};
}
void streets(World& w) {
    for (size_t k = 0, e = w.protos.size(); k < e; k++) { std::string n = w.protos[k].name; if (n.compare(0, 6, "blade_") == 0) { Name q = nameOf(n.substr(6)); signProto(w, n, {22, 55, 260}, [&](MeshBuilder& b, int l) { blade(b, q, l, false); }); signProto(w, "arm" + n, {40, 100, 420}, [&](MeshBuilder& b, int l) { armBlade(b, q, l); }); } }
    signProto(w, "sign_speed", {45, 100, 320}, speed); signProto(w, "sign_standing", {14, 40, 200}, standing); signProto(w, "bw_banner", {30, 70, 420}, banner);
    { Name q{"", "Broadway", ""}, r{"W", "117", "St"}; signProto(w, "bladecaps_broadway", {22, 55, 260}, [&](MeshBuilder& b, int l) { blade(b, q, l, true); }); signProto(w, "bladecaps_117", {22, 55, 260}, [&](MeshBuilder& b, int l) { blade(b, r, l, true); }); }
    keepOld(w, "parking_sign", [](const Vtx& v) { return v.mat == M_SIGN; }, rules);
}
}  // namespace
void streetSigns(World& w) { streets(w); }          // called once the models are loaded, before anything is placed
