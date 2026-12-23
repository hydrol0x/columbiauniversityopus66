exec(open('/tmp/claude-0/s/948675706019/scratchpad/speed/edits/e1.py').read().split("edit('src")[0])
s=open('src/render.cpp').read(); a=s.index('void Renderer::shadows(const Camera& cam) {'); b=s.index('\n}\n',a)+3
s=s[:a]+'''void Renderer::castStatic(const vec4 pl[6], float) {
    glDisable(GL_CULL_FACE); glBindVertexArray(vaoS); for (auto& o : cells) if (seen(pl, o.lo, o.hi, 4)) for (int q = o.first; q < o.last; q++) if (seen(pl, chunks[q].lo, chunks[q].hi, 4)) addRun(chunks[q]); drawRuns();
}
// Four maps, each a square of whole texels round the part of the view it serves. The same point of the world always falls on the same texel, so while one walks about a map is kept: its texels stay where they are, only the
// strips that come into the square are drawn, over those that left it on the other side (the map is a torus, light.frag wraps). A tile more is drawn anew every frame, so that leaves in the wind and changes in
// what stands there reach every part of the maps within 4, 9 and 16 frames; the nearest map is drawn whole each time. Stills draw everything.
void Renderer::shadows(const Camera& cam) {
    static const int test = getenv("SHADOWKEEP") ? atoi(getenv("SHADOWKEEP")) : 0;      // to compare: 1 stills keep the maps too, 2 and without the tiles, 3 the window draws everything as stills do
    const bool keep = test ? test < 3 : accum < 0; const vec3 now = sunDirOf(look); const float key = float(preset * 2 + showDay()) * 1000 + dayShown; const int N = shadowSize; static const float ends[5] = {0, 13, 44, 150, 620}; static const int grid[4] = {1, 2, 3, 4};
    if (!keep || key != shKey || length(now - shL) > 3.5e-4f) { shKey = key; shL = now; for (auto& s : sm) s.ok = false; }      // the sun may run 1/50 of a degree ahead of the maps
    const float range = 1500, asp = float(rw) / rh, tf = std::tan(cam.fov * PI / 360); F.misc2.z = range; const vec3 f = cam.dir(); glEnable(GL_POLYGON_OFFSET_FILL); glPolygonOffset(1.5f, 2.f); auto down = [N](long a) { return a >= 0 ? a / N : -((N - 1 - a) / N); };
    for (int c = 0; c < 4; c++) {
        const float n = ends[c] * .85f, e = ends[c + 1], k2 = tf * tf * (1 + asp * asp), cz = std::min(e, (n + e) * .5f * (1 + k2)), r = std::ceil(std::max(length(vec2{e - cz, e * std::sqrt(k2)}), length(vec2{cz - n, n * std::sqrt(k2)}))), tx = 2 * r / N;
        const vec3 ct = cam.p + f * cz; const mat4 v = lookDir({0, 0, 0}, -(c ? shL : now), {0, 0, 1}); vec4 q = v * vec4{ct.x, ct.y, ct.z, 1}; const long ox = long(std::floor(q.x / tx)) - N / 2, oy = long(std::floor(q.y / tx)) - N / 2; q.x = std::floor(q.x / tx) * tx; q.y = std::floor(q.y / tx) * tx; if (keep) q.z = std::floor(q.z / 64) * 64;
        F.shadow[c] = ortho(q.x - r, q.x + r, q.y - r, q.y + r, -q.z - range * .6f, -q.z + range * .4f) * v; (&F.cascade.x)[c] = tx; auto& s = sm[c]; glBindFramebuffer(GL_FRAMEBUFFER, shadowFbo[c]);
        auto draw = [&](const mat4& part) { vec4 pl[6]; frustum(part, pl); glUseProgram(pShS.id); glUniformMatrix4fv(pShS.u("uLVP"), 1, 0, F.shadow[c].m); castStatic(pl, tx);
            select(pl, cam.p, c == 0 ? 1.f : c == 1 ? 1.4f : 2.f, true, 400.f); drawInst(pShI, [&](Prog& p) { glUniformMatrix4fv(p.u("uLVP"), 1, 0, F.shadow[c].m); if (&p == &pShI[2]) bind(0, GL_TEXTURE_2D_ARRAY, texLeaf, p, "uLeaf"); }); };
        const long X = std::max(ox, s.ox), Y = std::max(oy, s.oy), X1 = std::min(ox, s.ox) + N, Y1 = std::min(oy, s.oy) + N;      // what the old square and the new one share
        if (!c || !s.ok || s.r != r || s.z != q.z || X1 - X < N / 2 || Y1 - Y < N / 2) { s = {true, ox, oy, ox, oy, r, q.z, 0}; glViewport(0, 0, N, N); glClear(GL_DEPTH_BUFFER_BIT); draw(F.shadow[c]); }
        else {
            auto fill = [&](long x0, long x1, long y0, long y1) {      // from texel to texel of the world, in as many pieces as the edge of the map cuts it into
                if (x0 < x1 && y0 < y1) for (long j = down(y0 - s.by); j <= down(y1 - 1 - s.by); j++) for (long i = down(x0 - s.bx); i <= down(x1 - 1 - s.bx); i++) {
                    const long bx = s.bx + i * N, by = s.by + j * N, a0 = std::max(x0, bx), a1 = std::min(x1, bx + N), b0 = std::max(y0, by), b1 = std::min(y1, by + N); glViewport(int(ox - bx), int(oy - by), N, N); glScissor(int(a0 - bx), int(b0 - by), int(a1 - a0), int(b1 - b0)); glClear(GL_DEPTH_BUFFER_BIT);
                    draw(ortho((a0 - 1) * tx, (a1 + 1) * tx, (b0 - 1) * tx, (b1 + 1) * tx, -q.z - range * .6f, -q.z + range * .4f) * v); } };
            glEnable(GL_SCISSOR_TEST); fill(ox, X, oy, oy + N); fill(X1, ox + N, oy, oy + N); fill(X, X1, oy, Y); fill(X, X1, Y1, oy + N); s.ox = ox; s.oy = oy;
            if (test != 2) { const int g = grid[c], t = s.tile++ % (g * g), tx0 = N * (t % g) / g, tx1 = N * (t % g + 1) / g, ty0 = N * (t / g) / g, ty1 = N * (t / g + 1) / g; const long i0 = down(ox - s.bx), j0 = down(oy - s.by);
                for (long j = j0; j < j0 + 2; j++) for (long i = i0; i < i0 + 2; i++) fill(std::max(ox, s.bx + i * N + tx0), std::min(ox + N, s.bx + i * N + tx1), std::max(oy, s.by + j * N + ty0), std::min(oy + N, s.by + j * N + ty1)); }
            glDisable(GL_SCISSOR_TEST);
        }
        F.wrap[c] = {float((s.ox - s.bx) - down(s.ox - s.bx) * N) / N, float((s.oy - s.by) - down(s.oy - s.by) * N) / N, 0, 0};
    }
    glDisable(GL_POLYGON_OFFSET_FILL); glEnable(GL_CULL_FACE);
}
'''+s[b:]
open('src/render.cpp','w').write(s)
edit('src/render.cpp',[("glTexParameteri(GL_TEXTURE_2D_ARRAY, p, GL_NEAREST); for (GLenum p : {GL_TEXTURE_WRAP_S, GL_TEXTURE_WRAP_T}) glTexParameteri(GL_TEXTURE_2D_ARRAY, p, GL_CLAMP_TO_EDGE);","glTexParameteri(GL_TEXTURE_2D_ARRAY, p, GL_NEAREST); for (GLenum p : {GL_TEXTURE_WRAP_S, GL_TEXTURE_WRAP_T}) glTexParameteri(GL_TEXTURE_2D_ARRAY, p, GL_REPEAT);")])
edit('src/render.h',[("grid, year, moon, disc, bounce, hour; };","grid, year, moon, disc, bounce, hour, wrap[4]; };"),
("void shadows(const Camera& c);","void shadows(const Camera& c); void castStatic(const vec4 planes[6], float texel);\n    struct ShadowMap { bool ok = false; long ox = 0, oy = 0 /* first texel of the square */, bx = 0, by = 0 /* the texel kept at the corner of the map */; float r = 0, z = 0; int tile = 0; } sm[4]; vec3 shL{0, 0, 0}; float shKey = -1;")])
edit('shaders/frame.glsl',[("lit rooms, free, 1 = any hour (daylight.cpp)\n","lit rooms, free, 1 = any hour (daylight.cpp)\n    vec4 uWrap[4];      // xy: where the corner of each shadow map's square lies in its texture\n")])
edit('shaders/light.frag',[
("float shadowTap(vec3 c, float lay) { return step(c.z, texture(uSM, vec3(c.xy, lay)).r); }","float shadowDepth(vec2 u, int c) { float h = .5 / float(textureSize(uSM, 0).x); return texture(uSM, vec3(clamp(u, h, 1. - h) + uWrap[c].xy, float(c))).r; }"),
("float d = texture(uSM, vec3(u.xy + vogel(i, 8, rnd) * search, float(c))).r;","float d = shadowDepth(u.xy + vogel(i, 8, rnd) * search, c);"),
("s2 += shadowTap(vec3(u.xy + vogel(i, 12, rnd + .37) * rad, u.z), float(c));","s2 += step(u.z, shadowDepth(u.xy + vogel(i, 12, rnd + .37) * rad, c));"),
("float d = texture(uSM, vec3(u.xy + vogel(i, 12, rnd) * rad, float(c))).r;","float d = shadowDepth(u.xy + vogel(i, 12, rnd) * rad, c);"),
])
edit('src/main.cpp',[("        a.r.accum = frames > 0 ? 0 : -1; for (int f = 0;","        if (const char* e = getenv(\"APPROACH\")) { const Camera to = a.cam; const int n = atoi(e); for (int f = 0; f < n; f++) { const float u = 1 - float(f) / n; a.cam = to; a.cam.yaw += .5f * u; a.cam.p = to.p + vec3{3 * u, -2 * u, 0}; a.r.accum = 0; a.r.frame(a.cam, .016f, 0); } a.cam = to; }      // comes walking, to try what is kept from frame to frame\n        a.r.accum = frames > 0 ? 0 : -1; for (int f = 0;")])
