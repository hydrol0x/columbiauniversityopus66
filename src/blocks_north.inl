// Houses between Riverside Drive and Claremont Avenue north of 122nd Street, part of area_blocks.cpp. Bays, storeys and materials are read from photographs taken along
// the Drive (view lines set out from known corners), heights from the lidar survey; the lower storeys behind the trees follow the ones that show.
bool northPlan(const Building& b, Plan& P, float E, float gm) {
    const Tint DK{40, 42, 44}, STN{216, 206, 188}, SPN{104, 122, 128}; auto put = [&](Orn o) { P.orn.push_back(o); }; auto brick = [&](Mat m, Tint t, Tint st, Tint sash) { P.body = m; P.bt = t; P.st = P.tr = st; P.sash = sash; };
    // storeys counted down from the sill of the uppermost window
    auto down = [&](float top, float pitch, float h, int base, int f) { std::vector<Fl> v; for (float s = top; s > gm + 2.4f; s -= pitch) v.push_back({s - .74f, s, s + h, f}); v.push_back({gm - 6, gm + .8f, std::min(gm + 2.7f, v.back().z0 - .35f), base}); std::reverse(v.begin(), v.end()); P.fl = v; };
    P.shop = 0; P.blind = .5f;
    switch (b.bin) {
    case 1080813: {                                              // slab of 1961 behind International House: plain buff brick, one window every 2.7 m, white metal sashes
        brick(M_BRICK_PALE, {206, 188, 158}, {204, 190, 166}, {226, 226, 222}); P.cor = C_NONE; P.par = .5f; P.ac = .16f; P.door = false; P.fl = storeys(gm, gm + 3.7f, E, std::max(6, int((E - gm - 3.7f) / 2.66f + .5f)), .86f, 1.42f, STONE | BARE, SILL, SILL, SILL);
        for (int s : {1, 3}) for (float y = 578.2f; y < 618; y += 2.7f) { P.wat[s].push_back(y); P.wpat[s] += 's'; } for (int s : {0, 2}) for (float x = -297.6f; x < -249; x += 2.95f) { P.wat[s].push_back(x); P.wpat[s] += int(P.wat[s].size()) % 4 == 2 ? 'w' : 's'; } return true; }
    case 1059869: {                                              // two buff wings to the Drive: three bays each, tied by metal panels under pointed heads, shaped gables
        brick(M_BRICK_PALE, {218, 202, 174}, {222, 212, 192}, DK); P.back = M_BRICK_PALE; P.bkt = {236, 230, 214}; down(50.2f, 3.3f, 2.0f, STONE, 0); size_t N = P.fl.size(); P.fl[N - 1].f = BELT; P.fl[N - 2].f = ARCH; P.fl[2].f = BELT; P.awin = "win_arch"; P.cor = C_PLAIN; P.corH = .3f; P.corP = .12f; P.par = 1.0f; P.ac = .08f; P.cut = true; P.jt = {160, 148, 128}; P.yard = 1;
        P.wpat[3] = "pspbsb"; P.wat[3] = {621.7f, 624.6f, 627.5f, 635.9f, 638.9f, 641.9f}; P.wpat[3] = "psppsp";
        for (float u : P.wat[3]) { const bool wide = std::fabs(std::fabs(u - (u < 631 ? 624.6f : 638.9f)) - 2.95f) < .1f; const float hw = wide ? 1.075f : .56f; for (size_t k = 2; k + 3 < N; k++) put({'v', 3, u, hw, P.fl[k].head, P.fl[k + 1].sill - .10f, 0, 1, SPN, M_PAINT}); for (float s : {-1.f, 1.f}) put({'c', 3, u + s * (hw + .15f), .10f, P.fl[1].sill, P.fl[N - 2].head - .3f, 0, 1, STN}); }
        for (float c : {624.6f, 638.9f}) { put({'t', 3, c, 2.1f, E + .55f, E + 2.0f, .16f, 1, STN, M_BRICK_PALE}); put({'k', 3, c, 1.0f, E + .25f}); } return true; }
    case 1059879: {                                              // red brick, stone keyed round every window, deep dark cornice on brackets
        brick(M_BRICK_RED, {196, 150, 140}, {214, 206, 190}, {206, 204, 196}); down(E - 3.35f, 3.3f, 1.95f, STONE | RUST, KEYD); size_t N = P.fl.size(); P.fl[N - 1].f = BELT | KEYD; P.fl[1].f = BELT | KEYD; P.cor = C_METAL; P.corH = 1.3f; P.corP = 1.15f; P.ct = {40, 40, 42}; P.par = .5f; P.ac = .12f; P.cut = true; P.yard = 1; P.stoop = .5f; P.pat[3] = "sdsdpsspdsds"; return true; }
    case 1059878: case 1059877: {                                // a pair of red houses: broad three-part windows tied by grey-green metal, narrow ones between with panels of brick and stone, a high red parapet over a stone string
        P.copy = 1059877; brick(M_BRICK_RED, {186, 132, 122}, {222, 214, 196}, {54, 58, 60}); const float B = E - 2.3f; down(B - 2.35f, 3.3f, 2.0f, STONE | RUST, KEYD); size_t N = P.fl.size(); P.fl[N - 1].f = BELT | KEYD; P.fl[1].f = BELT | KEYD; P.cor = C_THIN; P.corZ = B + .32f; P.corH = .32f; P.corP = .14f; P.ct = STN; P.par = .3f; P.ac = .12f; P.cut = true; P.yard = 1; P.stoop = .5f;
        const float c = b.bin == 1059878 ? 697.05f : 730.15f; const float at[9] = {-14.1f, -10.55f, -7.05f, -3.5f, 0, 3.5f, 7.05f, 10.55f, 14.1f}; for (int k = 0; k < 9; k++) { const bool t = k % 2 == 0; const float u = c + at[k], hw = t ? 1.52f : .56f; P.wat[3].push_back(u); P.wpat[3] += t ? 't' : 's';
            for (size_t q = 1; q + 2 < N; q++) { const float a = P.fl[q].head, e = P.fl[q + 1].sill; if (t) put({'v', 3, u, hw, a + .02f, e - .10f, 0, 1, SPN, M_PAINT}); else { put({'r', 3, u, hw + .1f, a + .32f, e - .16f, 0, 1, STN}); put({'r', 3, u, .05f, a + .32f, e - .16f, 0, 1, STN}); } } for (float s : {-1.f, 1.f}) put({'c', 3, u + s * (hw + .20f), .15f, P.fl[1].sill, P.fl[N - 2].head, 0, 1, STN}); } return true; }
    case 1059880: {                                              // cream house on Tiemann Place with a dark cornice below its top storey
        brick(M_BRICK_PALE, {244, 236, 214}, {236, 228, 206}, DK); P.fl = storeys(gm, gm + 3.9f, E, 7, .76f, 1.9f, STONE, BELT | FLAT, FLAT, FLAT); P.cor = C_METAL; P.corZ = P.fl.back().z0 + .35f; P.corH = .8f; P.corP = .7f; P.ct = {44, 42, 42}; P.par = .5f; P.ac = .12f; return true; }
    }
    return false;
}
