import re
p='src/area_chapelcourt_grounds.cpp'; t=open(p).read()
a=t.index('void skylight(World& w, float xw'); b=t.index('void railFence(',a)
t=t[:a]+'''void skylight(World& w, float xw, float xf, float y0, float y1, float zb, float zt, bool) { ck::skylight(w, {xw, (y0 + y1) / 2}, xf > xw ? PI / 2 : -PI / 2, (y1 - y0) / 2, std::fabs(xf - xw), zb, 47.3f, zt, (y1 - y0) / 2 - 1.35f); }
'''+t[b:]
t=t.replace('#include "world.h"\n','#include "world.h"\n#include "court_kit.h"\n',1)
open(p,'w').write(t)

p='src/b_schermerhorn.cpp'; t=open(p).read()
def R(a,b,n=1):
    global t
    assert t.count(a)>=1,a[:90]; t=t.replace(a,b) if n==0 else t.replace(a,b,n)
R('#include "hall1896.h"\n','#include "hall1896.h"\n#include "court_kit.h"\n')
R('// Heights in this file count from the top of the water table, 47.70 m, which is the floor line of the ground floor.','''// Heights in this file count from the top of the water table, 47.70 m, which is the floor line of the ground floor.
// Blinds, sashes, brackets, tablet, capitals and colours of the court front: 4K drone frames at 230 and 234 seconds, cameras solved on this model.''')
R('ST{229, 223, 213}, DK{104, 92, 82}, CU{216, 218, 222}, SA{84, 96, 98}','ST{250, 243, 232}, STG{224, 206, 180}, DK{136, 140, 142}, CU{255, 238, 232}, SA{76, 108, 104}, PG{206, 204, 196}')
# ground floor hood parts
R('auto low = [W](MeshBuilder& b, int l, float o) { frameOf(','auto low = [W](MeshBuilder& b, int l, float o) { b.tint = {232, 216, 192}; frameOf(')
R('slabIn(b, W[0]); };\n        proto(w, nm("1")','slabIn(b, W[0]); b.tint = {}; };\n        proto(w, nm("1")')
R('b.tint = {150, 138, 128}; ledge(b, -c - .16f','b.tint = {}; ledge(b, -c - .16f'); R('b.tint = {196, 186, 178}; ledge(b, -a - .10f','b.tint = {238, 230, 222}; ledge(b, -a - .10f')
# sashes
a=t.index('void sash(World& w, const Face& f, float x'); b=t.index('void quoins(World& w, const Face& f, float x, float y, const char* nm')
t=t[:a]+'''// blinds of the court front as the film shows them: middle of the window in x, storey, state of ck::hung; 20: louvres over upright slats, 21: louvre strip and a white panel, 22 and 23: one and two air conditioners in the head
struct Seen { float x; int s, k; }; const Seen SEEN[] = {{XC - 4.40f, 2, 7}, {XC, 2, 7}, {XC + 4.40f, 2, 3}, {XC - 4.40f, 1, 6}, {XC + 4.40f, 1, 3}, {XC - 10.88f, 2, 2}, {XC + 10.88f, 2, 4}, {XC - 10.88f, 1, 3}, {XC + 10.88f, 1, 0}, {XC - 10.88f, 0, 20}, {XC + 10.88f, 0, 21}, {XC - 10.88f, 3, 2}, {XC + 10.88f, 3, 0}, {XC - 4.40f, 3, 4}, {XC, 3, 5}, {XC + 4.40f, 3, 1},
    {55.64f + 13.39f, 0, 22}, {101.21f + 3.55f, 0, 23}, {101.21f + 3.55f, 1, 3}, {101.21f + 3.55f, 2, 7}, {101.21f + 3.5f, 3, 0}, {55.64f + 13.39f, 1, 8}, {55.64f + 13.39f, 2, 3}, {55.64f + 13.4f, 3, 2}};
void sash(World& w, const Face& f, float x, float y, float z0, float hw, float h, Rng& r, Tint t = SA) {
    float sd = seedOf(r, r.f() < (t.r == SN.r ? .02f : .06f)), v = r.f(); int c = v < .24f ? 0 : v < .30f ? 1 : v < .46f ? 2 : v < .60f ? 9 : v < .72f ? 3 : v < .80f ? 4 : v < .84f ? 5 : v < .92f ? 6 : 7; const vec3 p = P(f, x, y, z0 + h / 2); int s = 0; while (s < 3 && std::fabs(z0 - SL[s]) > .3f) s++; const bool low = t.r == SA.r && s == 0 && z0 < 1; if (low) t = PG;
    if (std::fabs(f.yaw) < .1f && t.r != SN.r) for (auto& q : SEEN) if (q.s == s && std::fabs(q.x - p.x) < .5f) c = q.k; int k = c; if (low && c < 10 && hash2(int(p.x * 10), int(p.y * 10)) % 3 == 0) k = c = 22; if (c == 20) k = 8; if (c == 21) k = 0; if (c == 22) k = 3; if (c == 23) k = 8; w.put(std::string("sch_dh") + char('0' + k), p, f.yaw, hw, h / 2, t, 1, sd); if (c < 10) return;
    if (c >= 22) { const vec3 o = P(f, x, y, z0); ck::airInHead(w, o, f.yaw, hw, h, c == 23 ? -.34f : -.25f * hw, .06f, PG); if (c == 23) w.put("ck_ac", P(f, x + .34f, y, z0 + h - .47f), f.yaw); return; }
    on(w, f, PG); MeshBuilder& b = w.st; const float a = x - hw + .06f, e = x + hw - .06f, zt = z0 + h - .06f; if (c == 20) { b.box({a, y - .03f, zt - .86f}, {e, y + .01f, zt - .80f}, M_SASH, 8); b.tint = {120, 122, 120}; b.quad({a, y + .02f, zt - .8f}, {e, y + .02f, zt - .8f}, {e, y + .02f, zt}, {a, y + .02f, zt}, M_SASH); b.tint = {214, 214, 208}; for (int i = 0; i < 11; i++) { const float z = zt - .79f + i * .072f; b.quad({a, y - .025f, z}, {e, y - .025f, z}, {e, y + .015f, z + .055f}, {a, y + .015f, z + .055f}, M_SASH); } }
    else { b.box({a, y - .03f, zt - .86f}, {e, y + .03f, zt - .56f}, M_SASH, 8); b.tint = {110, 112, 112}; for (int i = 0; i < 4; i++) b.box({a + .08f, y - .034f, zt - .84f + i * .045f}, {e - .08f, y - .028f, zt - .82f + i * .045f}, M_SASH, 8); b.tint = {238, 238, 232}; b.box({a, y - .02f, zt - 1.42f}, {e, y + .03f, zt - .86f}, M_SASH, 8); } off(w);
}
'''+t[b:]
R('w.put("h96_console", P(f, q.x + e * (hw + .455f), -.04f, HT[0] + 1.03f), f.yaw, 0, 0, {}, .88f);','w.put("sch_console", P(f, q.x + e * (hw + .455f), -.045f, HT[0] + 1.03f), f.yaw);')
R('    quoinPair(w, "sch_qR", 1','    ck::hung(w, "sch_dh", .90f, 3.3f, .060f, .070f, false); ck::airUnit(w); quoinPair(w, "sch_qR", 1')
R('260, 5); b.box({-1.22f','20, 4); b.box({-1.22f')
# entrance
R('on(w, f, {168, 150, 134}); h96::wall(b, -1.80f','on(w, f, {218, 200, 174}); h96::wall(b, -1.80f')
R(' b.box({x0 - .03f, -.45f, 3.84f}, {x1, .02f, 3.90f}, L, 8); b.box({x0 - .04f, -.47f, 4.36f}, {x1, .02f, 4.44f}, L, 8); b.box({x0 - .07f, -.50f, 4.44f}, {x1, .02f, 4.56f}, L, 8 | 32);',' put("sch_cap", e * 2.18f, -.03f, 3.75f); on(w, f, ST);')
R('{.382f, 3.5f}, {.372f, 3.80f}, {.366f, 3.87f}, {.395f, 3.885f}, {.395f, 3.90f}}, 48, {x, y, 0}, L); put("sch_cap", x, y, 3.90f, {112, 100, 90});','{.382f, 3.4f}, {.372f, 3.66f}, {.366f, 3.72f}, {.395f, 3.735f}, {.395f, 3.75f}}, 48, {x, y, 0}, L); put("sch_cap", x, y, 3.75f);')
R('return soot(clampf(.12f + in * (.50f + .70f * n) * (.55f + .55f * top) + .45f * std::max(0.f, n - .70f) * 3.3f * (.3f + .7f * top), 0, 1.0f)); });','const float a2 = clampf(.02f + in * (.20f + .36f * n) * (.55f + .55f * top) + .22f * std::max(0.f, n - .70f) * 3.3f * (.3f + .7f * top), 0, 1); return vec3{1 - .50f * a2, 1 - .66f * a2, 1 - .86f * a2}; });')
R('b.tint = {204, 186, 168}; run(b, q, false, {{0, 4.56f}','b.tint = {232, 214, 188}; run(b, q, false, {{0, 4.56f}')
R('b.tint = ST; b.box({-2.60f, -1.20f, 5.96f}, {2.60f, .02f, 6.22f}, L, 8 | 16); off(w); w.put("txt_sch_name"','b.tint = {206, 184, 154}; for (int k = 0; k < 46; k++) { float x = -2.66f + 5.32f * (k + .5f) / 46; b.box({x - .036f, -1.41f, 5.375f}, {x + .036f, -1.34f, 5.45f}, L, 8 | 32); } b.tint = DK; run(b, {{-2.60f, .02f}, {-2.60f, -1.33f}, {2.60f, -1.33f}, {2.60f, .02f}}, false, {{-.06f, 5.96f}, {-.06f, 6.20f}, {-.09f, 6.23f}, {-.5f, 6.30f}, {-1.3f, 6.34f}}, 0, L); off(w); w.put("txt_sch_name"')
R('b.box({x0 + .12f, -.165f, 7.48f}, {x1 - .12f, -.15f, 9.28f}, L, 8); b.box({x0 - .03f, -.18f, 9.40f}, {x1 + .03f, -.08f, 9.60f}, L, 8); }','b.box({x0 - .015f, -.165f, 7.33f}, {x1 + .015f, -.08f, 7.38f}, L, 8 | 16); b.box({x0 - .012f, -.165f, 9.20f}, {x1 + .012f, -.08f, 9.235f}, L, 8); ledge(b, x0, x1, {{0, 9.32f}, {.02f, 9.34f}, {.025f, 9.38f}, {.05f, 9.42f}, {.06f, 9.46f}, {.06f, 9.50f}, {.08f, 9.51f}, {.08f, 9.585f}, {.06f, 9.60f}}, L, -.15f); }')
R('    run(b, {{-2.55f, .02f}, {-2.55f, -.09f}, {2.55f, -.09f}, {2.55f, .02f}}, false, {{.04f, 9.60f}','    b.tint = {228, 214, 194}; run(b, {{-2.55f, .02f}, {-2.55f, -.09f}, {2.55f, -.09f}, {2.55f, .02f}}, false, {{.04f, 9.60f}')
R('b.frame(P(f, 0, -.09f, 8.45f), 0); { const float hw = 1.57f','b.tint = {240, 230, 210}; b.frame(P(f, 0, -.09f, 8.45f), 0); { const float hw = 1.57f')
R('bx(w, f, {x - .90f, -.02f, 4.55f}, {x + .90f, .02f, 5.22f}, L, {150, 138, 128});','bx(w, f, {x - .90f, -.02f, 4.55f}, {x + .90f, .02f, 5.22f}, L, {228, 220, 208});'); R('put("sch_swag", x, -.03f, 4.90f, ST, 1.10f); on(w, f, {214, 200, 188});','put("sch_swag", x, -.02f, 4.91f, ST, .94f); on(w, f, {240, 226, 212});')
a=t.index('const float x0 = e < 0 ? -7.72f : 5.65f'); b=t.index('    // doors: painted dark red, two glazed',a)
t=t[:a]+'''const float x0 = e < 0 ? -7.72f : 5.65f, x1 = x0 + 2.07f; const std::vector<vec2> q2{{x0, .02f}, {x0, -1.27f}, {x1, -1.27f}, {x1, .02f}}; b.box({x0, -1.27f, -1.9f}, {x1, .02f, .30f}, L, 8 | 16 | 32); for (int k = 0; k < 4; k++) { const float g = .15f, o = .035f, u0 = k == 1 ? x1 - g : x0, u1 = k == 0 ? x0 + g : x1, z0 = k == 3 ? .10f : -.86f, z1 = k == 2 ? -.66f : .22f; b.box({k > 1 ? x0 + g : u0, -1.27f - o, z0}, {k > 1 ? x1 - g : u1, -1.27f, z1}, L, 8); }
        run(b, q2, false, {{.10f, -1.9f}, {.10f, -1.06f}, {.12f, -1.04f}, {.12f, -1.0f}, {.09f, -.96f}, {.05f, -.94f}, {.035f, -.86f}}, 0, L); run(b, q2, false, {{.035f, .20f}, {.05f, .215f}, {.06f, .25f}, {.11f, .30f}, {.13f, .31f}, {.135f, .42f}, {.12f, .435f}, {.0f, .47f}, {-.6f, .52f}, {-1.03f, .53f}}, 0, L); off(w); }
'''+t[b:]
R('Glow g{b,','Glow g{b,'); R('e += .21f * std::max(.10f','e += .13f * std::max(.10f'); R('const Tint WL{250, 234, 188}','const Tint WL{234, 226, 200}'); R('light(w, P(f, 0, -.9f, 1.6f), WARM, 60, 5)','light(w, P(f, 0, -.9f, 1.6f), WARM, 40, 5)')
a=t.index('on(w, f, {150, 140, 126}); b.box({x - hw, yw, 0}'); b=t.index('off(w); pane(w, f, x - hw + .07f',a)
t=t[:a]+'''on(w, f, PG); for (int e2 = -1; e2 <= 1; e2 += 2) { b.box({e2 < 0 ? x - hw : x + hw - .11f, yw - .02f, 0}, {e2 < 0 ? x - hw + .11f : x + hw, yw + .07f, HT[0]}, M_SASH, 8 | 16 | 32); } b.box({x - hw, yw - .02f, 0}, {x + hw, yw + .07f, .15f}, M_SASH, 8); b.box({x - hw, yw - .02f, HT[0] - .11f}, {x + hw, yw + .07f, HT[0]}, M_SASH, 8); b.box({x - hw, yw - .03f, m - .035f}, {x + hw, yw + .06f, m + .035f}, M_SASH, 8); '''+t[b:]
t=t.replace('auto ac = [&](const Face& f, float x, float z) { w.put("ac_window", P(f, x, RV - .08f, z), f.yaw); };','auto ac = [&](const Face& f, float x, float z) { w.put("ck_ac", P(f, x, RV - .07f, z - .05f), f.yaw); };').replace(' ac(e, 3.55f, 3.12f);','')
open(p,'w').write(t)
