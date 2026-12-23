p='src/b_pulitzer.cpp'; s=open(p).read()
def cut(a,b,new,incl=False):
    global s
    i=s.index(a); j=s.index(b,i); s=s[:i]+new+s[j+(len(b) if incl else 0):]
def sub1(a,b):
    global s
    assert s.count(a)>=1,a[:100]; s=s.replace(a,b,1)
# ---- base windows
cut('    fixedProto(w, "pz_dhb", {{45, [](MeshBuilder& m) {','    float h3 = (Z3H - Z3) / 2',r'''    static const char* const DHB[4] = {"pz_dhb0", "pz_dhb1", "pz_dhb2", "pz_dhb3"};      // base windows: white board round thin white sashes, a roller blind drawn down to four different heights over a dark room
    for (int v = 0; v < 4; v++) fixedProto(w, DHB[v], {{60, [=](MeshBuilder& m) { sashWindow(m, HB, (JB[11] - JB[4]) / 2, v == 0 ? 0 : v == 1 ? .30f : v == 2 ? .52f : .66f, .11f, .10f, 0); }}, {700, [=](MeshBuilder& m) { sashWindow(m, HB, (JB[11] - JB[4]) / 2, v == 0 ? 0 : v == 1 ? .30f : v == 2 ? .52f : .66f, .11f, .10f, 1); }}}, false, false, false);
    static const char* const WN[4] = {"pz_wn0", "pz_wn1", "pz_wn2", "pz_wn3"};
    for (int v = 0; v < 4; v++) fixedProto(w, WN[v], {{60, [=](MeshBuilder& m) { sashWindow(m, HN, (NBED[10] - NBED[6]) / 2, v == 0 ? 0 : v == 1 ? .42f : v == 2 ? .70f : 1.f, .07f, .07f, 0); }}, {700, [=](MeshBuilder& m) { sashWindow(m, HN, (NBED[10] - NBED[6]) / 2, v == 0 ? 0 : v == 1 ? .42f : v == 2 ? .70f : 1.f, .07f, .07f, 1); }}}, false, false, false);
''')
sub1('void jambs(MeshBuilder& m,',r'''// double-hung sashes in a white painted board. blind: part of the opening covered by a blind, from the head; bd: width of the board at the sides, dp: how far it stands before the glass
void sashWindow(MeshBuilder& m, float a, float h, float blind, float bd, float dp, int l) {
    const float ze = h - 2 * h * blind, y1 = .035f; auto pane = [&](float z0, float z1, float y, int coat) { if (z1 - z0 < .01f) return; m.tint = {uint8_t(coat), 0, 0}; m.quad({-a + bd, y, z0}, {a - bd, y, z0}, {a - bd, y, z1}, {-a + bd, y, z1}, M_GLASS); };
    pane(0, std::max(0.f, ze), 0, 17); pane(std::max(0.f, ze), h, 0, 14); pane(-h, std::min(0.f, ze), y1, 17); pane(std::min(0.f, ze), 0, y1, 14);      // the lower sash hangs behind the upper one
    auto bx = [&](float x0, float x1, float y0, float y1, float z0, float z1, Tint t) { m.tint = t; m.box({x0, y0, z0}, {x1, y1, z1}, M_SASH, 8 | (l ? 16 | 32 : 0)); }; const Tint W{226, 227, 226}, S{212, 214, 214}; const float t = .042f;
    for (int s = -1; s <= 1; s += 2) { bx(s < 0 ? -a : a - bd, s < 0 ? -a + bd : a, -dp, .06f, -h, h, W); bx(s < 0 ? -a + bd : a - bd - t, s < 0 ? -a + bd + t : a - bd, -.030f, .02f, 0, h, S); bx(s < 0 ? -a + bd : a - bd - t, s < 0 ? -a + bd + t : a - bd, .008f, .05f, -h, 0, S); }
    bx(-a + bd, a - bd, -dp * .8f, .05f, h - .045f, h, W); bx(-a + bd, a - bd, -.030f, .02f, h - .085f, h - .045f, S); bx(-a + bd, a - bd, -.034f, .05f, -.020f, .022f, W); bx(-a + bd, a - bd, .005f, .05f, -h, -h + .095f, S); bx(-a + bd, a - bd, -dp, .05f, -h, -h + .035f, W); m.tint = {};
}
void jambs(MeshBuilder& m,''')
sub1('const float W3 = .71f, HB = .69f, HN = .665f;','const float W3 = .71f, HB = .69f, HN = .665f, NBED[12] = {38.4f, 39.55f, 40.23f, 40.90f, 41.60f, 42.28f, 42.95f, 43.60f, 44.27f, 44.95f, 45.62f, 45.86f};      // NBED: beds of the smooth stone on the walks (38 to 42 s)\nconst float EBED[12] = {38.4f, 39.10f, 39.80f, 40.49f, 41.19f, 41.88f, 42.58f, 43.27f, 43.97f, 44.67f, 45.37f, 45.80f};      // and on the east front\nconst float XW_ = 0;')
s=s.replace('\nconst float XW_ = 0;','')
# ---- grille basket
cut('    fixedProto(w, "pz_grille", {{26,','    fixedProto(w, "pz_slot",',r'''    fixedProto(w, "pz_grille", {{24, [](MeshBuilder& m) { basket(m, HN - .02f, 1.32f, 8, 18, true); }}, {60, [](MeshBuilder& m) { basket(m, HN - .02f, 1.32f, 8, 18, false); }}, {180, [](MeshBuilder& m) { basket(m, HN - .02f, 1.32f, 4, 9, false); }}});
''')
sub1('void vestibule(MeshBuilder& m,',r'''void basket(MeshBuilder& m, float a, float h, int nx, int nz, bool round) {      // window grille of flat bars that stands before the wall, returns to it at the sides and swells over the sill
    m.tint = {42, 42, 44}; const float r = nx < 6 ? .016f : .010f; const vec2 p[7] = {{.01f, h}, {-.075f, h - .10f}, {-.075f, -h + .52f}, {-.10f, -h + .36f}, {-.165f, -h + .20f}, {-.15f, -h + .06f}, {-.02f, -h}};
    for (int k = 0; k <= nx; k++) { float x = -a + 2 * a * k / nx; for (int q = 0; q < 6; q++) { vec2 u = p[q], v = p[q + 1]; m.quad({x - r, v.x, v.y}, {x + r, v.x, v.y}, {x + r, u.x, u.y}, {x - r, u.x, u.y}, M_IRON); if (round) { m.quad({x + r, v.x, v.y}, {x + r, v.x + .014f, v.y}, {x + r, u.x + .014f, u.y}, {x + r, u.x, u.y}, M_IRON); m.quad({x - r, v.x + .014f, v.y}, {x - r, v.x, v.y}, {x - r, u.x, u.y}, {x - r, u.x + .014f, u.y}, M_IRON); } } }
    auto at = [&](float z) { for (int q = 0; q < 6; q++) if (z <= p[q].y && z >= p[q + 1].y) return mixf(p[q].x, p[q + 1].x, (p[q].y - z) / std::max(1e-4f, p[q].y - p[q + 1].y)); return -.02f; };
    for (int k = 0; k <= nz; k++) { float z = h - 2 * h * k / nz, y = at(z); m.box({-a, y - .006f, z - r}, {a, y + .008f, z + r}, M_IRON, 8 | (round ? 0 : 16 | 32)); for (int s = -1; s <= 1; s += 2) if (y < -.03f) m.box({s * a - .007f, y, z - r}, {s * a + .007f, .05f, z + r}, M_IRON, 4 | 8 | (round ? 0 : 16)); } m.tint = {};
}
void vestibule(MeshBuilder& m,''')
# ---- gate
cut('void gate(MeshBuilder& m, int l) {','const float APW = 1.26f',r'''void gate(MeshBuilder& m, int l) {      // two leaves of flat scrollwork: in every tier four squared scrolls turn about a medallion; the lobby is lit behind the right leaf
    const float a = 1.05f, H = 4.12f, z0 = .36f, z1 = H - .10f; const int NT = 7; m.tint = {52, 34, 22}; m.quad({-a, .34f, 0}, {a, .34f, 0}, {a, .34f, H}, {-a, .34f, H}, M_SIGN);
    auto lit = [&](float x0, float z0, float x1, float z1, float e, Tint t) { m.tint = t; m.quad({x0, .34f - e, z0}, {x1, .34f - e, z0}, {x1, .34f - e, z1}, {x0, .34f - e, z1}, M_SIGN); };
    lit(-.02f, .3f, a, 3.75f, .01f, {150, 92, 40}); lit(-.75f, 1.35f, -.10f, 2.9f, .01f, {74, 44, 26}); if (l < 2) { lit(.10f, .3f, .98f, 2.95f, .02f, {216, 142, 62}); lit(.55f, .9f, .96f, 2.75f, .03f, {248, 184, 96}); lit(.10f, 3.55f, .28f, 3.70f, .03f, {255, 236, 190}); lit(.70f, 3.58f, .84f, 3.68f, .03f, {255, 226, 160}); }
    const Tint IR{40, 38, 42}; m.tint = IR; for (int s = -1; s <= 1; s += 2) { auto bx = [&](float x0, float x1, float y, float a, float b) { m.box({s < 0 ? -x1 : x0, y, a}, {s < 0 ? -x0 : x1, .05f, b}, M_IRON, 8); };
        bx(.010f, .070f, -.03f, 0, H); bx(a - .07f, a, -.03f, 0, H); bx(.07f, a - .07f, -.025f, 0, .06f); bx(.07f, a - .07f, -.005f, .06f, z0 - .04f); bx(.07f, a - .07f, -.025f, H - .10f, H); const float X0 = .07f, W = a - .14f, TH = (z1 - z0) / NT; if (l == 2) { for (int t = 0; t <= NT; t++) bx(X0, X0 + W, -.01f, z0 + TH * t - .03f, z0 + TH * t + .03f); for (int k = 1; k < 4; k++) bx(X0 + W * k / 4 - .03f, X0 + W * k / 4 + .03f, 0, z0, z1); continue; }
        for (int t = 0; t <= NT; t++) bx(X0, X0 + W, -.018f, z0 + TH * t - .022f, z0 + TH * t + .022f);
        for (int t = 0; t < NT; t++) { float cz = z0 + TH * (t + .5f), hx = W / 4, hz = TH / 4 - .012f; float mx = s * (X0 + W / 2);
            auto bar = [&](float x0, float zz0, float x1, float zz1) { m.quad({std::min(x0, x1), -.006f, std::min(zz0, zz1)}, {std::max(x0, x1), -.006f, std::min(zz0, zz1)}, {std::max(x0, x1), -.006f, std::max(zz0, zz1)}, {std::min(x0, x1), -.006f, std::max(zz0, zz1)}, M_IRON); }; const float q = .0135f;
            for (int k = 0; k <= 4; k++) bar(s * (X0 + W * k / 4) - q * .8f, cz - TH / 2, s * (X0 + W * k / 4) + q * .8f, cz + TH / 2); bar(mx - W / 2, cz - q * .7f, mx + W / 2, cz + q * .7f);
            for (int u = 0; u < 4; u++) for (int e = -1; e <= 1; e += 2) { float cx = s * (X0 + W * (u + .5f) / 4), c2 = cz + e * (TH / 4), dir = (u < 2) ? 1.f : -1.f, in = dir * s; float xo = cx - in * hx * .36f, xi = cx + in * hx * .34f, zo = c2 + e * hz * .72f, zi = c2 - e * hz * .66f, xm = cx - in * hx * .02f;      // a squared scroll: down the outer side, across, up and in
                bar(xo - q, zi, xo + q, zo); bar(xo, zo - q, xi, zo + q); bar(xi - q, c2 - e * hz * .1f, xi + q, zo); bar(xm, c2 - e * hz * .1f - q, xi, c2 - e * hz * .1f + q); bar(xo, zi - q, cx + in * hx * .30f, zi + q); if (!l) bar(cx + in * hx * .30f - q, zi, cx + in * hx * .30f + q, zi + e * hz * .34f); }
            const int n = l ? 6 : 10; for (int k = 0; k < n; k++) { float g0 = 2 * PI * k / n, g1 = 2 * PI * (k + 1) / n; m.tri({mx, -.026f, cz}, {mx + .062f * std::cos(g0), -.012f, cz + .062f * std::sin(g0)}, {mx + .062f * std::cos(g1), -.012f, cz + .062f * std::sin(g1)}, M_IRON); } } }
    m.tint = {};
}
''')
# ---- doors: colour, inner mouldings, plates
sub1('DOOR{138, 108, 91}','DOOR{158, 104, 72}, STEELB{84, 100, 118}')
i=s.index('    fixedProto(w, "pz_door", {{35,'); j=s.index('    // west doorway: a pair of wrought iron gates',i)
s=s[:i]+r'''    fixedProto(w, "pz_door", {{35, [](MeshBuilder& m) { entrance(m, 0); }}, {400, [](MeshBuilder& m) { entrance(m, 1); }}}, false, true);
'''+s[j:]
sub1('void twigs(MeshBuilder& m,',r'''// the varnished doors: four lights over a double leaf, each leaf a tall pane in a moulded frame over a raised panel and a brass plate; blue steel angles stand in the corners of the reveal
void entrance(MeshBuilder& m, int l) {
    const float a = 1.05f, H = 4.12f, T = 2.46f; const Tint D2{128, 80, 54}, D3{176, 120, 84}; auto bx = [&](float x0, float x1, float y0, float z0, float z1, Tint t, Mat mt = M_WOOD) { m.tint = t; m.box({x0, y0, z0}, {x1, .06f, z1}, mt, 8); };
    bx(-a, -a + .09f, -.17f, 0, H, STEELB, M_PAINT); bx(a - .09f, a, -.17f, 0, H, STEELB, M_PAINT); if (!l) for (int s = -1; s <= 1; s += 2) bx(s < 0 ? -a + .02f : a - .06f, s < 0 ? -a + .06f : a - .02f, -.185f, 0, H, {62, 76, 94}, M_PAINT);
    bx(-a + .09f, -a + .17f, -.05f, 0, H, DOOR); bx(a - .17f, a - .09f, -.05f, 0, H, DOOR); bx(-a + .09f, a - .09f, -.05f, H - .11f, H, D2); bx(-a + .09f, a - .09f, -.075f, T, T + .15f, DOOR); bx(-.045f, .045f, -.045f, T + .15f, H - .11f, DOOR); bx(-a + .17f, a - .17f, -.040f, 3.19f, 3.26f, DOOR);
    auto frame = [&](float x0, float x1, float z0, float z1, float t, float y, Tint c) { bx(x0, x0 + t, y, z0, z1, c); bx(x1 - t, x1, y, z0, z1, c); bx(x0 + t, x1 - t, y, z0, z0 + t, c); bx(x0 + t, x1 - t, y, z1 - t, z1, c); };
    if (!l) for (int s = -1; s <= 1; s += 2) for (int q = 0; q < 2; q++) frame(s < 0 ? -a + .17f : .045f, s < 0 ? -.045f : a - .17f, q ? 3.26f : T + .15f, q ? H - .11f : 3.19f, .025f, -.015f, D3);
    for (int s = -1; s <= 1; s += 2) { float x0 = s < 0 ? -a + .17f : .010f, x1 = s < 0 ? -.010f : a - .17f; if (l) { bx(x0, x1, -.02f, 0, .95f, DOOR); bx(x0, x0 + .12f, -.02f, .95f, T, DOOR); bx(x1 - .12f, x1, -.02f, .95f, T, DOOR); bx(x0, x1, -.03f, .03f, .27f, {255, 214, 120}, M_BRONZE); continue; }
        bx(x0, x0 + .12f, -.02f, .02f, T, DOOR); bx(x1 - .12f, x1, -.02f, .02f, T, DOOR); bx(x0 + .12f, x1 - .12f, -.02f, .02f, .30f, DOOR); bx(x0 + .12f, x1 - .12f, -.02f, .80f, .97f, DOOR); bx(x0 + .12f, x1 - .12f, -.02f, T - .13f, T, DOOR);
        frame(x0 + .12f, x1 - .12f, .97f, T - .13f, .035f, -.034f, D3); frame(x0 + .155f, x1 - .155f, 1.005f, T - .165f, .018f, -.008f, D2); bx(x0 + .12f, x1 - .12f, .015f, .30f, .80f, D2); frame(x0 + .12f, x1 - .12f, .30f, .80f, .028f, -.030f, D3); bx(x0 + .185f, x1 - .185f, -.008f, .365f, .735f, DOOR);
        const Tint BR{255, 206, 110}; bx(x0 + .015f, x1 - .015f, -.027f, .03f, .27f, BR, M_BRONZE); float px = s * .075f; bx(px - .034f, px + .034f, -.028f, .84f, 1.26f, BR, M_BRONZE); m.box({px - .012f, -.085f, .95f}, {px + .012f, -.065f, 1.16f}, M_BRONZE); for (float z : {.955f, 1.135f}) m.box({px - .009f, -.075f, z}, {px + .009f, -.02f, z + .02f}, M_BRONZE); }
    vestibule(m, a - .08f, H, l); m.tint = {};
}
void twigs(MeshBuilder& m,''')
open(p,'w').write(s)
