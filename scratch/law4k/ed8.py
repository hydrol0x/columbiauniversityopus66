p='src/b_law.cpp'; s=open(p).read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
r("SPANDREL{50, 92, 94}","SPANDREL{25, 62, 67}")
r('G{"law_pane", 17}','G{"law_pane", 24}')
r("if (!door) for (float t : e == 0 ? std::vector<float>{.70f} : std::vector<float>{.5f}) {","if (!door && e) for (float t : {.5f}) {")
r("if (e != 2 && !door && (k * 5 + e) % 3 != 1) for (int q = 0; q < 2; q++) { const float cw = q ? 1.15f : .38f, x0 = q ? p1 - cw : p0; if (q && k % 3 == 1) continue;","const float ym = LY1 - (p0 + p1) / 2; if (e != 2 && !door && (e == 3 ? k % 2 == 0 : ym > ENT)) for (int q = 0; q < 2; q++) { const float cw = q ? 1.75f : .42f, x0 = q ? p1 - cw : p0; if (q && (e || ym > -43.4f || ym < -49.5f)) continue;")
r("m.tint = shade({120, 138, 131}, .82f + .30f * std::fabs(std::sin(i * 1.9f)));","m.tint = shade({112, 138, 134}, .90f + .16f * std::fabs(std::sin(i * 1.9f)));")
r("a = LY1 - yd + .10f, b = LY1 + 77.42f","a = LY1 - yd - .14f, b = LY1 + 77.42f")
open(p,'w').write(s)
p='src/area_revson.cpp'; s=open(p).read()
r('put("rv_planter", 158.6f, -72.6f); for (vec2 q : {vec2{163.4f','for (vec2 q : {vec2{155.3f, -71.4f}, vec2{153.0f, -60.2f}, vec2{163.4f')
r('for (vec2 q : {vec2{153.4f, -72.4f}}) put("rv_ever1", q.x, q.y, 1.38f, w.groundZ(q.x, q.y) > 48.6f ? 0 : .70f);','for (vec3 q : {vec3{155.3f, -71.4f, .90f}, vec3{153.0f, -60.2f, .68f}}) put("rv_ever1", q.x, q.y, q.z, D + .62f - w.groundZ(q.x, q.y));')
open(p,'w').write(s)
p='shaders/facade.glsl'; s=open(p).read()
r("if (mat == LITROOM && kind == 3 && hash11(floor(m.x / 5.8) * 3.1 + 2.) > .62) c = vec3(.80, .72, .54) * (lamp * .085 * (.55 + .6 * vnoise(vec2(m.x * .5, vP.z * .9)) + .25 * lp.y) + sky * .10);      // some bays with their shades down, glowing",
  "if (mat == LITROOM && kind == 3 && vP.y < -67.9 && vP.z > 50.) c = vec3(.80, .70, .52) * (lamp * .085 * (.30 + .45 * vnoise(vec2(m.x * .5, vP.z * .9)) + .22 * lp.y + 1.3 * exp(-dot(vec2(vP.y + 72.6, vP.z - 52.6), vec2(vP.y + 72.6, vP.z - 52.6)) * vec2(1.1, 3.).y)) + sky * .08);      // Law School, right of the entrance: a bare wall close behind the glass with a lamp above it (1052)")
open(p,'w').write(s)
