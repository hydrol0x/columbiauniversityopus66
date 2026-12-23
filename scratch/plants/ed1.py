import re
def sub(f, pairs):
    s=open(f).read()
    for a,b in pairs:
        assert s.count(a)>=1,(f,a[:70],s.count(a)); s=s.replace(a,b)
    open(f,'w').write(s)
sub('src/cover.h',[('CV_VINCA, CV_KINDS','CV_VINCA, CV_LOW /* pachysandra that stays a hand high */, CV_KINDS')])
h=open('src/cover.h').read(); h+='bool bareBed(float x, float y);      // beds the layout calls ivy where the film shows only soil and dead leaves\n'; open('src/cover.h','w').write(h)
sub('src/cover.cpp',[
 ('    return CV_NONE;\n}','''    if (x > 144 && x < 150.2f && y > -61 && y < -21) return CV_LOW;      // the long tree bed on Revson Plaza: tour 1072 to 1080
    return CV_NONE;
}
bool bareBed(float x, float y) {      // under and behind clipped hedges: tour 1608 to 1612 beside Butler and John Jay, and the hedges along the middle walk
    return (y < -208 && y > -259 && ((x > 39 && x < 44.8f) || (x > 49.3f && x < 55.5f && y < -228.5f))) || (y < -133 && y > -202 && ((x > -10.8f && x < -9.3f) || (x > 8.3f && x < 9.8f)));
}'''),
 ('{{.205f, 60}, {.12f, 40}, {.12f, 60}}','{{.190f, 72}, {.12f, 40}, {.12f, 60}, {.125f, 64}}'),
 ('if (k == CV_PACHYSANDRA) { float w','if (k == CV_PACHYSANDRA || k == CV_LOW) { float w'),
 ('if (kind == CV_PACHYSANDRA) {      // a bare','if (kind == CV_PACHYSANDRA || kind == CV_LOW) {      // a bare'),
 ('g.range(.044f, .068f), g.range(.0088f, .0135f)','g.range(.038f, .060f), g.range(.0080f, .0122f)'),
 ('g.range(.050f, .072f), g.range(.0110f, .0158f)','g.range(.044f, .064f), g.range(.0100f, .0145f)'),
 ('float tm = k == CV_PACHYSANDRA ?','float tm = k == CV_PACHYSANDRA || k == CV_LOW ?'),
 ('Rng g(uint64_t(std::fabs(c.x * 91 + c.y * 37)) + 5); float R = g.range(.85f, 1.25f) * .88f; for','const float R = mulchR(t) * .86f; for'),
 ('static const float PATCH = .5f','float mulchR(const Tree& t);      // b_planting.cpp\nstatic const float PATCH = .5f'),
 ('p.tone = p.kind == CV_PACHYSANDRA ? uint8_t(255 * .34f * std::exp(-e * e / 160)) : 0; p.leafy = p.kind == CV_PACHYSANDRA ? uint8_t(150 + 80 * std::exp(-e * e / 60)) : 40;','p.tone = p.kind == CV_PACHYSANDRA ? uint8_t(255 * .30f * std::exp(-e * e / 160)) : 0; p.leafy = p.kind == CV_PACHYSANDRA ? uint8_t(160 + 80 * std::exp(-e * e / 60)) : 60;'),
])
sub('shaders/cover.vert',[
 ('int sp = int(uCov.z + .5); float sd','bool low = uCov.z > 2.5; float sd'),
 ('float gap = smoothstep(.72, .88, vnoise(root * 2.3 + 41.) * .7 + n2 * .3) * .75 + (1. - smoothstep(.04, .19, d)) * .85 * smoothstep(.46, .72, vnoise(root * 1.7 + 77.));',
  'float bare = smoothstep(.42, .74, vnoise(root * 1.35 + 77.)), gap = smoothstep(.72, .88, vnoise(root * 2.3 + 41.) * .7 + n2 * .3 + (low ? .10 : 0.)) * (low ? .9 : .75) + (1. - smoothstep(.10, .16 + .22 * bare, d)) * .95 * bare;'),
 ('.95 * smoothstep(.22, .05, d)','.95 * smoothstep(.34, .08, d)'),
 ('d < .045 + .05 * r.w','d < .085 + .05 * r.w'),
 ('mix(.48, 1., smoothstep(.12, .75, hz)), mix(.25, 1., smoothstep(.3, .9, hz))','mix(.55, 1., smoothstep(.10, .70, hz)), mix(.36, 1., smoothstep(.25, .85, hz))'),
 ('float low = 1. - aN.w, share','float down = 1. - aN.w, share'),
 (', low); if (r.y > share',', down); if (r.y > share'),
 ('mix(tall / H, 1., low); vec3 n','mix(tall / H, 1., down); vec3 n'),
 ('vec4(mix(1., .7, low), mix(1., .6, low), tone, d)','vec4(mix(1., .7, down), mix(1., .6, down), tone, d)'),
])
sub('shaders/cover.frag',[
 ('int sp = int(uCov.z + .5); vec3 N','int sp = int(uCov.z + .5), la = sp; if (sp == 3) sp = 0; vec3 N'),
 ('vec3(p, float(sp))','vec3(p, float(la))'),('vec3(rm * p * .93 + .37, float(sp))','vec3(rm * p * .93 + .37, float(la))'),
 ('mix(vec3(.047, .098, .018), mix(vec3(.106, .176, .022), vec3(.225, .270, .026)','mix(vec3(.036, .084, .015), mix(vec3(.076, .148, .015), vec3(.158, .222, .018)'),
 ('rough = sp == 0 ? .46 : .42','rough = sp == 0 ? .54 : .44'),
])
sub('src/world.cpp',[('if (m0 == M_IVY && coverKind((t.a.x + t.b.x + t.c.x) / 3, (t.a.y + t.b.y + t.c.y) / 3) >= 0) { m = M_LITTER; b.tint = {168, 158, 150}; }',
 'if (m0 == M_IVY) { const float cx = (t.a.x + t.b.x + t.c.x) / 3, cy = (t.a.y + t.b.y + t.c.y) / 3; if (coverKind(cx, cy) >= 0) { m = M_LITTER; b.tint = {168, 158, 150}; } else if (bareBed(cx, cy)) { m = M_LITTER; b.tint = {196, 188, 180}; } }')])
