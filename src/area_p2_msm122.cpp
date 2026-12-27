// Manhattan School of Music on 122nd Street: the porch beside the eastern wing, after photographs of 2011, 2018 and 2021 (Commons and Flickr, looked at only): two round columns on square blocks, a plain entablature, a balcony with an iron rail,
// steps up between the columns; a band painted grey along the foot of the wall with louvres low in it. The red awning of 2011 and 2018 is gone on the picture of 2021. Guess: the leaves of the door, which no picture shows, and the sizes, taken
// from the windows beside it.
#include "kit_p2.h"
#include "doorkit.h"
#include "doorware.h"
#include "lettering.h"
#include "railkit.h"
#include "rooms.h"
#include "signkit.h"
#include "wallfit.h"
namespace p2 {
// F: the wall set back between the wings, x along it. Its own opening of 1.9 by 2.75 m over zf is cut by the caller
void msmPorch(World& w, const Face& F, float x, float zf, Tint st) {
    auto& m = w.st; const Mat S = M_LIMESTONE; auto on = [&](Tint t) { m.frame({F.o.x, F.o.y, 0}, F.yaw); m.tint = t; }; auto gz = [&](float a, float y) { const vec3 p = fp(F, a, y, 0); return w.groundZ(p.x, p.y); };
    const float CX = 1.22f, CY = -2.0f, zh = zf + 3.35f, ze = zh + .52f, X = 1.62f, g0 = std::min(gz(x - 1.6f, -2.4f), gz(x + 1.6f, -2.4f)); on(st);
    for (float s : {-1.f, 1.f}) { const float a = x + s * CX; m.box({a - .36f, CY - .36f, g0 - .4f}, {a + .36f, CY + .36f, zf + .16f}, S, 16); m.box({a - .39f, CY - .39f, zf + .16f}, {a + .39f, CY + .39f, zf + .22f}, S, 0); m.lathe({{.33f, zf + .22f}, {.345f, zf + .26f}, {.32f, zf + .31f}, {.285f, zf + .33f}, {.295f, zf + .37f}, {.262f, zf + .40f}, {.258f, zf + 1.4f}, {.225f, zh - .22f}, {.245f, zh - .20f}, {.245f, zh - .17f}, {.225f, zh - .15f}, {.228f, zh - .11f}, {.30f, zh - .06f}}, 30, {a, CY, 0}, S); m.box({a - .32f, CY - .32f, zh - .06f}, {a + .32f, CY + .32f, zh}, S, 0);
        m.box({a - .27f, -.09f, zf}, {a + .27f, .01f, zh - .12f}, S, 48); m.box({a - .31f, -.12f, zh - .12f}, {a + .31f, .01f, zh}, S); m.box({a - .31f, -.12f, zf}, {a + .31f, .01f, zf + .20f}, S, 16); }
    m.box({x - X, CY - .34f, zh}, {x + X, .01f, zh + .30f}, S, 32); m.box({x - X - .05f, CY - .39f, zh + .13f}, {x + X + .05f, .01f, zh + .17f}, S); m.box({x - X - .10f, CY - .44f, zh + .30f}, {x + X + .10f, .01f, zh + .38f}, S); m.box({x - X - .24f, CY - .58f, zh + .38f}, {x + X + .24f, .01f, ze}, S); for (int k = 0; k < 24; k++) { const float u = x - X - .06f + (2 * X + .12f) * (k + .5f) / 24; m.box({u - .04f, CY - .49f, zh + .31f}, {u + .04f, CY - .43f, zh + .375f}, S, 8); }
    { m.tint = {}; m.frame({0, 0, 0}); const float a = X + .16f, d = CY - .50f; auto V = [&](float u, float y) { return fp(F, x + u, y, ze); }; rk::Rail r = rk::iron(.125f, .014f); r.h = .98f; r.t = {31, 32, 33}; r.collide = false; r.mids = {.10f, .78f}; r.barLo = .10f; r.barHi = .94f; rk::rail(w, {V(-a, -.02f), V(-a, d), V(a, d), V(a, -.02f)}, r); }
    // floor of the porch and its steps between the blocks
    on({208, 197, 178}); const float g = gz(x, CY - .6f), H = std::max(.3f, zf - g); const int n = std::max(2, int(H / .16f + .5f)); const float r = H / n, T = .30f; m.box({x - CX + .36f, CY - .30f, g0 - .4f}, {x + CX - .36f, .30f, zf}, M_GRANITE, 16); m.box({x + CX + .36f, CY - .30f, g0 - .4f}, {x + 1.86f, .01f, zf}, M_GRANITE, 16); for (float s : {-1.f, 1.f}) m.box({std::min(x + s * (CX - .36f), x + s * X), CY + .36f, g0 - .4f}, {std::max(x + s * (CX - .36f), x + s * X), .01f, zf}, M_GRANITE, 16); for (int k = 1; k < n; k++) m.box({x - CX + .36f - .001f, CY - .30f - T * k, g0 - .4f}, {x + CX - .36f + .001f, CY - .28f - T * (k - 1), zf - r * k}, M_GRANITE, 16);
    m.tint = {46, 45, 44}; m.box({x - .78f, -1.25f, zf}, {x + .78f, -.30f, zf + .013f}, M_RUBBER, 16);
    // a pair of dark metal leaves with a light over them
    m.tint = {}; m.frame({0, 0, 0}); const Tint DK{44, 42, 39}; dk::Spec d; d.name = "p2_msm122"; d.frame = .07f; d.w = 1.76f; d.h = 2.12f; d.stile = .11f; d.tint = DK; d.ware = dk::LONG; d.kick = .20f; d.hz = 1.05f; d.rows = {{.26f, 1.99f}}; dk::put(w, d, fp(F, x, .20f, zf), F.yaw); on(DK); const float zt = zf + 2.19f; m.box({x - .95f, .15f, zt}, {x + .95f, .26f, zt + .07f}, M_PAINT, 8 | 3); m.box({x - .95f, .15f, zf + 2.69f}, {x + .95f, .26f, zf + 2.75f}, M_PAINT, 8 | 3); for (float u : {-.92f, 0.f, .92f}) m.box({x + u - .03f, .16f, zt + .07f}, {x + u + .03f, .26f, zf + 2.70f}, M_PAINT, 8 | 48); m.frame({0, 0, 0}); hallPane(w, fp(F, x, .225f, zf + 2.47f), F.yaw, .92f, .24f, .37f);
    on({60, 0, 0}); m.lathe({{0, -.07f}, {.11f, -.06f}, {.14f, 0}}, 16, {x, -1.0f, zh - .005f}, M_LAMPGLOW); on(st); m.quad({x - X, -.01f, zh - .004f}, {x + X, -.01f, zh - .004f}, {x + X, CY, zh - .004f}, {x - X, CY, zh - .004f}, S); m.tint = {}; m.frame({0, 0, 0}); w.lights.push_back({fp(F, x, -1.0f, zh - .3f), 6.f, {1.f, .84f, .62f}, 420});
    on(DK); Type t; t.face = T_GILL; t.cap = .050f; t.ink = {226, 224, 216}; const float u = x - CX - .75f, zs = gz(u, -.5f) + 1.55f; m.tint = {120, 34, 38}; rplate(m, u - .34f, u + .34f, zs - .16f, zs + .16f, -.012f, 0, .008f, M_PAINT); type(m, ahead(u, -.0135f, zs + .050f), "MANHATTAN", t); type(m, ahead(u, -.0135f, zs - .025f), "SCHOOL OF MUSIC", t); t.cap = .034f; type(m, ahead(u, -.0135f, zs - .105f), "ENTER AT 130 CLAREMONT", t); m.tint = {}; m.frame({0, 0, 0});
}
}
