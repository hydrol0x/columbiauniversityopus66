// Flowers, perennials and small shrubs of the warm half of the year (src/flora.cpp) and the beds they stand in (src/flora_beds.cpp)
#pragma once
#include "world.h"
void floraLibrary(World& w);
void flora(World& w, const char* species, float x, float y, float h = 0, float r = 0, Tint t = {}, float z = -1e9f);      // h, r: height and half width full grown, 0: as usual
bool floraOn(const std::string& proto, float day, Inst& i);      // false: nothing to be seen of it; else its size, flowers and colours on that day are written into the instance, which comes as it was set
constexpr uint8_t COLD_ONLY = 77;      // ex[3] of an evergreen that makes way for the summer planting (Renderer::setDay)
void floraBeds(World& w);
inline bool warmHalf(float day) { return day > 98 && day < 319; }      // prototypes whose name ends in _warm stand outside from early April to the middle of November, those in _cold in the other half
void onlyIn(World& w, const char* proto, bool warm, float x, float y, float r);      // the pieces of this kind within r of the place stand there in one half of the year only
void floraPlaza(World& w);      // flora_plaza.cpp
std::vector<vec3>& coldTrees();      // x, y, radius: small trees of the winter bed that stand hidden while its summer planting is out
inline bool coldTree(const vec3& p) { for (auto& q : coldTrees()) if ((p.x - q.x) * (p.x - q.x) + (p.y - q.y) * (p.y - q.y) < q.z * q.z) return true; return false; }
void warmShrub(World& w, const char* species, int id, float R, float H, vec3 p, float r, float h, float yaw, Tint t = {}, float r2 = 0);      // an evergreen of src/area_shrubs.cpp that stands there in the warm half only; R, H: its size as built, r, h (r2 across): the one wanted
void floraDoors(World& w);      // flora_doors.cpp
void floraLawns(World& w);      // flora_lawns.cpp
void floraEarl(World& w);      // area_mathcourt.cpp: the bed south of Earl Hall
