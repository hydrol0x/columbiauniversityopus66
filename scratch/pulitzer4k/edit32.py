R0='/home/user/columbiauniversityopus66/.claude/worktrees/agent-aa5636a3fb3c10fcb/'
F=R0+'src/b_furnald.cpp'; s=open(F).read()
def R(a,b,n=1):
    global s
    c=s.count(a); assert c==n,(c,a[:140]); s=s.replace(a,b)
# frieze between the sixth and seventh storeys, square on at 1954 s
R("prof(w, U, {{0, 0}, {.05f, 0}, {.05f, .11f}, {.08f, .13f}, {.08f, .18f}, {0, .20f}}, ZR0, M_LIMESTONE, STN); prof(w, U, {{0, 0}, {.05f, .0f}, {.07f, .05f}, {.12f, .09f}, {.21f, .11f}, {.21f, .19f}, {.24f, .22f}, {.24f, .245f}}, ZR1 - .29f, M_LIMESTONE, STN); prof(w, U, {{.24f, .245f}, {0, .29f}}, ZR1 - .29f, M_LIMESTONE, SOOT);",
  "prof(w, U, {{0, .03f}, {.05f, .03f}, {.05f, .23f}, {.08f, .25f}, {.08f, .29f}, {.03f, .305f}, {.03f, .325f}, {0, .33f}}, ZR0, M_LIMESTONE, STN); prof(w, U, {{0, -.12f}, {.045f, -.12f}, {.045f, .165f}, {.065f, .17f}, {.085f, .19f}, {.135f, .20f}, {.135f, .30f}, {.15f, .32f}, {.15f, .345f}}, ZR1 - .29f, M_LIMESTONE, {240, 236, 226}); prof(w, U, {{.15f, .345f}, {0, .375f}}, ZR1 - .29f, M_LIMESTONE, SOOT);")
R("float zc = 58.03f;","float zc = 58.005f;")
R("float h = .285f, t = .125f, p = -.05f; a += .02f; c -= .02f; b.box({a, p, zc - h}, {c, .02f, zc - h + t}, M_LIMESTONE, 8); b.box({a, p, zc + h - t}, {c, .02f, zc + h}, M_LIMESTONE, 8); b.box({a, p, zc - h + t}, {a + t, .02f, zc + h - t}, M_LIMESTONE, 8 | 16 | 32); b.box({c - t, p, zc - h + t}, {c, .02f, zc + h - t}, M_LIMESTONE, 8 | 16 | 32);",
  "float h = .235f, t = .125f, v = .065f, p = -.035f; a -= .015f; c += .015f; b.box({a, p, zc - h}, {c, .02f, zc - h + v}, M_LIMESTONE, 8); b.box({a, p, zc + h - v}, {c, .02f, zc + h}, M_LIMESTONE, 8); b.box({a, p, zc - h + v}, {a + t, .02f, zc + h - v}, M_LIMESTONE, 8 | 16 | 32); b.box({c - t, p, zc - h + v}, {c, .02f, zc + h - v}, M_LIMESTONE, 8 | 16 | 32);")
R("vec3 c{0, -.075f, 0}, q[4] = {{-.46f, -.03f, 0}, {0, -.03f, -.145f}, {.46f, -.03f, 0}, {0, -.03f, .145f}};","vec3 c{0, -.062f, 0}, q[4] = {{-.37f, -.03f, 0}, {0, -.03f, -.175f}, {.37f, -.03f, 0}, {0, -.03f, .175f}};")
R("m.quad({-.09f, .004f, -.17f}, {.09f, .004f, -.17f}, {.09f, .004f, .17f}, {-.09f, .004f, .17f}, M_BRICK_HALL);","m.quad({-.09f, .004f, -.165f}, {.09f, .004f, -.165f}, {.09f, .004f, .165f}, {-.09f, .004f, .165f}, M_BRICK_HALL);")
R("-.045f, -.285f}, {e < 0 ? -.09f : .19f, .03f, .285f}","-.035f, -.235f}, {e < 0 ? -.09f : .19f, .03f, .235f}"); R("{-.09f, -.045f, e < 0 ? -.285f : .17f}, {.09f, .03f, e < 0 ? -.17f : .285f}","{-.09f, -.035f, e < 0 ? -.235f : .165f}, {.09f, .03f, e < 0 ? -.165f : .235f}")
# sills no wider than the frames
R("k.bx({-1, -.07f}, {1, .07f}, {-1, -.10f}, {-1, 0}, -.075f, .15f, M_LIMESTONE); k.bx({-1, -.05f}, {1, .05f}, {-1, -.125f}, {-1, -.10f}, -.05f, .05f, M_LIMESTONE);","k.bx({-1, -.045f}, {1, .045f}, {-1, -.105f}, {-1, 0}, -.055f, .15f, M_LIMESTONE);")
# grilles: ten thin bars, two rails
R("int n = l ? 4 : 8; float r = l ? .0085f : .006f;","int n = l ? 5 : 10; float r = l ? .0075f : .0050f;"); R("for (float a : {-.86f, 0.f, .86f}) k.bx({-1, .0f}, {1, .0f}, {a, -.014f}, {a, .014f}, -.03f, -.012f, M_IRON);","for (float a : {-.33f, .34f}) k.bx({-1, .0f}, {1, .0f}, {a, -.008f}, {a, .008f}, -.03f, -.018f, M_IRON);")
R("eleven bars held by three rails","ten thin bars held by two rails")
# soot on the arched front
R("PVT{202, 199, 194}","PVT{252, 249, 242}")
R("float g = grime(x, z, W, seed, ring); b.tint = {uint8_t(clampf(t.r * g, 0, 255)), uint8_t(clampf(t.g * (g * .985f + .015f), 0, 255)), uint8_t(clampf(t.b * (g * .97f + .03f), 0, 255))};",
  "float g = grime(x, z, W, seed, ring), dl = 99; Tint tt{uint8_t(clampf(t.r * g, 0, 255)), uint8_t(clampf(t.g * (g * .985f + .015f), 0, 255)), uint8_t(clampf(t.b * (g * .97f + .03f), 0, 255))}; if (!W.empty() && W[0].arch) { const float q = soot(x, z, W, seed, ring, dl); tt = {uint8_t(t.r * (1 - .31f * q)), uint8_t(t.g * (1 - .275f * q)), uint8_t(t.b * (1 - .235f * q))}; } b.tint = tt;")
