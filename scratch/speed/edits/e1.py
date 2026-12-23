def edit(p,L):
    s=open(p).read()
    for a,b,*n in L:
        n=n[0] if n else 1; assert s.count(a)==n,(p,a[:90],s.count(a)); s=s.replace(a,b)
    open(p,'w').write(s)
edit('src/render.h',[
("Prog pStat, pInst, pStatM, pInstM; bool idPass = false; Prog pShS, pShI, pLight","Prog pStat[2][3], pInst[2][4] /* [measuring pass] and [nearest it can be: 0, 45, 90 m], [kind: kit part, tree, foliage, vehicle] */; bool idPass = false; Prog pShS, pShI[4], pLight"),
("void drawInst(Prog& p); void shadows","void drawInst(Prog* kinds, const std::function<void(Prog&)>& ready); void buildSurface(bool ids); void surface(Prog& p, const Camera& c); void shadows"),
])
edit('src/render.cpp',[
('    pStat = build("gbuffer.vert", "gbuffer.frag"); pInst = build("gbuffer.vert", "gbuffer.frag", "#define INST\\n"); pShS = build("gbuffer.vert", "shadow.frag", "#define SHADOW\\n"); pShI = build("gbuffer.vert", "shadow.frag", "#define SHADOW\\n#define INST\\n");',
 '    buildSurface(false); pShS = build("gbuffer.vert", "shadow.frag", "#define SHADOW\\n#define KIND 0\\n"); for (int k = 0; k < 4; k++) pShI[k] = build("gbuffer.vert", "shadow.frag", "#define SHADOW\\n#define INST\\n#define KIND " + std::to_string(k) + "\\n");'),
('pGlass = build("gbuffer.vert", "glass.frag");','pGlass = build("gbuffer.vert", "glass.frag", "#define KIND 0\\n");'),
('// resident memory at each step','''// The surface shader is one source and seven programs: static geometry by how near it can be (relief is marched up to 45 m, dirt along borders shows up to 90 m), things by their kind.
// Each does the same sums as one big program would, but carries only its own part, and only those that must can throw pixels away: a chip that hides surfaces before shading them can do so for all others.
void Renderer::buildSurface(bool ids) {
    const std::string d = ids ? "#define MATID\\n" : ""; for (int k = 0; k < 3; k++) pStat[ids][k] = build("gbuffer.vert", "gbuffer.frag", d + "#define KIND 0\\n#define DMIN " + std::to_string(k * 45) + "\\n"); for (int k = 0; k < 4; k++) pInst[ids][k] = build("gbuffer.vert", "gbuffer.frag", d + "#define INST\\n#define DMIN 0\\n#define KIND " + std::to_string(k) + "\\n");
}
// resident memory at each step'''),
('void Renderer::drawInst(Prog& p) {\n','void Renderer::drawInst(Prog* kinds, const std::function<void(Prog&)>& ready) {      // kinds: a program for each kind of thing\n    auto kindOf = [&](const Draw& d) { auto& P = world->protos[d.proto]; return P.foliage ? 2 : P.tree ? 1 : P.vehicle ? 3 : 0; }; static const int order[4] = {0, 2, 3, 1}; std::stable_sort(draws.begin(), draws.end(), [&](const Draw& a, const Draw& b) { return order[kindOf(a)] < order[kindOf(b)]; }); int now = -1;\n'),
('GL_STREAM_DRAW); GLint uk = p.u("uKind"), uc = p.u("uCar"); int cull = 1;','GL_STREAM_DRAW); GLint uc = -1; int cull = 1;'),
('int kind = P.foliage ? 2 : P.tree ? 1 : 0; glUniform1i(uk, kind); if (uc >= 0)','const int kind = kindOf(d); if (kind != now) { now = kind; Prog& p = kinds[kind]; glUseProgram(p.id); ready(p); uc = kind == 3 ? p.u("uCar") : -1; } if (uc >= 0)'),
('glUniform1i(pShS.u("uKind"), 0); ',''),
('        glUseProgram(pShI.id); glUniformMatrix4fv(pShI.u("uLVP"), 1, 0, F.shadow[c].m); bind(0, GL_TEXTURE_2D_ARRAY, texLeaf, pShI, "uLeaf"); select(pl, cam.p, c == 0 ? 1.f : c == 1 ? 1.4f : 2.f, true, 400.f); drawInst(pShI);',
 '        select(pl, cam.p, c == 0 ? 1.f : c == 1 ? 1.4f : 2.f, true, 400.f); drawInst(pShI, [&](Prog& p) { glUniformMatrix4fv(p.u("uLVP"), 1, 0, F.shadow[c].m); if (&p == &pShI[2]) bind(0, GL_TEXTURE_2D_ARRAY, texLeaf, p, "uLeaf"); });'),
('    for (int k = 0; k < 2; k++) { Prog& p = idPass ? (k ? pInstM : pStatM) : k ? pInst : pStat; glUseProgram(p.id); grassUniforms(p, cam, 5, false); edgeUniforms(p, 13); bind(0, GL_TEXTURE_2D_ARRAY, texAlb, p, "uAlb"); bind(1, GL_TEXTURE_2D_ARRAY, texNrm, p, "uNrm"); bind(2, GL_TEXTURE_2D_ARRAY, texLeaf, p, "uLeaf"); bind(3, GL_TEXTURE_2D, texMat, p, "uMat"); bind(4, GL_TEXTURE_2D, texGz, p, "uGz"); bind(6, GL_TEXTURE_2D, texEdge, p, "uEdge"); glUniform4f(p.u("uEdgeR"), edR.x, edR.y, edR.z, edR.w); glUniform4f(p.u("uGzR"), gzR.x, gzR.y, gzR.z, gzR.w); glUniform1i(p.u("uKind"), 0); if (!k) { glDisable(GL_CULL_FACE); /* a wall or parapet of one skin is seen from behind too */ glBindVertexArray(vaoS); if (!(skip & SKIP_STATIC)) for (auto& v : vis) {',
 '    { glDisable(GL_CULL_FACE); /* a wall or parapet of one skin is seen from behind too */ glBindVertexArray(vaoS); int now = -1; if (!(skip & SKIP_STATIC)) for (auto& v : vis) { const int k = v.first < 45 ? 0 : v.first < 90 ? 1 : 2; if (k != now) { now = k; Prog& p = pStat[idPass][k]; glUseProgram(p.id); surface(p, cam); }'),
('tick("static"); } else { glEnable(GL_CULL_FACE); if (!(skip & SKIP_INST)) { select(pl, cam.p, cam.fov / 62.f, false, 1e9f); drawInst(p); } } }\n',
 'tick("static"); glEnable(GL_CULL_FACE); if (!(skip & SKIP_INST)) { select(pl, cam.p, cam.fov / 62.f, false, 1e9f); drawInst(pInst[idPass], [&](Prog& p) { surface(p, cam); }); } }\n'),
('glUniform1i(p.u("uKind"), 0); int nt','int nt'),
('    if (!pStatM.id) { pStatM = build("gbuffer.vert", "gbuffer.frag", "#define MATID\\n"); pInstM = build("gbuffer.vert", "gbuffer.frag", "#define INST\\n#define MATID\\n"); }','    if (!pStat[1][0].id) buildSurface(true);'),
('void Renderer::frame(const Camera& cam, float dt, GLuint outFbo) {\n','''void Renderer::surface(Prog& p, const Camera& cam) {      // what every program of the surface shader reads
    grassUniforms(p, cam, 5, false); edgeUniforms(p, 13); bind(0, GL_TEXTURE_2D_ARRAY, texAlb, p, "uAlb"); bind(1, GL_TEXTURE_2D_ARRAY, texNrm, p, "uNrm"); bind(2, GL_TEXTURE_2D_ARRAY, texLeaf, p, "uLeaf"); bind(3, GL_TEXTURE_2D, texMat, p, "uMat"); bind(4, GL_TEXTURE_2D, texGz, p, "uGz"); bind(6, GL_TEXTURE_2D, texEdge, p, "uEdge"); glUniform4f(p.u("uEdgeR"), edR.x, edR.y, edR.z, edR.w); glUniform4f(p.u("uGzR"), gzR.x, gzR.y, gzR.z, gzR.w);
}
void Renderer::frame(const Camera& cam, float dt, GLuint outFbo) {
'''),
])
edit('shaders/gbuffer.frag',[
("edgy = (level || abs(gN.z) < .4) && epx < .06 && dist < 90.; if (edgy) {","edgy = DMIN < 90 && (level || abs(gN.z) < .4) && epx < .06 && dist < 90.; if (edgy) {"),
("        vec3 cutN = vec3(0.); bool cut = false;\n#ifndef INST\n","        vec3 cutN = vec3(0.); bool cut = false;\n#if !defined(INST) && DMIN < 34\n"),
("        if (!cut && disp > 0. && dist < (brk ? 14. : 45.) && thin > 0.) {","#if DMIN < 45\n        if (!cut && disp > 0. && dist < (brk ? 14. : 45.) && thin > 0.) {"),
("sunVis = 1. - sat(occ * 7.) * fade; } }\n        }\n","sunVis = 1. - sat(occ * 7.) * fade; } }\n        }\n#endif\n"),
])