sub('src/trees.cpp',[('if (pr[0] == "ivy_tuft" && coverKind(p.x, p.y) >= 0) continue;','if (pr[0] == "ivy_tuft" && (coverKind(p.x, p.y) >= 0 || bareBed(p.x, p.y))) continue;'),
 ('if (p.size() > 1) hedge(w, p, HG[k]["w"].f(1), HG[k]["h"].f(1));','if (p.size() < 2) continue; const float wd = HG[k]["w"].f(1), ht = HG[k]["h"].f(1); if (ht < .3f) { /* not a hedge but a band of lilyturf */ for (size_t q = 0; q + 1 < p.size(); q++) { vec2 d = normalize(p[q + 1] - p[q]), s{-d.y * wd * .5f, d.x * wd * .5f}; lilyturf(w, {p[q] - s, p[q + 1] - s, p[q + 1] + s, p[q] + s}, .30f, {255, 250, 232}); } continue; } hedge(w, p, wd, ht);')])
sub('src/b_planting.cpp',[('return g.range(.85f, 1.25f) * (t.dbh > .7f ? 1.4f : 1);','return g.range(.72f, 1.02f) * (t.dbh > .7f ? 1.2f : 1);'),
 (': g.range(.85f, 1.25f) * (t.dbh > .7f ? 1.4f : 1), z0',': mulchR(t), z0'),
 ('m.tint = {uint8_t(212 + g.i(18)), uint8_t(202 + g.i(16)), uint8_t(198 + g.i(16))}','if (soil) m.tint = {uint8_t(212 + g.i(18)), uint8_t(202 + g.i(16)), uint8_t(198 + g.i(16))}; else m.tint = {uint8_t(146 + g.i(16)), uint8_t(140 + g.i(14)), uint8_t(116 + g.i(12))}')])
sub('src/area_uppercampus.cpp',[('{X(19.0f), 46.9f}}, .30f, {200, 225, 215})','{X(19.0f), 46.9f}}, .30f, {160, 168, 255})')])
s=open('src/area_revson.cpp').read(); a='b.push_back({TREEBED, .48f, .55f, "lawn", M_GRANITE});'; assert a in s; s=s.replace(a,a.replace('"lawn"','"ivy"')); l='    soil(w, "ivy", {{145, -60}, {147.7f, -60}, {149.25f, -58}, {149.25f, -51.5f}, {145, -53}}, D + .44f);\n'; assert l in s; s=s.replace(l,''); open('src/area_revson.cpp','w').write(s)
