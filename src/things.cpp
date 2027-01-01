#include "things.h"
#include <GLFW/glfw3.h>
namespace things {
int wheel() { static const int w = ring::add("Things", GLFW_KEY_Q, GLFW_GAMEPAD_BUTTON_RIGHT_BUMPER); return w; }
void draw(ring::Pen& p, Sign s) {
    switch (s) {
    case HANDS: p.line({-.34f, -.10f}, {-.34f, -.58f}, .17f); p.line({-.12f, -.14f}, {-.12f, -.78f}, .17f); p.line({.10f, -.14f}, {.10f, -.76f}, .17f); p.line({.32f, -.10f}, {.32f, -.60f}, .17f); p.box({-.44f, -.18f}, {.42f, .62f}, .24f); p.line({-.36f, .30f}, {-.70f, -.04f}, .18f); break;
    case DRONE: for (float x : {-1.f, 1.f}) for (float y : {-1.f, 1.f}) { p.line({x * .14f, y * .10f}, {x * .58f, y * .44f}, .11f); p.loop({x * .62f, y * .48f}, .30f, .065f); p.disc({x * .62f, y * .48f}, .08f); } p.box({-.17f, -.34f}, {.17f, .34f}, .10f); break;
    case BOARD: p.path({{-.88f, -.22f}, {-.62f, .02f}, {.62f, .02f}, {.88f, -.22f}}, .15f); for (float x : {-.46f, .46f}) { p.disc({x, .26f}, .155f); p.line({x, .05f}, {x, .2f}, .10f); } break;
    case POGO: p.line({0, -.80f}, {0, .20f}, .13f); p.line({-.36f, -.74f}, {.36f, -.74f}, .13f); p.line({-.34f, .20f}, {.34f, .20f}, .13f); p.path({{-.13f, .32f}, {.13f, .41f}, {-.13f, .50f}, {.13f, .59f}, {0, .68f}}, .07f); p.line({0, .68f}, {0, .84f}, .12f); break;
    case WASHER: p.line({-.80f, .44f}, {-.06f, -.02f}, .13f); p.line({-.62f, .32f}, {-.42f, .66f}, .13f); p.line({-.06f, -.02f}, {.10f, -.12f}, .20f); for (int k = -2; k <= 2; k++) { const float t = -.53f + k * .16f; p.line({.10f + .22f * std::cos(t), -.12f + .22f * std::sin(t)}, {.10f + .84f * std::cos(t), -.12f + .84f * std::sin(t)}, .06f); } break;
    case SLED: p.line({-.72f, -.14f}, {.52f, -.14f}, .15f); p.path({{-.78f, .46f}, {.50f, .46f}, {.76f, .36f}, {.84f, .12f}, {.70f, -.12f}, {.52f, -.14f}}, .10f); for (float x : {-.46f, .22f}) p.line({x, -.10f}, {x, .44f}, .10f); break;
    case SNOWBALL: p.disc({.12f, -.08f}, .46f); p.line({-.88f, .20f}, {-.50f, .12f}, .07f); p.line({-.82f, .44f}, {-.42f, .34f}, .07f); p.line({-.66f, .66f}, {-.26f, .54f}, .07f); break;
    case CHALK: p.line({-.62f, .62f}, {.34f, -.34f}, .34f); p.tri({.24f, -.62f}, {.62f, -.24f}, {.70f, -.70f}); p.path({{-.10f, .74f}, {.14f, .60f}, {.36f, .76f}, {.60f, .62f}, {.80f, .74f}}, .09f); break;
    case OWL: { p.box({-.42f, -.50f}, {.42f, .70f}, .36f); p.tri({-.42f, -.10f}, {-.40f, -.80f}, {-.02f, -.46f}); p.tri({.42f, -.10f}, {.40f, -.80f}, {.02f, -.46f}); const vec4 c = p.col; p.col = {1 - c.x, 1 - c.y, 1 - c.z, c.w}; p.disc({-.19f, -.22f}, .155f); p.disc({.19f, -.22f}, .155f); p.tri({-.07f, -.04f}, {.07f, -.04f}, {0, .12f}); p.col = c; p.disc({-.19f, -.22f}, .07f); p.disc({.19f, -.22f}, .07f); break; }
    case UMBRELLA: p.arc({0, .06f}, .72f, -PI / 2, PI / 2, .13f); p.path({{-.72f, .06f}, {-.36f, -.08f}, {0, .06f}, {.36f, -.08f}, {.72f, .06f}}, .10f); p.line({0, -.76f}, {0, .60f}, .10f); p.arc({.14f, .60f}, .14f, PI / 2, 3 * PI / 2, .10f); break;
    case COFFEE: p.tri({-.40f, -.42f}, {.40f, -.42f}, {.28f, .76f}); p.tri({-.40f, -.42f}, {.28f, .76f}, {-.28f, .76f}); p.box({-.48f, -.62f}, {.48f, -.46f}, .07f); p.box({-.36f, -.78f}, {.36f, -.60f}, .07f); break;
    default: break;
    }
}
}
