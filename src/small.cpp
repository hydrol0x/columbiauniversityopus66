// Two thirds of the two million copies of things are litter: grit, blown leaves, crumbs, seen a few dozen metres far. On a telephone they were half of what the page holds for all copies.
// A model's copies are open (World::inst) while they are sorted or a day asks for others, and closed (Renderer::small) between that; who draws asks Renderer::copyOf.
#include "small.h"
#include "render.h"
#include "quality.h"
bool strewn(const std::string& n) { for (const char* s : {"wind_", "litter_", "bark_spill"}) if (!n.compare(0, strlen(s), s)) return true; return false; }
bool SmallRow::close(const std::vector<Inst>& I) {
    if (I.empty()) return false; Inst e = I[0]; vec3 a = e.p, b = e.p; float s = e.scale, t = e.scale;
    for (const Inst& i : I) { if (i.hw != e.hw || i.hh != e.hh || i.c[3] != e.c[3] || memcmp(i.ex, e.ex, 4) || !(i.seed >= 0 && i.seed <= 1)) return false; a = vmin(a, i.p); b = vmax(b, i.p); s = std::min(s, i.scale); t = std::max(t, i.scale); }
    const vec3 w = b - a; if (w.x > 8192 || w.y > 8192 || w.z > 200 || t - s > 2) return false;
    lo = a; step = {w.x / 16777215, w.y / 16777215, w.z / 65535}; s0 = s; s1 = (t - s) / 255; same = e; v.resize(I.size()); v.shrink_to_fit(); const auto at = [](float q, float from, float by, float most) { return by > 0 ? uint32_t(std::min(most, std::max(0.f, float(std::floor(double(q - from) / double(by) + .5))))) : 0u; };
    for (size_t k = 0; k < I.size(); k++) { const Inst& i = I[k]; double y = double(i.yaw) / (2 * 3.14159265358979); y -= std::floor(y); v[k] = {at(i.p.x, a.x, step.x, 16777215) << 8 | at(i.scale, s0, s1, 255), at(i.p.y, a.y, step.y, 16777215) << 8 | i.c[0], uint16_t(at(i.p.z, a.z, step.z, 65535)), uint16_t(uint32_t(y * 65536 + .5) & 65535), uint16_t(std::min(65535.f, i.seed * 65536)), i.c[1], i.c[2]}; }
    return true;
}
void Renderer::closeCopies(size_t k) {
    static const bool off = getenv("COPIES40") != nullptr; if (off || !gPacked || !gPhone /* never on a computer */ || k >= world->inst.size() || world->inst[k].empty() || !strewn(world->protos[k].name)) return; if (small.size() < world->inst.size()) small.resize(world->inst.size());
    static double was = 0, now = 0; const size_t n = world->inst[k].size(); if (!small[k].close(world->inst[k])) { if (getenv("SMALLTELL")) fprintf(stderr, "stays open: %s, %zu\n", world->protos[k].name.c_str(), n); return; } std::vector<Inst>().swap(world->inst[k]); was += double(n) * 40e-6, now += double(n) * 16e-6; if (getenv("SMALLTELL")) fprintf(stderr, "closed: %s, %zu; %.1f -> %.1f MB\n", world->protos[k].name.c_str(), n, was, now);
}
void Renderer::openCopies(size_t k) {
    if (k >= small.size() || small[k].v.empty()) return; auto& I = world->inst[k]; I.resize(small[k].v.size()); for (size_t j = 0; j < I.size(); j++) small[k].open(j, I[j]); std::vector<SmallRow::One>().swap(small[k].v);
}
