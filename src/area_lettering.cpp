// Names and inscriptions of the campus. The carved ones are drawn as a V-shaped cut (lettering.cpp) in the stone they stand in, dark because one flank and the bottom lie in shadow and not because they
// are painted. signModels() makes the prototypes under the names the building files place; build() puts up what belongs to no building file. Wording: from the walking tour at the second given, or from the
// source named beside it. What could not be read is left blank: Butler's small panels of two names each, the middle frieze of the Casa Italiana, the side bays of Avery's frieze.
#include "campus.h"
#include "lettering.h"
void streetSigns(World& w);
namespace {
const Tint PALE{236, 238, 234}, BLACK{32, 32, 34};
struct Line { const char* s; float cap, x, z, fit; };                       // base line at z, the line centred on x and `fit` wide
Type style(int face, float cap, Tint t, Mat m = M_SIGN, Cut c = INK, int lod = 0, float fit = 0, float depth = .008f) { Type q; q.face = face; q.cap = cap; q.ink = t; q.m = m; q.cut = c; q.lod = lod; q.fit = fit; q.depth = depth; return q; }
Tint grime(Tint t, float k = .74f) { return {uint8_t(t.r * k), uint8_t(t.g * k * .985f), uint8_t(t.b * k * .97f)}; }
void inscribe(World& w, const char* name, std::vector<Line> L, Tint stone, Mat m = M_LIMESTONE, Cut cut = INCISED, float y = -.0025f, float depth = .008f, int face = T_ROMAN) {
    float cap = 0; for (auto& l : L) cap = std::max(cap, l.cap); float a = clampf(cap * 130, 12, 70), c = clampf(cap * 300, 24, 160); signProto(w, name, {a, c, std::max(60.f, cap * 1900)}, [=](MeshBuilder& b, int l) { for (auto& q : L) type(b, {{q.x, y, q.z}}, q.s, style(face, q.cap, stone, m, cut, l, q.fit, depth)); });
}
void recut(World& w, const char* name, const char* s, Tint stone, Mat m = M_LIMESTONE, Cut cut = INCISED) {       // same place and size as the model of that name
    int id = w.proto(name); if (id < 0) return; vec3 lo{1e9f, 1e9f, 1e9f}, hi = lo * -1.f; for (auto& v : w.protos[size_t(id)].lod[0].v) { lo = {std::min(lo.x, v.p.x), std::min(lo.y, v.p.y), std::min(lo.z, v.p.z)}; hi = {std::max(hi.x, v.p.x), std::max(hi.y, v.p.y), std::max(hi.z, v.p.z)}; }
    inscribe(w, name, {{s, (hi.z - lo.z) / 1.035f, (lo.x + hi.x) / 2, lo.z + (hi.z - lo.z) * .017f, hi.x - lo.x}}, stone, m, cut, cut == RAISED ? 0 : -.0025f, std::max(.006f, hi.y - lo.y));
}
void carved(World& w) {
    const Tint butler = grime({238, 230, 221}), low = grime({232, 226, 232}, .70f); static const char* N[][2] = {{"homer", "HOMER"}, {"herodotus", "HERODOTUS"}, {"sophocles", "SOPHOCLES"}, {"plato", "PLATO"}, {"aristotle", "ARISTOTLE"}, {"demosthenes", "DEMOSTHENES"}, {"cicero", "CICERO"}, {"vergil", "VERGIL"}, {"horace", "HORACE"}, {"tacitus", "TACITUS"}, {"st_augustine", "ST. AUGUSTINE"}, {"aquinas", "AQUINAS"}, {"dante", "DANTE"}, {"goethe", "GOETHE"}, {"voltaire", "VOLTAIRE"}, {"milton", "MILTON"}, {"shakespeare", "SHAKESPEARE"}, {"cervantes", "CERVANTES"}};
    for (auto& n : N) recut(w, (std::string("butler_n_") + n[0]).c_str(), n[1], butler);
    signProto(w, "butler_dot", {60, 900}, [=](MeshBuilder& b, int) { b.tint = grime(butler, .8f); std::vector<vec3> p; for (int k = 0; k < 10; k++) p.push_back({.055f * std::cos(k * PI / 5), -.003f, .055f * std::sin(k * PI / 5)}); b.poly(p, M_LIMESTONE); });      // between the names over the columns
    inscribe(w, "low_txt_attic", {{"· KING’S · COLLEGE · FOUNDED · IN · THE · PROVINCE · OF · NEW · YORK ·", .39f, 0, 1.205f, 16.9f}, {"· BY · ROYAL · CHARTER · IN · THE · REIGN · OF · GEORGE · II ·", .28f, 0, .79f, 10.3f}, {"· PERPETUATED · AS · COLUMBIA · COLLEGE · BY · THE · PEOPLE · OF · THE · STATE · OF · NEW · YORK ·", .32f, 0, .34f, 18.2f}, {"· WHEN · THEY · BECAME · FREE · AND · INDEPENDENT – MAINTAINED · AND · CHERISHED · FROM · GENERATION · TO · GENERATION ·", .27f, 0, -.075f, 22.1f}, {"· FOR · THE · ADVANCEMENT · OF · THE · PUBLIC · GOOD · AND · THE · GLORY · OF · ALMIGHTY · GOD ·", .27f, 0, -.495f, 16.3f}}, low, M_LIMESTONE, INCISED, -.001f);
    recut(w, "low_txt_date1", "MDCCLIV", low); recut(w, "low_txt_date2", "MDCCCXCVII", low); inscribe(w, "low_txt_frieze", {{"THE · LIBRARY · OF · COLUMBIA · UNIVERSITY", .40f, 0, -.265f, 14.1f}}, low, M_LIMESTONE, INCISED, -.001f);
    recut(w, "txt_avery", "AVERY LIBRARY", grime({219, 216, 215})); recut(w, "txt_philosophy", "PHILOSOPHY", grime({228, 220, 210})); recut(w, "txt_journalism", "JOURNALISM", grime({229, 214, 198})); recut(w, "txt_mines", "SCHOOL OF MINES", grime({236, 232, 222})); recut(w, "txt_pupin", "PUPIN PHYSICS LABORATORIES", grime({216, 210, 201}));
    recut(w, "txt_hamilton_frieze", "·HAMILTON·", grime({234, 232, 226})); recut(w, "txt_hamilton_small", "HAMILTON", grime({252, 252, 249}, .66f)); recut(w, "txt_stpauls", "PRO ECCLESIA DEI", grime({206, 194, 188})); recut(w, "txt_grant", "LET US HAVE PEACE", grime({236, 232, 224})); recut(w, "txt_fw_name", "FAYERWEATHER", grime({213, 206, 194})); recut(w, "hv_name", "HAVEMEYER", grime({232, 224, 214}));
    recut(w, "bn_text", "BARNARD HALL", grime({236, 224, 200})); recut(w, "earl_name", "EARL HALL", grime({243, 234, 217})); inscribe(w, "earl_text", {{"ERECTED FOR THE STUDENTS", .108f, 0, .208f, 0}, {"THAT RELIGION AND LEARNING", .108f, 0, .033f, 0}, {"MAY GO HAND IN HAND AND", .108f, 0, -.142f, 0}, {"CHARACTER GROW WITH KNOWLEDGE", .108f, 0, -.317f, 2.36f}}, grime({234, 227, 212}));
    const Tint kent = grime({228, 220, 212}), sch = grime({229, 223, 213}); inscribe(w, "txt_kt_name", {{"KENT", .335f, -1.16f, -.167f, 1.86f}, {"HALL", .335f, 1.20f, -.167f, 1.78f}}, kent); inscribe(w, "txt_kt_ius", {{"IVS EST ARS BONI", .166f, -.98f, -.083f, 1.46f}, {"ET AEQVI", .166f, .72f, -.083f, .92f}}, kent);
    inscribe(w, "txt_sch_tablet", {{"FOR·THE·ADVANCEMENT·OF", .178f, 0, .336f, 2.80f}, {"NATURAL·SCIENCE", .232f, 0, 0, 2.56f}, {"“SPEAK TO THE EARTH", .128f, 0, -.27f, 1.97f}, {"AND IT SHALL TEACH THEE”", .128f, 0, -.455f, 2.48f}}, sch); inscribe(w, "txt_sch_erected", {{"ERECTED MDCCCXCVII", .182f, 0, -.091f, 2.26f}}, sch); inscribe(w, "txt_sch_name", {{"SCHERMERHORN", .265f, 0, -.132f, 3.08f}}, grime({229, 223, 213}, .60f)); inscribe(w, "txt_sch_corner", {{"CORNER STONE LAID", .073f, 0, .038f, 1.05f}, {"MAY SECOND MDCCCXCVI", .073f, 0, -.112f, 1.20f}}, sch);
}
void metal(World& w) {                                                      // letters and cloth of the Miller Theatre corner (2190 to 2208 s)
    inscribe(w, "txt_dg_dodge", {{"DODGE HALL", .265f, 0, -.132f, 2.90f}}, BLACK, M_PAINT, RAISED, 0, .020f); inscribe(w, "txt_dg_miller", {{"MILLER THEATRE", .162f, 0, -.081f, 1.80f}}, BLACK, M_PAINT, INK, -.004f);
    inscribe(w, "txt_dg_arts", {{"COLUMBIA UNIVERSITY", .200f, 0, .060f, 2.70f}, {"SCHOOL OF THE ARTS   MILLER THEATRE", .112f, 0, -.186f, 2.84f}}, BLACK, M_PAINT, RAISED, 0, .018f, T_GILLB);
    signProto(w, "txt_dg_banner", {40, 90, 420}, [](MeshBuilder& b, int l) {      // reads downwards in three lines of one length: MILLER heavy and THEATRE light run together
        const Tint c{206, 222, 236}; const float L = 2.98f, top = 1.50f, y = -.0015f; auto at = [&](float base, float down) { Spot s; s.o = {base, y, top - down}; s.r = {0, 0, -1}; s.u = {1, 0, 0}; return s; }; auto S = [&](int f, float cap, float tr) { Type t = style(f, cap, c, M_FABRIC, INK, l); t.align = -1; t.track = tr; return t; };
        Type a = S(T_GEO, .225f, 0), d = S(T_GEOL, .225f, .02f); float wa = typeWidth("MILLER", a), wd = typeWidth("THEATRE", d), k = L / (wa + wd + .03f); a.sx = d.sx = k; type(b, at(.10f, 0), "MILLER", a); type(b, at(.10f, wa * k + .03f), "THEATRE", d);
        Type e = S(T_GEOL, .130f, 0); e.fit = L; type(b, at(-.13f, 0), "COLUMBIA UNIVERSITY", e); Type g = S(T_GEOL, .092f, .62f); g.sx = L / typeWidth("SCHOOL OF THE ARTS", g); type(b, at(-.345f, 0), "SCHOOL OF THE ARTS", g); });
}
void build(World& w) { }
}  // namespace
void signModels(World& w) { carved(w); metal(w); streetSigns(w); }
static Own reg({}, build, 1);
