// A shop room as one model. Its floor, walls, lamps' ceiling and prints are baked into a model of its own ("rm_..."); the furniture stands in it as instances only where one can make it out, and from fifteen metres on
// the model carries a rough copy of it. So a room costs one draw from across the street, however much stands in it.
#pragma once
#include <map>
#include "world.h"
namespace p1 {
struct RoomParts { std::map<std::string, Mesh> shell, rough; }; inline RoomParts& roomParts() { static RoomParts p; return p; }
inline bool hasPart(const std::string& n) { return roomParts().shell.count(n) || roomParts().rough.count(n); }
inline void addPart(World& w, Proto&& p) {      // a model of one level is part of the shell; of three levels the last becomes the rough copy
    if (p.nlod == 1 || p.name.rfind("in_frame", 0) == 0 || p.name.rfind("wr_door", 0) == 0 || p.name.rfind("in_notices", 0) == 0) { roomParts().shell[p.name] = std::move(p.lod[0]); return; } Mesh& r = p.lod[p.nlod - 1]; Mesh s = r; for (auto& v : s.v) v.p = v.p - unpackN(v.n) * .007f; roomParts().rough[p.name] = std::move(s);      /* a little smaller than the thing itself, so that both do not lie in one plane where one takes over from the other */
    for (int l = 1; l < p.nlod; l++) p.lod[l] = Mesh{}; p.nlod = 1; p.dist[0] = 11; p.body = 8; w.addProto(std::move(p)); }
struct RoomMesh { World& w; vec3 o; float yaw, seed; Tint c; float depth, lamps = 0, width = 0 /* of the front */; MeshBuilder near_, far_; std::vector<vec4> taken;
    // x along the front from the middle of the room, y into it from the wall, z over the floor
    void bake(MeshBuilder& to, const Mesh& m, float x, float y, float turn, float hw) { const float c = std::cos(turn), s = std::sin(turn); const uint32_t n0 = uint32_t(to.v.size()); for (Vtx v : m.v) { const vec3 p{v.p.x + v.u * hw, v.p.y, v.p.z}, n = unpackN(v.n); v.p = {x + p.x * c - p.y * s, y + p.x * s + p.y * c, p.z}; v.n = packN({n.x * c - n.y * s, n.x * s + n.y * c, n.z}); v.u = v.v = 0; to.v.push_back(v); } for (uint32_t i : m.i) to.i.push_back(n0 + i); }
    void part(const std::string& n, float x, float y, float turn = 0, float hw = 0) { auto& P = roomParts(); if (auto q = P.shell.find(n); q != P.shell.end()) { bake(near_, q->second, x, y, turn, hw); return; } auto q = P.rough.find(n); if (q == P.rough.end()) return; const int id = w.proto(n); if (id < 0) return;
        static const char* const stands[] = {"in_table", "in_booth", "in_plant", "in_rail", "in_books", "in_wine", "in_desk", "in_cartons", "in_salon", "in_crates", "in_shelf", "in_ledge", "wr_aisle", "wr_count", "wt_nail_f", "wt_nail_m", "wt_gall_m", "wt_gall_f", "wt_paper_f", "wt_copy_f", "wt_copy_m", "wt_cake_f"}; bool on = false; for (auto* s : stands) on |= n.rfind(s, 0) == 0;
        if (on) { const float c = std::cos(turn), s = std::sin(turn); vec4 b{1e9f, 1e9f, -1e9f, -1e9f}; for (auto& v : q->second.v) if (v.p.z > .03f && v.p.z < 1.5f) { const float X = x + v.p.x * c - v.p.y * s, Y = y + v.p.x * s + v.p.y * c; b = {std::min(b.x, X), std::min(b.y, Y), std::max(b.z, X), std::max(b.w, Y)}; } const float g = .05f; for (auto& o : taken) if (b.x < o.z - g && b.z > o.x + g && b.y < o.w - g && b.w > o.y + g) return; taken.push_back(b); }      // where something stands already nothing else is put
        if (y < 6.8f) bake(far_, q->second, x, y, turn, 0);
        const float a = std::cos(yaw), b = std::sin(yaw); w.put(id, {o.x + x * a - y * b, o.y + x * b + y * a, o.z}, yaw + turn, 0, 0, c, 1, seed, 6, 1 + int(clampf(y, 0, 20) * 10)); auto& i = w.inst[size_t(id)].back(); i.c[3] = uint8_t(clampf(depth * 10, 0, 255)); i.ex[2] = 70; }
    void close() { if (near_.i.empty()) return; static int count = 0; Proto p; p.name = "rm_" + std::to_string(count++); p.nlod = 2; p.dist[0] = 15; p.dist[1] = 72; p.shadow = p.collide = false; p.radius = 2; p.lod[0].v = near_.v; p.lod[0].i = near_.i; p.lod[1] = p.lod[0]; const uint32_t n0 = uint32_t(near_.v.size()); auto& f = p.lod[1]; f.v.insert(f.v.end(), far_.v.begin(), far_.v.end()); for (uint32_t i : far_.i) f.i.push_back(n0 + i);
        const int id = w.addProto(std::move(p)); w.put(id, o, yaw, 0, lamps, c, 1, seed, 6, 255); auto& i = w.inst[size_t(id)].back(); i.c[3] = uint8_t(clampf(depth * 10, 0, 255)); i.ex[2] = 70;
        if (const int f = w.proto("rm_far"); f >= 0 && width > 0) { const float a = std::cos(yaw), b = std::sin(yaw); w.put(f, {o.x - b * .23f, o.y + a * .23f, o.z + 1.75f}, yaw, width / 2, 1.75f, c, 1, seed, 6, 35); auto& q = w.inst[size_t(f)].back(); q.c[3] = i.c[3]; q.ex[2] = 70; } }      // beyond 70 m all rooms are one model: the picture on a pane behind the glass
};
}
