import re
def sub(f, pairs):
    s=open(f).read()
    for a,b in pairs:
        assert s.count(a)==1,(f,a[:60],s.count(a)); s=s.replace(a,b)
    open(f,'w').write(s)
sub('src/world.h',[
("    Grid nearG, farG; float at(float x, float y) const { return nearG.in(x, y) ? nearG.at(x, y) : farG.at(x, y); }",
 "    Grid nearG, farG, parkG; float at(float x, float y) const { return !parkG.z.empty() && parkG.in(x, y) ? parkG.at(x, y) : nearG.in(x, y) ? nearG.at(x, y) : farG.at(x, y); }      // parkG: 2 m survey of Riverside Park"),
("void buildHorizon(World& w); void buildStreets(World& w);","void riversideLoad(World& w); void riversideStairs(World& w); void riversidePlant(World& w); bool inRiverside(float x, float y);      // area_riverside.cpp: the park's own ground, cut into the street data while it loads\nvoid buildHorizon(World& w); void buildStreets(World& w);"),
])
sub('src/world.cpp',[
("w.stairR.push_back(r); }\n    w.buildGroundIndex();","w.stairR.push_back(r); }\n    riversideLoad(w); w.buildGroundIndex(); riversideStairs(w);"),
("        auto it = SM.find(kv.first); Mat m =","        if (kv.first.compare(0, 3, \"rp_\") == 0) continue;      // drawn by area_riverside.cpp\n        auto it = SM.find(kv.first); Mat m ="),
])
sub('src/horizon.cpp',[
("if (X < shoreNY(cy)) continue;","if (X < shoreNY(cy) || (inRiverside(cx, cy) || (cx < -300 && cy > -700 && cy < 700))) continue;"),
("d = shoreNJ(y + 100); m.tint = {150, 145, 138}; m.quad({a - 4, y, .3f}, {a, y, Z(a, y)}, {b, y + 100, Z(b, y + 100)}, {b - 4, y + 100, .3f}, M_SCHIST);",
 "d = shoreNJ(y + 100); if (y >= -700 && y < 700) a = b = -537;      // Riverside Park has its own shore; the river runs in under its stones\n        else { m.tint = {150, 145, 138}; m.quad({a - 4, y, .3f}, {a, y, Z(a, y)}, {b, y + 100, Z(b, y + 100)}, {b - 4, y + 100, .3f}, M_SCHIST); }"),
])
sub('src/horizon.cpp',[("(inRiverside(cx, cy) || (cx < -300 && cy > -700 && cy < 700))","(cx < -300 && cy > -700 && cy < 700)")])
sub('src/props.cpp',[("if (std::fabs(t.p.x) > 420 || std::fabs(t.p.y) > 640) continue; vec2 c, d;","if (std::fabs(t.p.x) > 420 || std::fabs(t.p.y) > 640 || inRiverside(t.p.x, t.p.y)) continue; vec2 c, d;")])
sub('tools/web_bundle.py',[
("('ground', 36)):","('ground', 36), ('riverpark', 12), ('riverside_z', 4)):"),
("core.append(('assets/world/features.json', open(f'{R}/assets/world/features.json', 'rb').read()))","for n in ('features', 'riverside'): core.append((f'assets/world/{n}.json', open(f'{R}/assets/world/{n}.json', 'rb').read()))"),
])
sub('src/area_riverside.cpp',[
(" F.name = \"leaf_rp\" + std::to_string(v); F.foliage = true; F.nlod = 2; F.dist[0] = 40; F.dist[1] = 220;",""),("Proto P, F; P.name = \"rp_shrub\"","Proto P; P.name = \"rp_shrub\""),("w.addProto(std::move(P)); (void)F; }","w.addProto(std::move(P)); }"),
("\"litter_leaf_rp\"","\"litter_leaf\""),("\"ivy_rp\"","\"ivy_tuft\""),("static void undergrowth(World& w) {\n","void riversidePlant(World& w) {\n    if (S.empty()) return;\n"),(" undergrowth(w); traffic(w);"," traffic(w);"),
])
