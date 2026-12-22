p='src/b_kent.cpp'; s=open(p).read()
def R(a,b):
    global s
    assert s.count(a)>=1,(a[:80]); s=s.replace(a,b,1)
R("SA{196, 196, 188}","SA{184, 180, 170}")
R("MeshBuilder& b = P.k[l]; int S = l == 0 ? 20 : l == 1 ? 12 : 8; b.tint = ST; float rm = r + .27f, yg = y1 - .09f;","MeshBuilder& b = P.k[l]; int S = l == 0 ? 20 : l == 1 ? 12 : 8; b.tint = ST; float rm = r, yg = y1 - .09f;")
R("if (l < 2) archLoft(b, {{rm, zs, .02f}, {rm, zs, -.05f}, {rm - .03f, zs, -.07f}, {r + .06f, zs, -.07f}, {r + .02f, zs, -.05f}, {r, zs, -.02f}, {r, zs, y1}}, z0, S, LM); else","if (l < 2) archLoft(b, {{r + .012f, zs, -.012f}, {r + .002f, zs, .0f}, {r, zs, y1}}, z0, S, LM); else")
R("{{Ro - .02f, zs, .0f}, {Ro - .02f, zs, -.012f}, {rm - .01f, zs, -.012f}}","{{Ro - .02f, zs, .0f}, {Ro - .02f, zs, -.012f}, {rm + .012f, zs, -.012f}}")
R("const float mu = .075f, zt = zs - .22f;","const float mu = .13f, ca = .13f, zt = zs - .22f;")
R("sash(b, s < 0 ? -r : mu, s < 0 ? -mu : r, zi, zt, yg - .02f, l, SA, 50.0f - zc);","{ b.tint = SA; b.box({s < 0 ? -r : r - ca, yg - .05f, zi}, {s < 0 ? -r + ca : r, y1 + .1f, zt}, M_SASH, NOB | 16 | 32); sash(b, s < 0 ? -r + ca : mu, s < 0 ? -mu : r - ca, zi, zt, yg - .02f, l, SA, 49.78f - zc); }")
R("{r - .06f, zs, yg}, {r - .06f, zs, yg + .06f}}","{r - .15f, zs, yg}, {r - .15f, zs, yg + .06f}}")
R("vec3 p0 = A + d * .28f, p1 = A + d * (r - .05f)","vec3 p0 = A + d * .28f, p1 = A + d * (r - .14f)")
R("in = std::min(.24f, sur * .5f);","in = .0f;")
R("float a = s < 0 ? -hw - (l < 2 ? in : sur) : hw, c = s < 0 ? -hw : hw + (l < 2 ? in : sur); b.box(","float a = s < 0 ? -hw - sur : hw, c = s < 0 ? -hw : hw + sur; if (l == 2) b.box(")
R("jambStones(b, hw + in + .004f, hw + sur, z0, z1, zc, s, 0);","jambStones(b, hw + in, hw + sur, z0, z1, zc, s, 0);")
R("sash(b, -hw, hw, zi, z1, yg - .02f, l, SA, 50.0f - zc);","sash(b, -hw, hw, zi, z1, yg - .02f, l, SA, 49.78f - zc, .075f);")
R("struct Fc { Face f;","void rain(MeshBuilder& b, size_t v0, float zt) { for (size_t i = v0; i < b.v.size(); i++) b.v[i].ex[0] = uint8_t(clampf((zt - b.v[i].p.z) * 127 / 8, 0, 255)); }      // stains run down from a ledge at height zt\nfloat ledge(float z) { return z < 59.6f && z > 57.5f ? ZS + .1f : z > 65.4f ? ZCOR + .3f : 0; }\nstruct Fc { Face f;")
R("F.box({x0, y - pr - (band ? .012f : 0), J[k] + (k ? .022f : 0)}, {x1, back, J[k + 1] - (k + 2 < J.size() ? .022f : 0)}, LM, (k * 7 + int(std::fabs(x0) * 5)) % 6 == 0 ? ST2 : ST); }",
  "size_t v0 = F.b.v.size(); F.box({x0, y - pr - (band ? .012f : 0), J[k] + (k ? .022f : 0)}, {x1, back, J[k + 1] - (k + 2 < J.size() ? .022f : 0)}, LM, (k * 7 + int(std::fabs(x0) * 5)) % 6 == 0 ? ST2 : ST); tag(F.b, v0, .53f, J[k] + .085f); if (ledge(J[k])) rain(F.b, v0, ledge(J[k])); }")
