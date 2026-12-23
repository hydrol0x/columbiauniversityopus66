import sys; sys.argv=['x']; exec(open('/tmp/claude-0/s/948675706019/scratchpad/avcourt/av5.py').read().split("ed('src/b_avery.cpp'")[0])
ed('src/b_avery.cpp', [
 ('l = .18f + .70f * h * h; const size_t v0 = b.v.size();', 'l = .18f + .70f * h * h; b.tint = {}; const size_t v0 = b.v.size();'),
 ('const Tint t1 = ck::blend({226, 226, 196}, {250, 252, 206}, hashf(j, ny + 1));', 'const Tint t1 = ck::blend({150, 146, 126}, {238, 240, 200}, hashf(j, ny + 1));'),
 ('q = 1 - .42f * t * t; return', 'q = 1 - .10f * t * t; return'), ('o.z - .20f * t * t + rr', 'o.z - .03f * t * t + rr'),
 ('S(.6f, 39.0f, .03f), S(3.2f, 39.2f, .03f)}', 'S(.45f, 38.9f, .03f)}'),
 ('P2{220, 214, 202}, PU{216, 214, 204}, BAR{196, 200, 204}', 'P2{222, 212, 205}, PU{218, 208, 202}, BAR{204, 197, 192}'),
 # antae in the shade of the portico
 ('bx(w, f, {x - h - .06f, -d - .10f, ZB}, {x + h + .06f, .02f, ZP}, L, TP, 8 | 16); on(w, f, T); size_t v0', 'bx(w, f, {x - h - .06f, -d - .10f, ZB}, {x + h + .06f, .02f, ZP}, L, TP, 8 | 16); on(w, f, mas::shade(T, .88f)); size_t v0'),
])
ed('src/b_fayerweather.cpp', [
 ('put(w, s, field ? "fw_atticp" : "fw_attic", x, y, SILL[3]);', 'put(w, s, field || court ? "fw_atticp" : "fw_attic", x, y, SILL[3]);'),
 ('attic window between two pilasters, fluted at the ends of the building, plain in the middle of the long fronts', 'attic window between two pilasters: plain on the court (748 and 802 s) and in the middle of the avenue front, elsewhere fluted (October film, 1066 s)'),
 ('STD{196, 180, 154}', 'STD{208, 197, 178}'),
 ('.9f * spot(101.6f, 37.7f, 2.6f, .75f) + .6f * spot(105.2f, 36.6f, 1.3f, 1.3f) + .5f * spot(104.4f, 39.5f, 1.5f, .8f)', '.34f * spot(101.6f, 37.7f, 2.6f, .6f) + .40f * spot(105.2f, 36.6f, 1.3f, 1.3f) + .40f * spot(104.4f, 39.5f, 1.5f, .8f)'),
 ('.52f * spot(104.6f, 29.5f, 3.2f, .7f)', '.36f * spot(104.6f, 29.5f, 3.2f, .7f)'),
 # flashing along the slanting edge of the raised part, lying on it: pale strip, dark lip on its inner side
 ('{0, o, 0}); } }\n', '{0, o, 0}); auto H = [&](float x, float in, float dz) { return V(x, a + (c - a) * (x - xc) / (xu - xc) - (k ? in : -in), dz); }; const float xb = xc + .62f; b.tint = {238, 250, 240}; two(H(xb, 0, .058f), H(xu, 0, .058f), H(xu, .36f, .058f), H(xb, .36f, .058f)); b.tint = mas::shade(CU, .52f); two(H(xb, .015f, .0595f), H(xu, .015f, .0595f), H(xu, .030f, .0595f), H(xb, .030f, .0595f)); two(H(xb, .36f, .058f), H(xu, .36f, .058f), H(xu, .385f, .004f), H(xb, .385f, .004f), {0, -o, .2f}); two(H(xb, .385f, .004f), H(xu, .385f, .004f), H(xu, .42f, .004f), H(xb, .42f, .004f)); for (float q : {.30f, .72f}) { const float x = mixf(xb, xu, q); two(H(x, .02f, .0605f), H(x + .02f, .02f, .0605f), H(x + .02f, .36f, .0605f), H(x, .36f, .0605f)); } } }\n'),
])
s=open('src/b_schermerhorn.cpp').read()
a=s.index("        on(w, f); const float q = e > 0 ? 1.f : .32f, h = HT[0];"); b=s.index("    light(w, P(f, 0, -.9f, 1.6f), WARM, 16, 4);")
s=s[:a]+'''        // the surround, face by face: soot in runs, black to the left of the right window and brown to its right, thick under the head (814 s); its neighbour is nearly clean
        on(w, f); const float q = e > 0 ? 1.f : .30f, h = HT[0]; const std::vector<vec2> pr = archi(.49f, RV, true); const Tint B0{211, 202, 192}; const int nz = 22, nx = 30;
        auto side2 = [&](float d, float z, int s) { const float n = ck::cloud((s < 0 ? 9.f : 0.f) + d * 30, z * .7f, 70), u = clampf((z - .15f) / 1.3f, 0, 1) * (d < .14f ? 1.f : clampf((h + .10f - z) / .7f, 0, 1)), m = s < 0 ? 1.12f - d * 2.5f : .85f - d * 3.0f; return s < 0 ? ck::blend(B0, {74, 70, 72}, q * u * clampf(m * (.45f + .8f * n), 0, .92f)) : ck::blend(B0, {150, 134, 108}, q * u * clampf(m * (.4f + .9f * n), 0, .8f)); };
        auto head2 = [&](float d, float X) { const float n = ck::cloud(X * 5 + 3, d * 7, 81), c = d < .14f ? 1.f : 1.f - std::pow(std::min(1.f, std::fabs(X) / (hw + .12f)), 3.f); return ck::blend(B0, {66, 64, 68}, q * clampf((.32f + 1.0f * n) * c * (1.15f - 1.1f * d), 0, .92f)); };
        const uint32_t base = uint32_t(b.v.size()); (void)base; auto face = [&](vec3 A, vec3 B2, vec3 C2, vec3 D, Tint ta, Tint tb, Tint tc, Tint td) { const size_t v0 = b.v.size(); b.tint = {}; b.quad(A, B2, C2, D, L); const Tint t[4] = {ta, tb, tc, td}; for (int i = 0; i < 4; i++) { auto& v = b.v[v0 + size_t(i)]; v.c[0] = t[i].r; v.c[1] = t[i].g; v.c[2] = t[i].b; } };
        for (size_t p = 0; p + 1 < pr.size(); p++) { const float o0 = pr[p].x, o1 = pr[p + 1].x, y0 = -pr[p].y, y1 = -pr[p + 1].y, d0 = o0 + (p ? 0 : .03f), d1 = o1;
            for (int j = 0; j < nz; j++) { const float a0 = j / float(nz), a1 = (j + 1) / float(nz), zi0 = a0 * (h + o0), zi1 = a1 * (h + o0), zo0 = a0 * (h + o1), zo1 = a1 * (h + o1); face({x - hw - o1, y1, zo0}, {x - hw - o0, y0, zi0}, {x - hw - o0, y0, zi1}, {x - hw - o1, y1, zo1}, side2(d1, zo0, -1), side2(d0, zi0, -1), side2(d0, zi1, -1), side2(d1, zo1, -1)); face({x + hw + o0, y0, zi0}, {x + hw + o1, y1, zo0}, {x + hw + o1, y1, zo1}, {x + hw + o0, y0, zi1}, side2(d0, zi0, 1), side2(d1, zo0, 1), side2(d1, zo1, 1), side2(d0, zi1, 1)); }
            for (int j = 0; j < nx; j++) { const float a0 = -1 + 2.f * j / nx, a1 = -1 + 2.f * (j + 1) / nx, i0 = a0 * (hw + o0), i1 = a1 * (hw + o0), u0 = a0 * (hw + o1), u1 = a1 * (hw + o1); face({x + i0, y0, h + o0}, {x + i1, y0, h + o0}, {x + u1, y1, h + o1}, {x + u0, y1, h + o1}, head2(d0, i0), head2(d0, i1), head2(d1, u1), head2(d1, u0)); } }
        off(w); }
'''+s[b:]
open('src/b_schermerhorn.cpp','w').write(s)
ed('src/b_schermerhorn.cpp', [
 ('proto(w, "sch_1P", [&, W](MeshBuilder& b, int l) { frameOf(b, W[0], HT[0], archi(.49f, RV, !l), L); ck::dye(b, 0, [](vec3 p) { return ck::blend({242, 246, 252}, {240, 240, 238}, (p.z - 2.f) / 1.8f); }); slabIn(b, W[0]); });',
  'proto(w, "sch_1P", [&, W](MeshBuilder& b, int) { slabIn(b, W[0]); });      // its surround is built with the entrance'),
 ('for (vec3 l : lamps) { vec3 d = l - v.p; float r2 = dot(d, d); e += 1.0f * std::max(.08f, dot(d, n) / std::sqrt(r2 + .01f)) / (r2 + 1.2f); }',
  'for (size_t q = 0; q < lamps.size(); q++) { const vec3 l = lamps[q], d = l - v.p; const float r2 = dot(d, d), up = (q == 1 || q == 2) && v.p.z < l.z - .10f ? .40f : 1.f; e += up * std::max(.10f, dot(d, n) / std::sqrt(r2 + .01f)) / (r2 + (q == 1 || q == 2 ? .30f : 1.2f)); }      // the two lamps on the wall shine upwards'),
 ('WL{234, 226, 200}', 'WL{240, 214, 170}'),
 ('const Tint c0 = ck::blend(ST, {190, 164, 118},', 'const Tint c0 = ck::blend({216, 210, 188}, {190, 164, 118},'),
])
