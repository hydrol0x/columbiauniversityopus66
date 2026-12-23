p='src/b_lewisohn.cpp'; s=open(p).read()
def sub(a,b,n=1):
    global s
    assert s.count(a)==n,(a[:90],s.count(a)); s=s.replace(a,b)
sub('ST{242, 234, 214}, STD{226, 217, 198}, BASE{226, 217, 200}, BRK{228, 206, 206}, SASH{205, 205, 200}, BLIND{138, 158, 148}, COP{232, 236, 220}','ST{206, 199, 183}, STD{190, 182, 166}, BASE{196, 188, 172}, BRK{182, 162, 160}, SASH{205, 205, 200}, BLIND{152, 158, 152}, COP{232, 240, 232}')
sub('// stone, brick, sashes and blinds as the films from the air show them on all three halls of the Broadway row','// colours measured in the films from the air')
# blocks: light fronts, sooty sides
sub('W.box({x - .185f, -.80f, 65.90f}, {x + .185f, .02f, ZSOF + .02f}, L, ST, 8 | 32); W.box({x - .145f, -.72f, 65.84f}, {x + .145f, .02f, 65.90f}, L, ST, 8 | 32);','W.box({x - .185f, -.80f, 65.90f}, {x + .185f, -.76f, ZSOF + .02f}, L, ST, 8 | 32); W.box({x - .183f, -.76f, 65.90f}, {x + .183f, .02f, ZSOF + .02f}, L, SOOT, 4 | 8 | 32); W.box({x - .145f, -.72f, 65.84f}, {x + .145f, .02f, 65.90f}, L, SOOT, 8 | 32);')
sub('void bigBlock(Wall& W, float x) { W.box({x - .43f, -.88f, 65.86f}, {x + .43f, .02f, ZSOF + .02f}, L, ST, 8 | 32); W.box({x - .46f, -.91f, 66.04f}, {x + .46f, .02f, ZSOF + .02f}, L, ST, 8 | 32); }','const Tint SOOT{76, 72, 66};      // stone the rain never reaches\nvoid bigBlock(Wall& W, float x) { W.box({x - .43f, -.88f, 65.86f}, {x + .43f, -.80f, ZSOF + .02f}, L, ST, 8 | 32); W.box({x - .428f, -.80f, 65.86f}, {x + .428f, .02f, ZSOF + .02f}, L, SOOT, 4 | 8 | 32); W.box({x - .46f, -.91f, 66.04f}, {x + .46f, -.80f, ZSOF + .02f}, L, ST, 8 | 32); }')
sub('{{0, -.62f}, {.05f, -.62f}, {.05f, -.46f}, {.10f, -.40f}, {.10f, -.03f}, {.14f, 0}, {.88f, 0}}, ZSOF, L, mas::shade(ST, .52f));','{{0, -.66f}, {.112f, -.66f}, {.112f, -.50f}, {.15f, -.44f}, {.15f, -.03f}, {.19f, 0}, {.88f, 0}}, ZSOF, L, SOOT);')
sub('b.tint = {128, 138, 112};','b.tint = {150, 160, 138};')
# Greek key on a dark ground
sub("float a = x - (n * p + t) / 2; W.in(ST);","float a = x - (n * p + t) / 2; W.box({a + .01f, -.062f, z + .005f}, {a + n * p + t - .01f, -.05f, z + h - .005f}, L, mas::shade(ST, .48f)); W.in(ST);")
sub('{.42f, .10f}, {.42f, 0}}, false, L, -.05f)','{.42f, .10f}, {.42f, 0}}, false, L, -.20f)')
# side faces of the two steps in plan
sub('    Wall M(w, {xm, YN}, {xm, YS});','    A.box({PAV - .05f, .015f, ZSILL - .2f}, {PAV, IN + .02f, 66.1f}, L, STD, 1 | 4 | 8); D.box({0, .015f, ZSILL - .2f}, {.05f, IN + .02f, 66.1f}, L, STD, 2 | 4 | 8);\n    Wall M(w, {xm, YN}, {xm, YS});')
sub('    Wall M(w, {xm, YS}, {xm, YN});','    A.box({PAV - .05f, .015f, ZSILL - .2f}, {PAV, IN + .02f, 66.1f}, L, STD, 1 | 4 | 8); D.box({0, .015f, ZSILL - .2f}, {.05f, IN + .02f, 66.1f}, L, STD, 2 | 4 | 8);\n    Wall M(w, {xm, YS}, {xm, YN});')
# arch, attic windows
sub('R0 = 1.70f;','R0 = 1.75f;'); sub('dy = .36f, nl','dy = .20f, nl'); sub('const float t0 = .16f, t1 = .84f, D = .07f;','const float t0 = .16f, t1 = .84f, D = .075f;'); sub('M.b.tint = mas::shade(ST, .70f); M.b.quad(V(a, t0, D)','M.b.tint = mas::shade(ST, .55f); M.b.quad(V(a, t0, D)')
sub('M.put("lw_lunette", c, .33f, sp,','M.put("lw_lunette", c, .20f, sp,'); sub('M.box({c - hw - .1f, .20f, 59.92f}, {c + hw + .1f, .5f, sp + .01f});','M.box({c - hw - .1f, .14f, 59.92f}, {c + hw + .1f, .5f, sp + .01f});')
s=s.replace('c + s * 1.78f','c + s * 1.75f').replace('op(c - 1.78f, Z4, .85f, H4), op(c + 1.78f, Z4, .85f, H4)','op(c - 1.75f, Z4, 1.08f, H4), op(c + 1.75f, Z4, 1.08f, H4)').replace('s ? .85f : 1.5f, H4, nullptr); const float h = s ? .425f : .75f;','s ? 1.08f : 1.5f, H4, nullptr); const float h = s ? .54f : .75f;').replace('M.dh(c + s * 1.75f, Z4, s ? 1.08f','M.dh(c + s * 1.75f, Z4, s ? 1.08f')
# gutter
sub('ZCOR, M_COPPER, {158, 192, 164});','ZCOR, M_COPPER, {160, 196, 178});'); s=s.replace('ZCOR, M_COPPER, {214, 236, 206});','ZCOR, M_COPPER, {216, 240, 222});'); sub('ZCOR + .20f, .92f, 8.79f, 4.70f, .62f, {226, 240, 224}','ZCOR + .20f, .92f, 8.79f, 4.70f, .62f, {250, 255, 244}'); sub('{ b.tint = {226, 240, 224}; const float x0','{ b.tint = {250, 255, 244}; const float x0')
sub('const Tint hi{240, 248, 228}, lo{120, 150, 126};','const Tint hi{240, 250, 238}, lo{120, 150, 126};')
sub('curl(.47f, .50f, .105f, 2.2f, -2.4f, .020f); curl(.67f, .50f, .115f, 1.0f, 5.4f, .020f);','curl(.43f, .48f, .135f, 1.7f, -2.6f, .026f); curl(.69f, .48f, .135f, 1.45f, 5.6f, .026f);')
sub('b.sphere(V(e * .47f, .52f), {.030f, .02f, .030f}, 6, C); b.sphere(V(e * .645f, .52f), {.030f, .02f, .030f}, 6, C); cord(b, {V(e * .40f, .60f), V(e * .405f, .45f), V(e * .42f, .33f)}, .012f, .016f, 4, C);','b.sphere(V(e * .41f, .50f), {.034f, .02f, .034f}, 6, C); b.sphere(V(e * .71f, .50f), {.034f, .02f, .034f}, 6, C); cord(b, {V(e * .56f, .62f), V(e * .56f, .48f), V(e * .56f, .33f)}, .012f, .018f, 4, C);')
sub('leaf(b, {k * .028f, -.02f}, k * .52f, .235f - .015f * std::abs(k), .050f, .075f, k * .20f, C);','leaf(b, {k * .040f, -.02f}, k * .48f, .25f - .025f * std::abs(k), .062f, .085f, k * .25f, C);')
sub('for (int k = -2; k <= 2; k++) leaf(b, {k * .040f, -.04f}, k * .20f, .40f - .055f * std::abs(k), .070f, .095f, k * .16f, C); }','for (int k = -2; k <= 2; k++) leaf(b, {k * .048f, -.05f}, k * .10f, .43f - .075f * std::abs(k), .062f, .075f + .02f * (2 - std::abs(k)), -k * .10f, C); }')
open(p,'w').write(s)
