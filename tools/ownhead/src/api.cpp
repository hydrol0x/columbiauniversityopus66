// The way in from the page (web/ownhead/worker.js) and from the lab (tools/ownhead/own.py): plain functions with numbers and places in memory.
#include "head.h"
#ifdef __EMSCRIPTEN__
#include <emscripten.h>
#define OUT extern "C" EMSCRIPTEN_KEEPALIVE
#else
#define OUT extern "C" __attribute__((visibility("default")))
#endif
extern Thing front_; static Person* P = nullptr; static Thing hair_, beard_, glasses_; static Bytes colr, fold_; static Vec<float> keptF; static Vec<double> keptD; static Vec<u8> keptB;
// the model, unpacked, and the three pictures of the mean skin: colour as RGB, pores as grey, folds as RGB, each 1024 x 1024
OUT int own_set() { return SET; }
OUT int own_load(const u8* model, int size, const u8* skin, const u8* pore, const u8* folds) {
    if (!M.load(model, size)) return 0; if (M.set != SET) return -1; const int S = 1024; M.a0 = Img(S, S, 3); M.pore = Img(S, S); M.fold = Img(S, S, 3); for (int i = 0; i < S * S; i++) { M.pore.a[i] = pore[i] / 255.f * .5f - .25f; for (int k = 0; k < 3; k++) { M.a0.a[i * 3 + k] = skin[i * 3 + k] / 255.f * 3.2f - 2.2f; M.fold.a[i * 3 + k] = folds[i * 3 + k] / 255.f; } } sheet(S); return 1;
}
// a framed picture N x N, RGBA, of which x0..x1, y0..y1 lies inside of the photograph
static Vec<u8> raw; OUT void own_begin(int N, const u8* rgba, double x0, double y0, double x1, double y1) {
    delete P; P = new Person; hair_ = beard_ = glasses_ = Thing(); P->N = N; P->code = Img(N, N, 3); P->ins = Img(N, N); for (int y = 0; y < N; y++) for (int x = 0; x < N; x++) { P->ins.at(x, y) = (float)(clamp(std::min(x + 1., x1) - std::max<double>(x, x0), 0., 1.) * clamp(std::min(y + 1., y1) - std::max<double>(y, y0), 0., 1.)); }
    raw.assign(rgba, rgba + (size_t)N * N * 4);
}
// Whether the picture has no colours: round the face everything of one lightness has one hue, a brown one in old photographs (at most 1.5 of 255 off it; coloured ones have 1.6 to 40)
static bool noColours(const Person& s, const Vec<unsigned char>& raw) {
    const int N = s.N; double x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9; for (int i = 0; i < 468; i++) x0 = std::min(x0, s.p[i][0]), x1 = std::max(x1, s.p[i][0]), y0 = std::min(y0, s.p[i][1]), y1 = std::max(y1, s.p[i][1]); const double w = std::max(x1 - x0, y1 - y0) * .25; Vec<float> v[16][2]; for (int y = std::max(0, (int)(y0 - w)); y < std::min<double>(N, y1 + w); y += 3) for (int x = std::max(0, (int)(x0 - w)); x < std::min<double>(N, x1 + w); x += 3) { const unsigned char* q = &raw[((size_t)y * N + x) * 4]; const int b = (q[0] + q[1] + q[2]) / 48; if (b < 1 || b > 14) continue; v[b][0].push_back((float)q[0] - q[1]); v[b][1].push_back((float)q[1] - q[2]); }
    double off = 0, n = 0; for (auto& b : v) for (auto& c : b) { if (c.size() < 30) continue; const double m = middle(c); for (float d : c) off += std::abs(d - m), n++; } return n > 500 && off / n < 1.55;
}
OUT void own_points(const double* p) { memcpy(P->p, p, sizeof P->p); const int N = P->N; quieten(raw, N, P->ins, P->p); P->lin = srgbToLinear(raw.data(), N, N, 4); for (size_t i = 0; i < P->code.n(); i++) for (int k = 0; k < 3; k++) P->code.a[i * 3 + k] = raw[i * 4 + k] / 255.f; P->colourless = noColours(*P, raw); raw = Vec<u8>(); }
static Img imgOf(const float* a, int w, int h, int c) { Img o(w, h, c); memcpy(o.a.data(), a, o.a.size() * 4); return o; }
// what the segmenter saw in the whole frame and in the head alone (x0, y0 to x1, y1): 6 numbers a place
OUT void own_masks(const float* m1, int w1, int h1, const float* m2, int w2, int h2, int x0, int y0, int x1, int y1) { segments(*P, imgOf(m1, w1, h1, 6), imgOf(m2, w2, h2, 6), x0, y0, x1, y1); }
OUT void own_beard(int on) { P->shaven = !on; beard_ = Thing(); }      // 0: the beard off, in the skin's picture too
OUT void own_smile(int on) { P->wish = on; P->smile = on < 0 ? smiles(*P) : on; }      // 1 the picture's smile with its teeth, 0 the lips closed, -1 (also if nobody asks) as the picture has it
OUT int own_finer(const double* p, int n) { if (n != M.finer.n) return 0; P->finer.assign(p, p + (size_t)n * 3); return 1; }      // points of another net, before step 0: x and y in the framed picture and how far off they may be, pixels each. The shape then comes from them; everything else keeps the 478
OUT void own_lens(double focal, double least) { P->lens = focal; P->least = least; }      // before step 0, in pixels of the framed picture; 0: not known
OUT void own_ends(double below) { if (P) P->ends = below; }      // before step 4, see Person::ends
OUT void own_choose(double lighter, int style, int body, int tied, int sort) { P->body = body; P->wantSort = sort; P->wantTied = tied; P->lighter = clamp(lighter, -1., 1.); P->style = style; hair_ = beard_ = glasses_ = Thing(); }      // then the steps from the colour (2) on once more
// further pictures: own_sides(0) before the first of them; for each as for the main one, then own_sides(1) and the steps 0 to 2. The main one comes last
OUT int own_sides_many() { return sidesMany(); } OUT int own_sides_how(int i) { return sidesHow(i); }      // after step 2: what became of each (sides.cpp)
OUT int own_sides(int on) { if (!on) sidesNone(); else if (P) P->aside = true, P->wish = 0; return sidesMany(); }
// The skin is the longest step (4 of 11 s). Whoever chooses a body, hair, a beard or glasses by hand asks for the same skin again: it is kept as it was before the later steps painted on it
static struct Kept {
    bool on = false; double lighter = 0; bool shaven = false, smile = false, toneAsk = false; int wish = -1, sides = 0; Img l, bU, scalpU, beard; Vec<double> cheek; double sure = 0, hang = 0, mou = 0; bool gotHairtone = false; V3 hairtone, hgain;
    bool same(const Person& s) const { return on && lighter == s.lighter && shaven == s.shaven && smile == s.smile && wish == s.wish && sides == sidesMany(); }
    void take(const Person& s) { on = true; lighter = s.lighter; shaven = s.shaven; smile = s.smile; wish = s.wish; sides = sidesMany(); l = s.l; bU = s.bU; scalpU = s.scalpU; beard = s.beard; cheek = s.cheek; sure = s.sure; toneAsk = s.toneAsk; hang = s.hang; mou = s.mou; gotHairtone = s.gotHairtone; hairtone = s.hairtone; hgain = s.hgain; }
    void give(Person& s) const { s.l = l; s.bU = bU; s.scalpU = scalpU; s.beard = beard; s.cheek = cheek; s.sure = sure; s.toneAsk = toneAsk; s.hang = hang; s.mou = mou; s.gotHairtone = gotHairtone; s.hairtone = hairtone; s.hgain = hgain; }
} skin_;
OUT int own_step(int k) {      // one after the other; 0 when there is none left
    Person& s = *P; switch (k) {
    case 0: skin_ = Kept(); s.smile = s.wish < 0 ? smiles(s) : s.wish; jawToEdge(s); solveShape(s); return 1; case 1: placeShape(s); if (s.smile) mouthEven(s, s.V); findSkull(s); fitEars(s); return 1; case 2: if (!s.aside && skin_.same(s)) { skin_.give(s); return 1; } colour(s); if (s.aside) return 1; beardEdge(s); skin_.take(s); return 1; case 3: { bool on = s.smile; s.smile = false; atRest(s, smiles(s) ? .42 : .65); Vec<int16_t> rest = s.move; if (on) s.smile = true, atRest(s); lidsOf(s, rest); teethLight(s); return 1; } case 4: s.fell = hairAsSeen(s, hair_); return 1; case 5: makeBeard(s, beard_); if (!beard_.on && front_.on) beard_ = front_; return 1; case 6: makeGlasses(s, glasses_); return 1; case 7: finish(s, colr, fold_); return 1; } return 0;
}
static int size_ = 0; OUT int own_size() { return size_; }      // of what own_get gave last, in bytes
template<class T> static const void* give(const Vec<T>& v) { size_ = (int)(v.size() * sizeof(T)); return v.data(); }
static const void* giveF(const Places& v) { keptF.resize(v.size() * 3); for (size_t i = 0; i < v.size(); i++) for (int k = 0; k < 3; k++) keptF[i * 3 + k] = (float)v[i][k]; return give(keptF); }
static const void* give8(const Img& a, bool linear) { keptB.resize(a.a.size()); for (size_t i = 0; i < a.a.size(); i++) keptB[i] = toByte(linear ? toCode(a.a[i]) : a.a[i]); return give(keptB); }
// The tone of arms and hands: that of the cheeks and the brow in the finished picture of the skin, which is what one sees beside them. s.tone, what the whole skin is painted with, is a little less red. Only places as light as skin count, neither brows nor stubble, hair or gleam; what cheeks have more than that is blush
static V3 bodyTone(const Person& s, const Vec<u8>& picture) {
    const V3 t(std::exp(s.tone.x), std::exp(s.tone.y), std::exp(s.tone.z)); if (picture.size() != 1024 * 1024 * 3) return t; static const int AT[3][4] = {{320, 410, 520, 600}, {610, 700, 520, 600}, {430, 590, 800, 860}}; const double l0 = std::log(.25 * t.x + .65 * t.y + .10 * t.z); Vec<float> v[3]; int all = 0;
    for (auto& r : AT) for (int y = r[2]; y < r[3]; y += 2) for (int x = r[0]; x < r[1]; x += 2) { const u8* q = &picture[((size_t)y * 1024 + x) * 3]; double c[3]; for (int k = 0; k < 3; k++) { const double u = q[k] / 255.; c[k] = std::max(1e-4, u <= .04045 ? u / 12.92 : std::pow((u + .055) / 1.055, 2.4)); } all++; if (std::abs(std::log(.25 * c[0] + .65 * c[1] + .10 * c[2]) - l0) > .35) continue; for (int k = 0; k < 3; k++) v[k].push_back((float)std::log(c[k])); }
    if (v[0].size() * 4 < (size_t)all) return t; V3 o; for (int k = 0; k < 3; k++) o[k] = std::min(1., std::exp(s.tone[k] + clamp(middle(v[k]) - s.tone[k], -.15, .15))); return o;
}
// what: a name; part: 0 hair, 1 beard, 2 glasses; range: 0 near to 2 far
OUT const void* own_get(const char* what, int part, int range) {
    std::string w = what; size_ = 0; if (!P) return nullptr; Person& s = *P; Thing& t = part == 0 ? hair_ : part == 1 ? beard_ : glasses_; Mesh& m = t.r[clamp(range, 0, 2)]; auto D = [&](std::initializer_list<double> l) { keptD.assign(l); return give(keptD); };
    const Far far(s); /* what goes into the file is brought to the proportions of some metres; all else is as it was fitted */
    if (w == "move") { static Vec<int16_t> v; v = s.move; for (size_t i = 0; i < M.cp.size() && i * 3 + 2 < v.size(); i++) { const V3 q = M.cp[i], d = far(q + V3(v[i * 3], v[i * 3 + 1], v[i * 3 + 2]) * 5e-5) - q; for (int k = 0; k < 3; k++) v[i * 3 + k] = (int16_t)clamp(std::lround(d[k] / 5e-5), -32767l, 32767l); } return give(v); }
    if (w == "colr") return give(colr.a); if (w == "fold") return give(fold_.a); if (w == "lids") return give(s.lids); if (w == "light") return give(s.light);
    if (w == "look") { Vec<double> q; for (V3 v : {V3(std::exp(s.tone.x), std::exp(s.tone.y), std::exp(s.tone.z)), s.hairtone, s.gotBrow ? s.browtone : s.hairtone, s.iris[0], s.iris[1], bodyTone(s, colr.a), far(s.pivot[0]), far(s.pivot[1])}) for (int k = 0; k < 3; k++) q.push_back(v[k]); keptD = q; return give(keptD); }
    if (w == "cam") { keptD.assign(&s.view.m[0][0], &s.view.m[0][0] + 16); const double r = far.z1 / far.z0, more = far.z1 - far.z0; const V3 on = unit(V3(s.view.m[3][0], s.view.m[3][1], s.view.m[3][2])), eye = s.view.eye - on * (more * SCALE); for (int j = 0; j < 4; j++) keptD[j] *= r, keptD[4 + j] *= r; keptD[11] -= more * (20 + .05) / (.05 - 20); keptD[15] += more; for (int k = 0; k < 3; k++) keptD.push_back(eye[k]); return give(keptD); }      // the photograph's camera goes back as far, with a longer lens
    if (w == "fit") return D({s.dist + (far.z1 - far.z0) * SCALE, s.cam.f * far.z1 / far.z0, s.res, s.sizeId, s.sizeEx, s.open, s.nodded, s.top0, s.hairarea, s.crown[0], s.crown[1], s.crown[2], s.cutfrac, s.hang, s.mou, s.expo, s.gap, (double)s.whites, s.whiteOf.x, s.whiteOf.y, s.whiteOf.z, s.gz[0][0], s.gz[0][1], s.gz[1][0], s.gz[1][1], s.toneSure, (double)s.smile, s.tied, (double)s.fell, s.match, s.sure, s.sureBare, (double)s.toneAsk});
    if (w == "match") return D({hairMatch(s, hair_)});
    if (w == "sort") return D({(double)s.sort, s.sortSure, (double)s.sort2, s.sortSure2, s.sorts[0], s.sorts[1], s.sorts[2], s.sorts[3], s.sorts[4], s.sorts[5], s.sorts[6], s.sorts[7]}); if (w == "what") { keptB.assign(s.what.begin(), s.what.end()); return give(keptB); }
    if (w == "seen") return giveF(s.V); if (w == "rest") return giveF(s.Vr); if (w == "engine") return giveF(s.P); if (w == "l") return give(s.l.a); if (w == "w") return give(s.w.a); if (w == "mask") return give(s.mask.a); if (w == "beardmask") return give(s.beard.a); if (w == "ci") return give(s.ci);
    if (!t.on) return nullptr; if (w == "grown") { static Vec<u8> b; b = t.grown; far.strands(b); return give(b); } if (w == "thing") return D({(double)t.kind, (double)t.flags, (double)t.lens[0], (double)t.lens[1], (double)t.lens[2], (double)t.lens[3], (double)t.colour.w, (double)t.colour.h, (double)t.metal, (double)t.frame[0], (double)t.frame[1], (double)t.frame[2]}); if (w == "p") { static Places p; p = m.p; if (far.z1 > far.z0) for (V3& v : p) { v = far(v); v.z -= 1.6; for (int k = 0; k < 3; k++) v[k] = std::round(v[k] * 5000) / 5000; v.z += 1.6; } return giveF(p); } if (w == "n") return giveF(m.n); if (w == "way") return giveF(m.way); if (w == "open") return give(m.open); if (w == "uv") return give(m.uv); if (w == "skull") return give(m.skull); if (w == "tint") return give(m.tint); if (w == "piece") return give(m.piece); if (w == "tri") return give(m.tri); if (w == "colour") return give8(t.colour, true); if (w == "cover") return give8(t.cover, false);
    return nullptr;
}
OUT u8* own_alloc(int n) { return (u8*)malloc(n); }
OUT void own_free(void* p) { free(p); }
