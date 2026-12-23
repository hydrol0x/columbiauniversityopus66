// Ground beside the engineering block. Its three buildings are in b_muddhall.cpp, b_compsci.cpp and b_cepsr.cpp.
#include "campus.h"
// the strip of terrace between Mudd and Amsterdam Avenue: the survey's paving stops at the building line and left a hole there
void muddGround(World& w) {
    auto& v = w.ground["panel"]; const float z = 46.2f; for (int k = 0; k < 7; k++) { const float a = mixf(173.2f, 195.3f, k / 7.f), b = mixf(173.2f, 195.3f, (k + 1) / 7.f); v.push_back({{112.2f, a, z}, {118.0f, a, z}, {118.0f, b, z}}); v.push_back({{112.2f, a, z}, {118.0f, b, z}, {112.2f, b, z}}); }
    auto& q = w.ground["pinkgranite"]; for (int k = 0; k < 22; k++) { const float a = 30.6f + 3.98f * k, b = a + 3.98f; q.push_back({{a, 198.38f, z}, {b, 198.38f, z}, {b, 198.64f, z}}); q.push_back({{a, 198.38f, z}, {b, 198.64f, z}, {a, 198.64f, z}}); }       // and stopped short of the parapet
}