R("b.v[k].ex[3] = uint8_t(clampf(course * 100 + .01f, 1, 255)); b.v[k].ex[1] = uint8_t(ph * 255); }\n    uint32_t nx","b.v[k].ex[3] = uint8_t(clampf(course * 100 + .01f, 1, 255)); b.v[k].ex[1] = uint8_t(ph * 255); if (dl < 8) b.v[k].ex[0] = uint8_t(dl * 127 / 8.f); }\n    uint32_t nx")
R("void weather(World& w, const Face& f, float z0, float z1, Mat m, Tint t, const std::vector<Win>& W, size_t i0, float course, float ring) {",
  """// The arched front (1940, 1954 s): blue-grey soot fills the wall from the cornice to a ragged edge about the springing of the arches and runs on down in tongues beside them; the stone below is clean. dl: metres below the place where the dirt starts, the shader draws the fine runs from it
float soot(float x, float z, const std::vector<Win>& W, float seed, float ring, float& dl) {
    const float ze = 44.30f + 1.15f * (vn(x * 1.05f + seed, 2.3f) - .5f) + .55f * (vn(x * 3.3f + seed, 5.1f) - .5f); float s = ramp(ze - .40f, ze + .45f, z) * (.80f + .40f * vn(x * 1.6f + seed, z * 1.4f)); dl = z > ZC0 - .02f ? 99.f : std::max(.45f, ze + .5f - z);
    for (auto& q : W) if (q.arch) { const float hw = q.w / 2, zs = q.l.b - hw, d = std::fabs(x - q.x) - hw - ring, side = x < q.x ? 0.f : 7.7f; if (d < -.3f || z > zs + 1.1f) continue; const float len = 41.2f + 1.7f * vn(q.x * 1.7f + side, seed); s = std::max(s, std::exp(-std::max(0.f, d) / .15f) * ramp(len, len + 1.6f, z) * (.35f + 1.1f * vn(z * 1.1f + q.x * 3 + side, seed))); if (d < .4f) dl = std::min(dl, std::max(.2f, d * 3 + .5f * std::max(0.f, zs - z))); }
    return clampf(s, 0, 1.15f);
}
void weather(World& w, const Face& f, float z0, float z1, Mat m, Tint t, const std::vector<Win>& W, size_t i0, float course, float ring) {""",1)
# cornice of the low front: bands as dirty as the wall, mouldings brown
R("for (int k = 0; k < 4; k++) y0 = std::min(y0, v[k].p.y), y1 = std::max(y1, v[k].p.y); if (y1 - y0 > 2 && y0 > YB - 1.5f && y1 < YA + 1.5f && v[0].p.x > XP - .1f && y1 - y0 > 2) for (int k = 0; k < 4; k++) for (int c = 0; c < 3; c++) v[k].c[c] = uint8_t(v[k].c[c] * (c == 0 ? .74f : .77f)); }",
  "for (int k = 0; k < 4; k++) y0 = std::min(y0, v[k].p.y), y1 = std::max(y1, v[k].p.y); const bool low = y0 > YB - .3f && y1 < YA + .3f && v[0].p.x > XP - .1f && v[0].p.z < ZC1 + .2f, court = v[0].p.x > -106 && v[0].p.z < ZC1 + .2f; if (!low && !court) continue; const bool run = y1 - y0 > 2; const float K[3][3] = {{.66f, .675f, .72f}, {1.f, .97f, .95f}, {.86f, .865f, .87f}}; const float* q = low ? K[run ? 1 : 0] : K[2]; for (int k = 0; k < 4; k++) for (int c = 0; c < 3; c++) v[k].c[c] = uint8_t(v[k].c[c] * q[c]); }")
# tablet: cut letters in the colour of the stone, shell less black
R("{116, 111, 106}); } L(); }","{172, 166, 158}); } L(); }"); R("BK{70, 64, 60}","BK{128, 116, 108}"); R("b.tint = {120, 116, 112}; b.tube(r, .013f","b.tint = {166, 160, 152}; b.tube(r, .013f"); R("b.tint = {112, 108, 104}; b.tube({{c + e * 1.24f - .05f","b.tint = {160, 154, 146}; b.tube({{c + e * 1.24f - .05f")
open(F,'w').write(s); print('ok')
