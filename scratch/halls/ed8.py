p='/home/user/columbiauniversityopus66/.claude/worktrees/agent-a3176902dc485ee45/src/b_lerner.cpp'; s=open(p).read()
def rep(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
rep('SLAB{142, 140, 138}','SLAB{144, 140, 134}')
rep('world(); m.tint = BRK; m.cyl({-54.90f, -196.43f, ZB}, {-54.90f, -196.43f, ZA}, .45f, .45f, 36, M_BRICK_RED, false); m.tint = {};','brickColumn(); w.put("lerner_col", {-54.90f, -196.43f, ZB});')
rep('    // two-storey loggia under the attic:','''    // The round corner pier: headers round a circle of 24, every bed joint raked deep, so it reads as fine rings (73 courses counted over 4.94 m in drone2 566 s)
    void brickColumn() {
        Proto P; P.name = "lerner_col"; P.nlod = 3; P.dist[0] = 22; P.dist[1] = 75; P.dist[2] = 1e9f; P.radius = 8; P.collide = true; const float R = .45f, H = ZA - ZB; const int S = 24, N = int(std::round(H / .0677f)); const float ch = H / N;
        for (int l = 0; l < 3; l++) { MeshBuilder b; if (l == 2) { b.tint = {112, 62, 56}; b.cyl({0, 0, 0}, {0, 0, H}, R - .004f, R - .004f, 20, M_PAINT, false); } else for (int c = 0; c < N; c++) { const float z0 = c * ch, z1 = z0 + ch * .80f, z2 = z0 + ch, d = l ? .010f : .016f; auto ring = [&](float ra, float za, float rb, float zb, float nz, Tint t0, bool brick) { for (int k = 0; k < S; k++) { float a0 = (k + .5f * (c & 1)) * 2 * PI / S, a1 = a0 + 2 * PI / S; float q = halls::h1(c * 7.3f + k * 3.1f); b.tint = brick ? halls::dim(t0, .80f + .42f * q) : t0; vec3 e0{std::cos(a0), std::sin(a0), 0}, e1{std::cos(a1), std::sin(a1), 0}; auto V = [&](vec3 e, float r, float z) { return b.vert({e.x * r, e.y * r, z}, normalize(vec3{e.x, e.y, nz}), std::atan2(e.y, e.x) * R, z, brick ? M_TERRACOTTA : M_PAINT); }; uint32_t A = V(e0, ra, za), B = V(e1, ra, za), C = V(e1, rb, zb), D = V(e0, rb, zb); b.i.insert(b.i.end(), {A, B, C, A, C, D}); } };
                ring(R, z0, R, z1, 0, {116, 62, 56}, true); if (l == 0) ring(R, z1, R - d, z1 + .002f, 3, {104, 58, 52}, false); ring(R - d, z1 + (l ? 0 : .002f), R - d, z2 - (l ? 0 : .002f), 0, {58, 44, 42}, false); if (l == 0) ring(R - d, z2 - .002f, R, z2, -3, {60, 40, 38}, false); }
            P.lod[l].v = b.v; P.lod[l].i = b.i; } w.addProto(std::move(P));
    }
    // two-storey loggia under the attic:''')
# lounge and shops: dim, as in the film
rep('lamps.push_back({{x, y, hi - .25f}, .16f, z});','lamps.push_back({{x, y, hi - .25f}, .045f, z});')
rep('for (float x : {-58.4f, -62.6f}) for (float y = -208.0f; y < -197.6f; y += k ? 3.1f : 2.05f) fixture({x - .035f, y, hi - .10f}, {x + .035f, y + .75f, hi - .06f});','for (float x : {-58.4f, -62.6f}) for (float y = -208.0f; y < -197.6f; y += k ? 3.1f : 4.1f) if (halls::h1(x + y * 1.3f) < .45f) fixture({x - .035f, y, hi - .10f}, {x + .035f, y + .75f, hi - .06f});')
rep('float lum = k >= 12 ? .035f : k >= 9 ? .11f : .26f; const Tint wall = k == 6 ? Tint{236, 170, 84} : k == 3 ? Tint{214, 176, 120} : Tint{232, 186, 108};','float lum = k >= 12 ? .02f : k == 9 ? .03f : k == 3 ? .035f : .085f; const Tint wall = k == 6 ? Tint{206, 170, 120} : k == 3 ? Tint{168, 160, 150} : Tint{214, 196, 160};')
rep('k == 3 ? .02f : k ? .06f : .07f, .08f, .75f);','k == 3 ? .012f : k ? .045f : .06f, .06f, .75f);')
open(p,'w').write(s)
