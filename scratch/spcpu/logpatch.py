p='src/render.cpp'; s=open(p).read()
def r(a,b,n=1):
    global s
    assert s.count(a)>=1,a; s=s.replace(a,b,n)
blk='''// DRAWSTATS=file: every draw of every frame as a line "frame pass name lod/levels copies triangles pixels", for finding what weighs much and shows little
struct DrawLog { FILE* f = nullptr; GLuint q = 0; const char* pass = "main"; int frame = 0; DrawLog() { if (const char* e = getenv("DRAWSTATS")) f = fopen(e, "a"); }
    void begin() { if (!q) glGenQueries(1, &q); glBeginQuery(GL_SAMPLES_PASSED, q); } void end(const char* n, int lod, int nl, uint32_t copies, uint32_t tris) { glEndQuery(GL_SAMPLES_PASSED); GLint v = 0; glGetQueryObjectiv(q, GL_QUERY_RESULT, &v); fprintf(f, "%d %s %s %d/%d %u %u %d\\n", frame, pass, n, lod, nl, copies, tris, v); } };
static DrawLog& dlog() { static DrawLog d; return d; }
'''
k=s.index('void Renderer::select('); s=s[:k]+blk+s[k:]
a=s.index('    static bool dbg = getenv("DRAWSTATS");'); b=s.index('\n',a); s=s[:a]+'    DrawLog& log = dlog();'+s[b:]
r('glDrawElementsInstanced(GL_TRIANGLES, int(pg[d.proto].count[d.lod])','if (log.f) log.begin(); glDrawElementsInstanced(GL_TRIANGLES, int(pg[d.proto].count[d.lod])')
r('int(d.count)); stats[1]++;','int(d.count)); if (log.f) log.end(P.name.c_str(), d.lod, P.nlod, d.count, uint32_t(pg[d.proto].count[d.lod] / 3 * d.count)); stats[1]++;')
r('if (seen(pl, ch.lo, ch.hi, 4)) { glDrawElements(GL_TRIANGLES, int(ch.count), GL_UNSIGNED_INT, (void*)(size_t(ch.first) * 4));','if (seen(pl, ch.lo, ch.hi, 4)) { if (dlog().f) dlog().begin(); glDrawElements(GL_TRIANGLES, int(ch.count), GL_UNSIGNED_INT, (void*)(size_t(ch.first) * 4)); if (dlog().f) dlog().end("static", 0, 1, 1, ch.count / 3);')
r('glDrawElements(GL_TRIANGLES, int(v.second->count), GL_UNSIGNED_INT, (void*)(size_t(v.second->first) * 4)); stats[0]','if (dlog().f) dlog().begin(); glDrawElements(GL_TRIANGLES, int(v.second->count), GL_UNSIGNED_INT, (void*)(size_t(v.second->first) * 4)); if (dlog().f) { char nm[64]; snprintf(nm, sizeof nm, "static@%.0f,%.0f", (v.second->lo.x + v.second->hi.x) / 2, (v.second->lo.y + v.second->hi.y) / 2); dlog().end(nm, 0, 1, 1, v.second->count / 3); } stats[0]')
r('glClear(GL_DEPTH_BUFFER_BIT); vec4 pl[6]; frustum(F.shadow[c], pl);','glClear(GL_DEPTH_BUFFER_BIT); static const char* cn[4] = {"sh0", "sh1", "sh2", "sh3"}; dlog().pass = cn[c]; vec4 pl[6]; frustum(F.shadow[c], pl);')
r('    glDisable(GL_POLYGON_OFFSET_FILL); glEnable(GL_CULL_FACE);\n}','    glDisable(GL_POLYGON_OFFSET_FILL); glEnable(GL_CULL_FACE); dlog().pass = "main";\n}')
r('lastVP = cur; haveLast = true; frameNo++;','lastVP = cur; haveLast = true; frameNo++; dlog().frame = frameNo;')
open(p,'w').write(s)
