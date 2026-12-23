import re
s=open('src/b_hartley.cpp').read()
def rep(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
# frame profiles run from the opening inwards to the wall, so that their faces look out
rep("std::vector<vec2> fr = {{0, -.02f}, {0, .05f}, {-.05f, .05f}, {-.05f, .03f}, {-.10f, .03f}, {-.10f, -.05f}};","std::vector<vec2> fr = {{-.10f, -.05f}, {-.10f, .03f}, {-.05f, .03f}, {-.05f, .05f}, {0, .05f}, {0, -.02f}};")
rep("{{0, -.02f}, {0, .07f}, {-.06f, .07f}, {-.06f, .04f}, {-.12f, .04f}, {-.12f, -.05f}}","{{-.12f, -.05f}, {-.12f, .04f}, {-.06f, .04f}, {-.06f, .07f}, {0, .07f}, {0, -.02f}}")
rep("{{0, -yd - .05f}, {0, -yd + .05f}, {-.10f, -yd + .05f}, {-.10f, -yd - .05f}}","{{-.10f, -yd - .05f}, {-.10f, -yd + .05f}, {0, -yd + .05f}, {0, -yd - .05f}}")
# door: nearly black, small steel pulls, solid lower panels
s=s.replace("b.tint = {78, 58, 50};","b.tint = {46, 38, 36};"); rep("z0 + .52f}, F); b.box({x0, -.05f, g0 - .14f}","z0 + .92f}, F); b.box({x0, -.05f, g0 - .14f}"); rep("c0 = z0 + .52f","c0 = z0 + .92f")
rep("b.tint = {255, 225, 160}; b.box({s * .075f - .02f, -.10f, z0 + .85f}, {s * .075f + .02f, -.05f, z0 + 1.25f}, M_BRONZE);","b.tint = {205, 205, 200}; b.box({s * .075f - .014f, -.085f, z0 + .98f}, {s * .075f + .014f, -.05f, z0 + 1.16f}, M_IRON);")
# lounge end windows
rep("float ww) { f.o.z = zb;","float ww) { f.o.z = zb;"); rep("R(L, LG, W, ww, 1.46f, 41.47f,","R(L, LG, W, ww, 1.42f, 41.64f,"); rep("R(L, LG, W, ww, 1.46f, 44.46f,","R(L, LG, W, ww, 1.34f, 44.55f,"); rep("wall(n, {h.yNi - (yc + 7.42f)}, 1.14f)","wall(n, {h.yNi - (yc + 7.70f)}, 1.08f)"); rep("yc - half - (yc - 7.42f)}, 1.14f)","yc - half - (yc - 7.42f)}, 1.08f)")
for a,b in (("-2.05f","-1.80f"),("-1.96f","-1.74f"),("-1.80f, .22f","-1.62f, .22f"),("-1.66f","-1.50f"),("-1.60f","-1.45f"),("half - 1.35f, -.185f","half - 1.20f, -.185f"),("half + 1.35f, -.15f","half + 1.20f, -.15f")):
    i=s.index("// raised centre of the parapet"); j=s.index("\n",s.index("\n",i)+1); q=s[i:j]; assert a in q,a; s=s[:i]+q.replace(a,b)+s[j:]
# roof
rep("boxTop(w, 106.35f, y - 1.35f, 108.5f, y + 1.35f, 69, 73.55f","boxTop(w, 106.2f, y - 1.65f, 108.7f, y + 1.65f, 69, 73.55f"); rep("hut((wal ? -176.9f : -153.2f)","hut((wal ? -176.1f : -154.0f)"); rep("hut((wal ? -154.0f : -176.1f)","hut((wal ? -153.6f : -176.5f)")
rep("70.55f, .62f, .92f, 1, 2)","70.10f, .62f, .92f, 1, 2)"); rep("70.7f, .5f, .92f, 1, 2)","70.25f, .5f, .92f, 1, 2)"); rep("put(103.9f, c - 1.9f, 2, 1.9f, 1.15f);","put(103.9f, c - 1.9f, 2, 1.9f, 1.4f);")
rep("vec4{106.2f, -165.75f, 71.95f, 1.15f}","vec4{106.2f, -165.75f, 71.65f, 1.2f}"); rep("{{.24f * k, -2.6f}, {.24f * k, -.40f},","{{.40f * k, -2.6f}, {.40f * k, -.40f},")
# returns that left a mould open at its end
rep("{ p.p = {{XW, h.yN}}; p.p.insert","{ p.p = {{XG, h.yN}, {XW, h.yN}}; p.p.insert"); rep("b.sweep({{XW, h.yN}, {XW, h.yNi}}, false,","b.sweep({{XW + .3f, h.yN}, {XW, h.yN}, {XW, h.yNi}, {XL, h.yNi}}, false,"); rep("b.sweep({{XW, h.ySi}, {XW, h.yS}}, false,","b.sweep({{XL, h.ySi}, {XW, h.ySi}, {XW, h.yS}, {XW + .3f, h.yS}}, false,")
rep("m.tint = {214, 208, 200}; vec2 h = s * .06f;","m.tint = {214, 208, 200}; vec2 h = s * .06f; if (!i) p = p - d * .05f; if (i == n - 1) q = q + d * .05f;")
# broader, shaggier cones
rep('shrub(w, "ha_yew", cone, .62f, .10f, 2.15f, 520, .36f, {150, 172, 140});','shrub(w, "ha_yew", cone, .82f, .06f, 2.25f, 700, .40f, {158, 178, 146});'); s=s.replace("97.35f, -157.55f, .62f, .10f, 2.15f, 1.0f","97.30f, -157.45f, .82f, .06f, 2.25f, 1.0f").replace("97.30f, -223.55f, .62f, .10f, 2.15f, 1.14f","97.25f, -223.70f, .82f, .06f, 2.25f, 1.08f")
rep("b.tint = {168, 138, 128}; b.quad({c - R0, a, Zf(a)}","b.tint = {118, 96, 88}; b.quad({c - R0, a, Zf(a)}")
open('src/b_hartley.cpp','w').write(s)
