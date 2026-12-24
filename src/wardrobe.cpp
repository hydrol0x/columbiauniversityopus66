// Who somebody of the crowd is and what they have on: by their number, how warm it is and whether it rains. The shares and colours were counted by eye in the films of 23 October 2023 and of September:
// more than half the trousers black, tops mostly black, grey, navy, white and denim, one in ten in a strong colour; padded jackets, denim jackets and sweatshirts on the same day.
#include "person.h"
#include "core.h"
#include <algorithm>
#include <cmath>
static vec3 rgb(uint32_t c) { auto l = [](uint32_t v) { return std::pow(float(v) / 255, 2.2f); }; return {l(c >> 16 & 255), l(c >> 8 & 255), l(c & 255)}; }
struct Dye { float share; uint32_t c; };
template <int N> static vec3 pick(const Dye (&d)[N], float f) { float s = 0; for (auto& q : d) s += q.share; f *= s; for (auto& q : d) if ((f -= q.share) <= 0) return rgb(q.c); return rgb(d[N - 1].c); }
int personOf(uint32_t id) { static const int n = personBuilds(); return n > 1 ? 1 + int(hash2(int(id), 77) % uint32_t(n - 1)) : 0; }
void dress(PersonDraw& d, uint32_t id, float T, bool wet) {
    // the cast of tools/person/cast.json (1 to 4 women, 5 to 7 men): how tall each is on the average, and their hair
    static const struct { float tall; uint32_t hair[4]; } CAST[8] = {{1, {0x5a4030, 0x2a2422, 0x8a6a48, 0x40342c}}, {.945f, {0x2a2422, 0x201c1c, 0x3a2820, 0x4a3024}}, {.925f, {0x201c1c, 0x2a2422, 0x3a2c26, 0x5a4030}}, {.94f, {0x8a6a48, 0x9a9490, 0x6a4a34, 0xb09470}}, {.915f, {0x9a9490, 0xb8b4b0, 0x504844, 0x7a7470}}, {1.02f, {0x1c1818, 0x201c1c, 0x2a2422, 0x241e1c}}, {.975f, {0x201c1c, 0x2a2624, 0x5a5654, 0x302824}}, {1, {0xb8b4b0, 0xd0ccc8, 0x8a8684, 0xa09a94}}};
    static const Dye TOP[] = {{27, 0x1a1b1e}, {9, 0x34373c}, {11, 0x222a3e}, {16, 0xe4e2dc}, {10, 0x909398}, {5, 0x5e6e84}, {4, 0x97a6b8}, {5, 0xb3a68e}, {3, 0x5a5c48}, {2, 0x9e1f2c}, {2, 0x2c5a44}, {1.5f, 0x2f6468}, {1.5f, 0xc09a3c}, {2, 0xc9a2a0}, {1.5f, 0x5e2a34}, {1, 0x4c4270}};
    static const Dye COAT[] = {{44, 0x17181b}, {14, 0x222838}, {11, 0x3c4046}, {8, 0x565944}, {8, 0xa89674}, {5, 0xcfcbc0}, {3, 0x5a2630}, {2, 0x98222c}, {2, 0x2c5458}, {2, 0x7f92a6}, {1, 0xb8923c}};
    static const Dye LEG[] = {{46, 0x1b1c1f}, {12, 0x46587a}, {11, 0x7088a8}, {6, 0x98aec6}, {6, 0x30343c}, {6, 0xa8946c}, {4, 0x787c80}, {3, 0x5c6040}, {2, 0xdedad0}, {1, 0xb02430}, {1, 0xc88a30}};
    static const Dye SHORT[] = {{25, 0x1b1c1f}, {20, 0x7088a8}, {18, 0xb0a07c}, {14, 0x3a4660}, {9, 0x787c80}, {6, 0x5c6040}, {5, 0xdedad0}}, SKIRT[] = {{36, 0x1c1d20}, {16, 0xdcd6ca}, {12, 0x5a6c84}, {9, 0x262e42}, {8, 0x6e5a46}, {7, 0x5a5c48}, {4, 0x5e2a34}, {3, 0x9e1f2c}, {2, 0xc09a3c}, {2, 0x2c5a44}};
    static const Dye TIGHTS[] = {{60, 0x17171a}, {10, 0x3a3a40}, {12, 0x7a1c30}, {8, 0x222c44}, {5, 0x46543e}}, SHOE[] = {{26, 0xc9c6be}, {40, 0x222224}, {13, 0x6a4a34}, {15, 0x8a8a88}, {3, 0xa03038}, {3, 0x8aa4be}}, BAG[] = {{54, 0x1b1c1f}, {12, 0x3c4046}, {11, 0x222a3e}, {6, 0x7a6248}, {5, 0x5a5c48}, {4, 0x8c2630}, {3, 0x2f6468}, {2, 0xc9a2a0}, {2, 0xc09a3c}}, TOTE[] = {{50, 0xe2dccb}, {16, 0x1c1d20}, {10, 0x222c44}, {6, 0x7a2a30}, {6, 0x3a4c40}, {8, 0xb89a70}};
    Rng r(id * 131 + 7); const int b = personOf(id); const auto& c = CAST[b & 7]; const bool woman = b > 0 && b < 5; d.build = uint8_t(b); d.hair = uint8_t(b == 3 ? 1 : b && b != 6 ? hash2(int(id), 78) & 1 : 0);      // the other one of these two hangs over the eyes
    d.own = hashf(int(id), 97); d.folds = 1; d.height = clampf(c.tall * (1 + .034f * r.gauss()), .85f, 1.14f); d.wide = clampf(1 + .045f * r.gauss(), .92f, 1.11f); const float tone = r.range(.80f, 1.06f), red = r.range(-.04f, .04f); d.skin = vec3{tone, tone * (.98f - red), tone * (.97f - 1.6f * red)} * personSkin(b); d.hairC = rgb(c.hair[r.i(4)]) * 1.6f;
    const float own = T + clampf(r.gauss(), -2.f, 2.f) * 3.5f - (wet ? 2 : 0), way = r.f(); d.outfit = own > 20 ? PP_SUMMER : own > 9 ? (way < .22f ? PP_WINTER : way > .95f && own > 14 ? PP_SUMMER : PP_AUTUMN) : own > 4 && way < .3f ? PP_AUTUMN : PP_WINTER;      // the padded jacket belongs to October too
    d.hood = d.outfit != PP_AUTUMN || r.f() < .45f; d.tail = d.outfit == PP_WINTER && r.f() < (own < 5 ? .42f : wet ? .3f : .08f); d.top = d.outfit == PP_WINTER ? pick(COAT, r.f()) : pick(TOP, r.f()); if (d.top.x + d.top.y + d.top.z > .5f) d.tail = false;      // a long coat is a dark one
    const float l = r.f(); d.low = own > 17 ? (woman ? l < .24f ? 2 : l < .33f ? 4 : l < .60f ? 1 : 0 : l < .48f ? 1 : 0) : woman && !d.tail ? l < .13f ? 3 : l < .19f ? 4 : 0 : 0; const float q = r.f(); d.skirt = pick(SKIRT, q); if (d.outfit != PP_WINTER && l < .12f) { d.skirt = d.top; d.hood = d.outfit == PP_SUMMER; }      // a dress
    d.legs = d.low == 1 ? pick(SHORT, q) : d.low > 2 ? pick(TIGHTS, q) : pick(LEG, q); d.shoes = pick(SHOE, r.f());
    const float carries = r.f(); d.bag = carries < .36f; d.tote = carries > .84f; d.bagC = d.tote ? pick(TOTE, r.f()) : pick(BAG, r.f()); d.muffs = r.f() < .12f; { const float cold = r.f(); d.capOn = T < 5 ? cold < .45f ? 1 : 0 : cold < .13f ? 2 : cold < .15f && T < 14 ? 1 : 0; } if (d.capOn) d.muffs = false; d.cap = pick(BAG, r.f()); if (d.capOn && b == 1) d.hair = 0;
    for (vec3* c_ : {&d.top, &d.legs, &d.skirt, &d.bagC, &d.cap}) { const float l_ = c_->x * .3f + c_->y * .59f + c_->z * .11f; *c_ = mix(vec3{l_, l_, l_}, *c_, .78f); }      // worn and washed: nothing in the films is as strong in colour as new cloth
}
