open('shaders/early.frag','w').write('''// The still world's depth, laid down before its surfaces: the long surface shader then runs once for a pixel, not for walls that others hide afterwards. Near by, corners are cut round
// (cornerCut) and let see what is behind them, so there a strip along every outside edge is left out.
in vec4 vEd;
void main() { if (gl_FragCoord.w > 1. / 36. && any(lessThan(abs(vEd - .12), vec4(.14)))) discard; }
''')
s=open('src/render.cpp').read()
a="""int now = -1; if (!(skip & SKIP_STATIC)) for (auto& v : vis) for (int q = cells[v.second].first; q < cells[v.second].last; q++) { auto& c = chunks[q]; if (!seen(pl, c.lo, c.hi)) continue; const float d = boxDist(cam.p, c.lo, c.hi); const int k"""
assert a in s
s=s.replace(a,"""int now = -1;
        // early.frag: everywhere on common graphics cards. Apple's chips sort out by themselves what is hidden, except where a shader leaves pixels out, which is the near one (cornerCut)
        static const int early = getenv("EARLY") ? atoi(getenv("EARLY")) : strstr((const char*)glGetString(GL_RENDERER), "Apple") ? 1 : 2; static std::vector<int> show; show.clear();      // 0 off, 1 what is near, 2 all
        if (!(skip & SKIP_STATIC)) for (auto& v : vis) for (int q = cells[v.second].first; q < cells[v.second].last; q++) if (seen(pl, chunks[q].lo, chunks[q].hi)) show.push_back(q);
        if (early) { glColorMask(0, 0, 0, 0); glEnable(GL_POLYGON_OFFSET_FILL); glPolygonOffset(1, 8); glUseProgram(pEarly.id); for (int q : show) if (early > 1 || boxDist(cam.p, chunks[q].lo, chunks[q].hi) < 45) addRun(chunks[q]); drawRuns(); glDisable(GL_POLYGON_OFFSET_FILL); glColorMask(1, 1, 1, 1); }
        for (int q : show) { auto& c = chunks[q]; const float d = boxDist(cam.p, c.lo, c.hi); const int k""")
a="pAO = build(\"fs.vert\", \"gtao.frag\");"; assert s.count(a)==1
s=s.replace(a,a+" pEarly = build(\"gbuffer.vert\", \"early.frag\", \"#define KIND 0\\n\");")
open('src/render.cpp','w').write(s)
s=open('src/render.h').read(); a="Prog pGlass, pMirror,"; assert a in s; s=s.replace(a,"Prog pEarly, pGlass, pMirror,"); open('src/render.h','w').write(s)
# the rust and dents of metal keep their old pattern to the last bit
s=open('shaders/metal.glsl').read(); assert '#define vnoise' not in s
s="float vnoise1(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); return mix(mix(hash12(i), hash12(i + vec2(1, 0)), f.x), mix(hash12(i + vec2(0, 1)), hash12(i + vec2(1, 1)), f.x), f.y); }      // vnoise() corner by corner: rust and dents turn on its last bits, so they keep the pattern they were judged with\n#define vnoise vnoise1\n"+s.rstrip('\n')+"\n#undef vnoise\n"
open('shaders/metal.glsl','w').write(s)
