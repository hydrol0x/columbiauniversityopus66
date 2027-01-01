# makes the trial out of the release: engine/tree = release + own heads. Run again after every change of this file
import shutil,re,os,subprocess
R='/work/repo/'; T='/work/face/engine/tree/'
def edit(f,pairs):
    t=subprocess.run(['git','-C',R,'show','e301c249:'+f],capture_output=True,text=True,check=True).stdout
    for a,b in pairs:
        assert t.count(a)==1,(f,t.count(a),a[:90]); t=t.replace(a,b)
    if not os.path.exists(T+f) or open(T+f).read()!=t: open(T+f,'w').write(t); print('wrote',f)
edit('src/person.h',[
 ('int face = -1 /* whose own face: a slot of Renderer::setFace, -1 that of the body */;','int face = -1 /* whose own face: a slot of Renderer::setFace, -1 that of the body */; int head = 0 /* a head of their own (ownhead.cpp), 0 that of the body */; float mien[52] = {0}; vec2 gaze{0, 0}; bool trial = false;'),
])
edit('src/render.h',[
 ('friend struct BirdArt; ','friend struct OwnArt; friend struct BirdArt; '), ('public: static const int FACE = 512','public: int headAdd(int slot, const struct HeadData& h); void headDrop(int slot); /* ownhead.cpp */ static const int FACE = 512'),
 ('void loadPeople(); void sendPeople(const Camera& c);','struct { Prog p; Tex mix, half; GLuint fMix = 0, fHalf = 0; int box[4] = {0, 0, 0, 0}; bool near = false; } skin; bool skinNear(); void scatter(); /* ownskin.cpp */ void headsLoad(); void headsSee(const Camera& c, const vec4 pl[6]); void headsCast(const mat4& m, int map); void headsDraw(Prog& p, const std::function<int(const PersonDraw&)>& range, bool shadow); /* ownhead.cpp */ void loadPeople(); void sendPeople(const Camera& c);'),
])
edit('src/person.cpp',[
 ('bool head = false, under = false','bool bare = false /* a whole one without head and neck */; uint32_t neck[4] = {0, 0, 0, 0} /* corners at the end of each list that a head of its own brings with it */; bool head = false, under = false'),
 ('bool loose() const {','bool skull() const { return head && (what == 0 || (what > 2 && what < 6)); } /* head, eyes, brows and hair */ bool loose() const {'),
 ('        const size_t parts = S.part.size(); const auto add = [&](int b, int o, int hair, int cap, int low) {','        necks(); const size_t parts = S.part.size(); const auto add = [&](int b, int o, int hair, int cap, int low, bool bare = false) {'),
 ('w.hair = hair; w.ranges = 4; w.r[0] = {0, 0, 0};','w.hair = hair; w.bare = bare; w.ranges = 4; w.r[0] = {0, 0, 0};'),
 ('p.whole || p.loose() || !p.low != !low || !wears(p, d)) continue; const auto q = p.r[std::min(r, p.ranges - 1)]; for (uint32_t e = 0; e < q.count; e++)','p.whole || p.loose() || !p.low != !low || !wears(p, d) || (bare && p.skull())) continue; const auto q = p.r[std::min(r, p.ranges - 1)]; for (uint32_t e = 0; e < q.count - (bare ? p.neck[std::min(r, p.ranges - 1)] : 0); e++)'),
 ('for (int low = 0; low < 7; low++) add(b, -1, 0, 0, low + 1);','for (int low = 0; low < 7; low++) add(b, -1, 0, 0, low + 1);\n        for (int b = 1; b < int(S.cast.size()); b++) for (int o = 0; o < 3; o++) add(b, o, 0, 0, 0, true);'),
 ('(q.whole == 3 || (q.hair == people[size_t(k)].hair && q.whole == 1 + (people[size_t(k)].capOn > 0)))','(q.whole == 3 || (people[size_t(k)].head ? q.bare : !q.bare && q.hair == people[size_t(k)].hair && q.whole == 1 + (people[size_t(k)].capOn > 0)))'),
 ('(head || !people[size_t(k)].noHead || !q.head)) { rows.push_back(float(k)); j.n++; } if (j.n) jobs.push_back(j); }','(head || !people[size_t(k)].noHead || !q.head) && !(people[size_t(k)].head && q.skull())) { rows.push_back(float(k)); j.n++; } if (j.n && q.neck[r]) { const auto cut = std::partition(rows.begin() + j.first, rows.end(), [&](float k) { return people[size_t(k)].head > 0; }); const uint32_t with = uint32_t(cut - (rows.begin() + j.first)); if (with) jobs.push_back({j.p, j.r, j.first, with}); j.first += with; j.n -= with; } if (j.n) jobs.push_back(j); }'),
 ('const auto& r = j.p->r[j.r]; glDrawElementsInstanced','auto r = j.p->r[j.r]; if (j.p->neck[j.r] && people[size_t(rows[j.first])].head) r.count -= j.p->neck[j.r]; glDrawElementsInstanced'),
 ('return z < 4.5f ? 0 : z < 9.5f ? 1 : z < 26 ? 2 : 3; }, false);','return z < 4.5f ? 0 : z < 9.5f ? 1 : z < 26 ? 2 : 3; }, false); headsSee(cam, pl);'),
 ('std::fabs(q.x) < r && std::fabs(q.y) < r ? map || dot(d.at - sentFrom, d.at - sentFrom) > 9 * 9 ? 3 : 2 : -1; }, true);','std::fabs(q.x) < r && std::fabs(q.y) < r ? map || dot(d.at - sentFrom, d.at - sentFrom) > 9 * 9 ? 3 : 2 : -1; }, true); headsCast(m, map);'),
 ('    sentFrom = cam.p;','    sentFrom = cam.p; headsTrial(*this, people);'),
 ('std::vector<Corner>().swap(S.v); std::vector<uint32_t>().swap(S.i); f.on = true;','hairKeep(); std::vector<Corner>().swap(S.v); std::vector<uint32_t>().swap(S.i); f.on = true;'),
 ('std::string faceWindow() {','''void headsTrial(Renderer& r, std::vector<PersonDraw>& to);
// what of the skin below a head of its own covers: the last corners of each list of "hands" (ownhead.cpp)
static void necks() { for (auto& p : S.part) if (!p.whole && (p.name == "hands" || p.name.rfind("hands_", 0) == 0 || p.name == "handsvest")) for (int r = 0; r < p.ranges; r++) { auto& q = p.r[r]; const float low = S.cast[size_t(p.build)].rest[PB_NECK].z - .105f; std::vector<uint32_t> on, off; for (uint32_t k = q.first; k < q.first + q.count; k += 3) { bool up = true; for (uint32_t e = 0; e < 3; e++) { const float* v = S.v[S.i[k + e]].p; up &= v[2] > low && std::fabs(v[1]) < .19f; } auto& o = up ? off : on; o.insert(o.end(), &S.i[k], &S.i[k] + 3); } p.neck[r] = uint32_t(off.size()); std::copy(off.begin(), off.end(), std::copy(on.begin(), on.end(), S.i.begin() + q.first)); } }
// the bodies' own heads of hair and the skulls they were made for, kept for heads that come later (ownhair.cpp)
#include "ownhair.h"
std::vector<HairStock> gHair;
static void hairKeep() { if (!gHair.empty()) return; const size_t many = S.cast.size() * 2; gHair.resize(many); for (auto& p : S.part) { if (p.whole) continue; const auto put = [&](HairStock& h, int r, std::vector<HairCorner>& v, std::vector<uint32_t>& i) { const auto& q = p.r[std::min(r, p.ranges - 1)]; std::map<uint32_t, uint32_t> at; for (uint32_t k = q.first; k < q.first + q.count; k++) { auto f = at.emplace(S.i[k], uint32_t(v.size())); if (f.second) { HairCorner c; static_assert(sizeof c == sizeof(Corner), ""); memcpy(&c, &S.v[S.i[k]], sizeof c); v.push_back(c); } i.push_back(f.first->second); } };
    for (int s = 0; s < 2; s++) { HairStock& h = gHair[size_t(p.build * 2 + s)]; if (p.name == "head") { std::vector<HairCorner> v; std::vector<uint32_t> i; put(h, 0, v, i); for (auto& c : v) h.skull.push_back({c.p[0], c.p[1], c.p[2]}); h.tri = i; h.eye = (S.cast[size_t(p.build)].rest[38] + S.cast[size_t(p.build)].rest[39]) * .5f; } if (p.name == "hair" + std::to_string(s) || p.name == "hair" + std::to_string(s) + "top") for (int r = 0; r < 3; r++) put(h, r, h.v[r], h.i[r]); } } }
std::string faceWindow() {'''),
])
edit('src/main.cpp',[('|| faceLine(l, a.r) ||','|| faceLine(l, a.r) || headLine(l, a.r) ||'),('int crowdTest(','bool headLine(const std::string& l, struct Renderer& r); int crowdTest(')])
edit('shaders/light.frag',[('in vec2 vUV; layout(location = 0) out vec4 o;\n','in vec2 vUV;\n#ifndef SKIN\nlayout(location = 0) out vec4 o;\n#endif\n'),('\nvoid main() {\n','\n#ifdef SKIN\n#include "skinlight.glsl"\n#else\nvoid main() {\n')])
t=open(T+'shaders/light.frag').read(); open(T+'shaders/light.frag','w').write(t.rstrip('\n')+'\n#endif\n')
edit('src/render.cpp',[('bind(1, GL_TEXTURE_2D, depth.id, pBlur, "uDepth"); pass(pBlur','bind(1, GL_TEXTURE_2D, depth.id, pBlur, "uDepth"); bind(2, GL_TEXTURE_2D, g1.id, pBlur, "uG1"); pass(pBlur'),('tick("light"); if (!(skip & SKIP_MIRROR))','if (skinNear()) scatter(); tick("light"); if (!(skip & SKIP_MIRROR))'),
 ('strcmp(fs, "unpack.frag")) text[1] = single(text[1]);','strcmp(fs, "unpack.frag") && def.find("SKIN") == std::string::npos) text[1] = single(text[1]);')])
