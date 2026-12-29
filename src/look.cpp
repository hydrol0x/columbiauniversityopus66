// The look of a player (docs/ONLINE.md) as a PersonDraw. What comes in was written by somebody else's browser: every value is held within what the bodies and pictures can show.
#include "look.h"
#include "person.h"
#include "core.h"
#include <algorithm>
#include <cmath>
static bool colour(const Json& j, vec3& out) {      // "c08a6a", sRGB, into linear light
    if (j.t != Json::Str || j.s.size() != 6) return false; float c[3]; for (int k = 0; k < 3; k++) { int v = 0; for (int q = 0; q < 2; q++) { const char h = j.s[size_t(k * 2 + q)]; const int d = h >= '0' && h <= '9' ? h - '0' : h >= 'a' && h <= 'f' ? h - 'a' + 10 : h >= 'A' && h <= 'F' ? h - 'A' + 10 : -1; if (d < 0) return false; v = v * 16 + d; }
        const float s = float(v) / 255; c[k] = s < .04045f ? s / 12.92f : std::pow((s + .055f) / 1.055f, 2.4f); }
    out = {c[0], c[1], c[2]}; return true;
}
static int whole(const Json& j, int lo, int hi, int other) { return j.t == Json::Num && j.n >= lo && j.n <= hi ? int(j.n) : other; }
static float within(const Json& j, float lo, float hi, float other) { return j.t == Json::Num ? clampf(float(j.n), lo, hi) : other; }
bool lookDraw(const std::string& json, PersonDraw& d) {
    if (json.empty() || json.size() > 8192) return false; const Json j = Json::parse(json); if (j.t != Json::Obj) return false;
    // the colour of the skin in the middle of the face in each body's own head picture (median of cheeks and forehead, linear): what the wanted colour is divided by
    static const vec3 FACE[8] = {{.611f, .352f, .231f}, {.156f, .087f, .055f}, {.440f, .264f, .192f}, {.429f, .262f, .191f}, {.107f, .060f, .038f}, {.105f, .056f, .036f}, {.366f, .220f, .153f}, {.381f, .231f, .165f}};
    int b = whole(j["body"], 0, 7, 0); if (const int n = personBuilds(); n && b >= n) b = 0; d.build = uint8_t(b); const int hair = whole(j["hair"], 0, 15, 0);      // two heads of hair each; the player's body has one, and 1 is a shaved head; from 2 on every body can have them: ownhair.h
    d.height = within(j["height"], .84f, 1.15f, 1); d.wide = within(j["wide"], .88f, 1.12f, 1); d.outfit = uint8_t(whole(j["outfit"], 0, 2, PP_AUTUMN)); d.low = uint8_t(b ? whole(j["low"], 0, 6, 0) : 0); d.capOn = uint8_t(whole(j["cap"], 0, b ? 2 : 1, 0)); d.folds = b ? 1.f : 0.f;
    const Json& w = j["wear"]; const auto has = [&](const char* n) { if (w.t == Json::Arr) for (auto& q : w.a) if (q.s == n) return true; return false; };
    d.hood = has("hood"); d.bag = has("bag"); d.coat = b && has("coat"); d.cut = uint8_t(std::max<int>(COAT_WOOL, whole(j["cut"], COAT_BELT, COAT_QUILT, COAT_WOOL)));      /* the old belted cut hangs like a sweater over a skirt: nobody wears it any more, who asks for it gets the one with lapels */ d.finish = uint8_t(whole(j["finish"], 0, 2, 0)); d.gilet = b && !d.coat && d.outfit == PP_WINTER && has("gilet"); d.jacket = b && !d.coat && has("jacket"); d.scarf = b && has("scarf"); d.tote = b && has("tote"); d.sling = b && !d.bag && has("sling"); d.muffs = b && !d.capOn && has("muffs"); d.thing = d.beside = 0;
    if (d.coat) d.outfit = PP_AUTUMN; if (d.jacket) { d.outfit = PP_SUMMER; if (d.low && d.low < 5) d.low = 0; } if (d.coat || d.jacket || d.scarf) d.hood = false; if (d.outfit == PP_SUMMER) d.scarf = false;      // what goes together: as dress() in wardrobe.cpp has it
    // which picture of its cut a top of the cast has (TopStyle): the hood belongs to the sweatshirt that has one, coat and open jacket go over a plain one
    if (b) { const bool warm = d.outfit == PP_SUMMER, cool = d.outfit == PP_AUTUMN; if (cool && j["style"].t == Json::Num) d.hood = false; d.style = uint8_t(d.outfit == PP_WINTER || d.coat || d.jacket ? 0 : warm ? whole(j["style"], TEE_PLAIN, TEE_STRIPES, TEE_PLAIN) : whole(j["style"], TOP_CREW, TOP_ZIP, d.hood ? TOP_HOODIE : TOP_CREW)); d.hood = cool && d.style == TOP_HOODIE && !d.scarf && !d.coat; d.over = uint8_t(whole(j["over"], TOP_DENIM, TOP_ZIP, TOP_ZIP)); d.vest = warm && !d.jacket && has("vest"); if (d.vest) d.style = TEE_PLAIN; }
    d.skin = personSkin(b);  d.top = {.42f, .40f, .37f}; d.legs = {.06f, .10f, .22f}; d.shoes = {.5f, .49f, .46f}; d.bagC = {.02f, .02f, .025f}; d.cap = {.17f, .03f, .05f}; d.skirt = {.015f, .015f, .018f};
    vec3 c, skin = FACE[b]; if (colour(j["skin"], c)) { skin = c; const vec3 m = FACE[b]; const auto q = [](float a, float b) { return clampf(a / b, .08f, 9.f); }; d.skin = {q(c.x, m.x), q(c.y, m.y), q(c.z, m.z)}; }
    if (!colour(j["hairC"], c)) c = {.0052f, .0037f, .0028f}; d.glasses = uint8_t(whole(j["glasses"], 0, 5, 0)); if (vec3 g; colour(j["glassC"], g)) d.glassC = g; hairWear(d, d.capOn && b == 1 && hair == 1 ? 0 : hair, c, skin);
    const struct { const char* n; vec3* to; } cloth[] = {{"top", &d.top}, {"legs", &d.legs}, {"shoes", &d.shoes}, {"bagC", &d.bagC}, {"capC", &d.cap}, {"skirt", &d.skirt}}; for (auto& q : cloth) if (colour(j[q.n], c)) *q.to = c;
    for (vec3* q : {&d.top, &d.legs, &d.shoes, &d.bagC, &d.cap, &d.skirt}) { const float l = q->x * .3f + q->y * .59f + q->z * .11f; if (l > .60f) *q = *q * (.60f / l); *q = vmax(*q, vec3{.004f, .004f, .004f}); }      // white cloth throws back little more than half of the light, or its folds are burnt out
    if (!b) d.legs = {d.legs.x / .088f, d.legs.y / .106f, d.legs.z / .150f};      // the picture of the player's trousers is dark blue denim: its mean is taken out again
    else if (d.low == 0 || d.low == 5) { d.denim = whole(j["denim"], 0, 1, d.legs.z > d.legs.x * 1.6f && d.legs.z > .02f) != 0; if (d.denim) d.legs = d.legs * 1.29f; }      // the cast's cloth is grey, denim a little darker; blue trousers are jeans unless the look says no
    return true;
}
