def rep(s,a,b,n=1):
    assert s.count(a)==n,(s.count(a),a[:110]); return s.replace(a,b)
p='src/render.cpp'; s=open(p).read()
line='''    { double t0 = nowSeconds(); static const bool off = getenv("NOCORNERS"); std::vector<uint64_t> ed = off ? std::vector<uint64_t>(m.v.size(), 0u) : findCorners(w); std::vector<uint32_t>().swap(m.i); GLuint b; glGenBuffers(1, &b); glBindBuffer(GL_ARRAY_BUFFER, b); stillBuffer(GL_ARRAY_BUFFER, ed.size() * 8, ed.data()); glEnableVertexAttribArray(5); glVertexAttribPointer(5, 4, GL_UNSIGNED_SHORT, 1, 8, (void*)0); fprintf(stderr, "corners %.2fs\\n", nowSeconds() - t0); }
'''
s=rep(s,line,'    std::vector<uint32_t>().swap(m.i);\n')
s=rep(s,'glGenVertexArrays(1, &vaoS); glBindVertexArray(vaoS); glGenBuffers(1, &iboS);','glBindVertexArray(vaoS); glGenBuffers(1, &iboS);')
s=rep(s,'void Renderer::uploadWorld(World& w) {\n','''void Renderer::sendCorners(World& w) {      // the search needs a gigabyte for a moment, so it comes while little else is there
    double t0 = nowSeconds(); static const bool off = getenv("NOCORNERS"); { std::vector<uint64_t> ed = off ? std::vector<uint64_t>(w.st.v.size(), 0u) : findCorners(w); glGenVertexArrays(1, &vaoS); glBindVertexArray(vaoS); GLuint b; glGenBuffers(1, &b); glBindBuffer(GL_ARRAY_BUFFER, b); stillBuffer(GL_ARRAY_BUFFER, ed.size() * 8, ed.data()); glEnableVertexAttribArray(5); glVertexAttribPointer(5, 4, GL_UNSIGNED_SHORT, 1, 8, (void*)0); } giveBack(); fprintf(stderr, "corners %.2fs\\n", nowSeconds() - t0);
}
void Renderer::uploadWorld(World& w) {
''')
s=rep(s,'rss("models sent"); loadMaterials();','rss("models sent"); sendCorners(w); rss("corners"); loadMaterials();'); open(p,'w').write(s)
p='src/render.h'; s=open(p).read(); s=rep(s,'void sendModels(World& w); ','void sendModels(World& w); void sendCorners(World& w); '); open(p,'w').write(s)
