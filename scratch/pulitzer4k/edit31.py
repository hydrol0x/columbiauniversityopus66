R0='/home/user/columbiauniversityopus66/.claude/worktrees/agent-aa5636a3fb3c10fcb/'
F=R0+'src/b_furnald.cpp'; s=open(F).read()
def R(a,b,n=1):
    global s
    c=s.count(a); assert c==n,(c,a[:140]); s=s.replace(a,b)
R("if (b.v[k].mat == M_COPPER) b.v[k].ex[1] = 200; }","if (b.v[k].mat == M_COPPER && unpackN(b.v[k].n).z < .10f) b.v[k].ex[1] = 200; }")
R("s.tint = mas::shade(ROLL, .62f);","s.tint = mas::shade(ROLL, .80f);"); R("const Tint ROLL{206, 216, 210};","const Tint ROLL{232, 236, 224};")
R("{255, 84, 128}","{255, 214, 200}"); R("const Tint PAN{208, 218, 200}","const Tint PAN{230, 238, 222}")
# dormer: apron of roof copper at the foot, four panes high
R("Q(0, a, 0, zf, he, M_COPPER); Q(b, len, 0, zf, he, M_COPPER); Q(a, b, 0, zf, z0, M_COPPER);","const float zm = .17f; m.tint = CU; Q(0, len, 0, zf, zm, M_COPPER); m.tint = BODY; Q(0, a, 0, zm, he, M_COPPER); Q(b, len, 0, zm, he, M_COPPER); Q(a, b, 0, zm, z0, M_COPPER);")
R("bar(a + f, b - f, zz - .025f, zz + .025f, .012f); } };","bar(a + f, b - f, zz - .03f, zz + .03f, .014f); } if (hw > .3f && !l) for (int k = 0; k < 2; k++) { const float zz = z0 + (z1 - z0) * (.27f + .48f * k); Q(a + f, b - f, -.004f, zz - .012f, zz + .012f, M_SASH); } };")
# antefixes and masks of our own colour
R('q.name = "fu_lion"; for (auto& M : q.lod) for (auto& v : M.v) {','q.name = "fu_lion"; for (auto& M : q.lod) for (auto& v : M.v) { v.p = v.p * 1.22f;')
R('v.c[2] = CU.b; v.ex[1] = 200; } w.addProto(std::move(q)); }','v.c[2] = CU.b; v.ex[1] = 200; } w.addProto(std::move(q)); }\n    if (int id = w.proto("antefix_copper"); id >= 0) { Proto q = w.protos[id]; q.name = "fu_ante"; for (auto& M : q.lod) for (auto& v : M.v) { v.c[0] = 224; v.c[1] = 232; v.c[2] = 214; v.ex[1] = 200; } w.addProto(std::move(q)); }')
R('w.put("antefix_copper", {q.x + .028f','w.put("fu_ante", {q.x + .028f'); R("ZE + .63f}, yaw, 0, 0, {}, 1.f)","ZE + .60f}, yaw, 0, 0, {}, 1.f)")
R("strip(side < 0 ? -W : W - .07f, side < 0 ? -W + .07f : W, -H + .05f, H - .05f, .04f);","m.tint = WHT; strip(side < 0 ? -W : W - .075f, side < 0 ? -W + .075f : W, -H + .05f, H - .05f, .055f); m.tint = CU;")
R("ZE, M_LIMESTONE, {150, 141, 134}, .8f);","ZE, M_LIMESTONE, {120, 112, 106}, .7f);")
open(F,'w').write(s); print('ok')