R("for (size_t k = 0; k + 1 < J.size(); k++) bx(.075f, J[k] + (k ? .022f : 0), J[k + 1] - (k + 2 < J.size() ? .022f : 0), 0, (k * 7 + int(c.x)) % 6 == 0 ? ST2 : ST, 0); }","for (size_t k = 0; k + 1 < J.size(); k++) { size_t v0 = b.v.size(); bx(.075f, J[k] + (k ? .022f : 0), J[k + 1] - (k + 2 < J.size() ? .022f : 0), 0, (k * 7 + int(c.x)) % 6 == 0 ? ST2 : ST, 0); tag(b, v0, .53f, J[k] + .085f); if (ledge(J[k])) rain(b, v0, ledge(J[k])); } }")
R("F.in(); if (arch) flatArch(F.b, std::min(x0, x1), std::max(x0, x1), ZC, ZS, y, n + 4, std::fabs(x1 - x0) * .55f, ST, ST); else { size_t v0 = F.b.v.size(); F.box({x0, y - .06f, ZC}, {x1, y + .02f, ZS}, LM, ST); tag(F.b, v0, .65f, ZC); }","F.in(); size_t v0 = F.b.v.size(); if (arch) flatArch(F.b, std::min(x0, x1), std::max(x0, x1), ZC, ZS, y, n + 4, std::fabs(x1 - x0) * .55f, ST, ST); else { F.box({x0, y - .06f, ZC}, {x1, y + .02f, ZS}, LM, ST); tag(F.b, v0, .65f, ZC); } rain(F.b, v0, ZS + .1f);")
R("F.in(); flatArch(F.b, std::min(x0, x1), std::max(x0, x1), ZH, ZCOR, y, n + 2, std::fabs(x1 - x0) * .55f, STD, STD);","F.in(); v0 = F.b.v.size(); flatArch(F.b, std::min(x0, x1), std::max(x0, x1), ZH, ZCOR, y, n + 2, std::fabs(x1 - x0) * .55f, STD, STD); rain(F.b, v0, ZCOR + .3f);")
i=s.index("    b.tint = ST; b.sweep(u, false, {{P - .04f, .44f}"); j=s.index("    for (int e = 0; e < 2; e++) { float x = e ? X1 : X0",i)
s=s[:i]+"""    const float n0 = XC - 7.03f, n1 = XC + 7.03f; std::vector<vec2> q{{n0, Y1 - RN}, {XC - TC, Y1 - RN}, {XC - TC, Y1}, {X0, Y1}, {X0, Y0}, {X1, Y0}, {X1, Y1}, {XC + TC, Y1}, {XC + TC, Y1 - RN}, {n1, Y1 - RN}};      // everything but the porch
    b.tint = ST; b.sweep(q, false, {{P - .06f, .90f}, {P + .01f, .93f}, {P + .03f, .97f}, {P + .03f, 1.03f}, {P - .02f, 1.07f}, {.10f, 1.13f}}, 45.50f, LM); size_t v0 = b.v.size(); b.sweep(q, false, {{.10f, 1.12f}, {.10f, 1.86f}}, 45.50f, LM); tag(b, v0, .41f, 46.82f); b.sweep(q, false, {{.10f, 1.86f}, {.14f, 1.90f}, {.17f, 1.93f}, {.17f, 2.0f}, {0, 2.01f}}, 45.50f, LM);
    b.sweep(u, false, {{P - .04f, .44f}, {P - .04f, .93f}}, 45.50f, LM); b.tint = STB; b.sweep(u, false, {{P - .02f, -.12f}, {P + .05f, -.06f}, {P + .16f, 0}, {P + .28f, .07f}, {P + .32f, .18f}, {P + .28f, .30f}}, 45.50f, LM); b.tint = ST; b.sweep(u, false, {{P + .28f, .30f}, {P + .16f, .38f}, {P - .04f, .44f}}, 45.50f, LM);
"""+s[j:]
i=s.index("    // terrace side: smooth plinth"); j=s.index("    b.tint = {};\n}",i)
s=s[:i]+"""    // terrace side: a riser of blue stone under the ledge, standing on the pale paving
    for (int s = -1; s <= 1; s += 2) { float x0 = XC + s * (HL + P - .06f), x1 = s > 0 ? n1 : n0; std::vector<vec2> r = s > 0 ? std::vector<vec2>{{x0, Y1}, {XC + TC, Y1}, {XC + TC, Y1 - RN}, {x1, Y1 - RN}} : std::vector<vec2>{{x1, Y1 - RN}, {XC - TC, Y1 - RN}, {XC - TC, Y1}, {x0, Y1}}; b.tint = {150, 172, 190}; b.sweep(r, false, {{P - .07f, -.9f}, {P - .07f, .91f}}, 45.50f, M_BLUESTONE); }
"""+s[j:]
R("light(w, fp(F.f, (a + c) / 2, y - .55f, 44.3f), {.9f, .92f, 1.f}, 110, 3); }","light(w, fp(F.f, (a + c) / 2, y - .5f, 44.4f), {.9f, .92f, 1.f}, 34, 2.4f); }")
R("{150, 96, 120}, 0); q(0, 1, 0, .42f, {96, 138, 150}, .003f); q(.12f, .88f, .55f, .82f, {120, 40, 66}, .003f)","{92, 66, 86}, 0); q(0, 1, 0, .42f, {62, 92, 104}, .003f); q(.12f, .88f, .55f, .82f, {84, 40, 58}, .003f)")
R("{150, 164, 186}, 0); q(.1f, .9f, .12f, .60f, {186, 198, 212}, .003f); q(.1f, .62f, .68f, .82f, {60, 66, 96}, .003f)","{88, 98, 116}, 0); q(.1f, .9f, .12f, .60f, {112, 122, 136}, .003f); q(.1f, .62f, .68f, .82f, {44, 50, 72}, .003f)")
open(p,'w').write(s)
p='tools/campus_layout.py'; s=open(p).read()
a='add("palestone", "upper", R(77.7, -72, 78.4, -66))'; assert a in s
s=s.replace(a,a+'; add("palestone", "upper", R(54.0, -72.2, 78.4, -71.02)); add("palestone", "upper", R(94.6, -72.2, 117.9, -71.02))'); open(p,'w').write(s)
