def rep(s,a,b,n=1):
    assert s.count(a)==n,(s.count(a),a[:80]); return s.replace(a,b)
p='src/render.cpp'; s=open(p).read()
s=rep(s,'std::vector<std::vector<std::vector<uint8_t>>> out(n); const int bs0 = dx5 ? 16 : 8;\n','''std::vector<std::vector<uint8_t>> out(n) /* all levels of a layer, one after the other */; const int bs0 = dx5 ? 16 : 8; GLuint pbo;
    std::vector<size_t> at{0}; for (int l = 0; l < levels; l++) { const size_t s = size_t(std::max(1, size >> l)), b = std::max<size_t>(1, s / 4); at.push_back(at[l] + (bc ? b * b * bs0 : s * s * 4)); }
''')
s=rep(s,' std::vector<uint8_t> z; size_t want = 0; auto bytes = [&](int l) { int s = std::max(1, size >> l); return bc ? size_t(std::max(1, s / 4)) * std::max(1, s / 4) * 16 : size_t(s) * s * 4; }; for (int l = 0; l < levels; l++) want += bytes(l);\n','\n')
s=rep(s,'if (readFile(cache, z) && z.size() == want) { out[k].resize(levels); size_t p = 0; for (int l = 0; l < levels; l++) { out[k][l].assign(z.begin() + p, z.begin() + p + bytes(l)); p += bytes(l); } return; } }','if (readFile(cache, out[k]) && out[k].size() == at[levels]) return; }')
s=rep(s,'        out[k].resize(levels); int s = w;','        out[k].assign(at[levels], 0); int s = w;')
s=rep(s,'if (!bc) out[k][l] = im; else { int bw = std::max(1, s / 4), bs = dx5 ? 16 : 8; auto& o = out[k][l]; o.resize(size_t(bw) * bw * bs); uint8_t','uint8_t* o = &out[k][at[l]]; if (!bc) memcpy(o, im.data(), std::min(im.size(), at[l + 1] - at[l])); else { int bw = std::max(1, s / 4), bs = bs0; uint8_t')
s=rep(s,'{ std::vector<std::pair<const void*, size_t>> parts; for (auto& l : out[k]) parts.push_back({l.data(), l.size()}); putFile(cache, parts); }','putFile(cache, {{out[k].data(), out[k].size()}});')
i=s.index('    for (int k = from; k < from + many; k++) { for (int l'); j=s.index('\n',i)
s=s[:i]+'''    for (int k = from; k < from + many; k++) {
        glGenBuffers(1, &pbo); glBindBuffer(GL_PIXEL_UNPACK_BUFFER, pbo); glBufferData(GL_PIXEL_UNPACK_BUFFER, GLsizeiptr(at[levels]), out[k].data(), GL_STREAM_DRAW);      // by way of a buffer: a driver may keep a second copy of what it takes from ordinary memory
        for (int l = 0; l < levels; l++) { const int s = std::max(1, size >> l); if (bc) glCompressedTexSubImage3D(GL_TEXTURE_2D_ARRAY, l, 0, 0, k, s, s, 1, fmt, GLsizei(at[l + 1] - at[l]), (void*)at[l]); else glTexSubImage3D(GL_TEXTURE_2D_ARRAY, l, 0, 0, k, s, s, 1, GL_RGBA, GL_UNSIGNED_BYTE, (void*)at[l]); }
        glBindBuffer(GL_PIXEL_UNPACK_BUFFER, 0); glDeleteBuffers(1, &pbo);'''+s[j:]
s=rep(s,'const uint8_t* q = out[k][levels - 1].data(); float c[3];','const uint8_t* q = &out[k][at[levels - 1]]; float c[3];')
s=rep(s,'        out[k] = {}; } }\n','        std::vector<uint8_t>().swap(out[k]); } }\n')
# models first
i=s.index('    auto& m = w.st; size_t nt = m.i.size() / 3;'); j=s.index('    std::vector<uint32_t> pi; pg.assign'); k=s.index('    fprintf(stderr, "models: '); 
k2=s.index('\n',k)+1
s=s[:i]+s[j:k2]+s[i:j]+s[k2:]
open(p,'w').write(s)
p='src/main.cpp'; s=open(p).read()
s=rep(s,'fprintf(stderr, "world built in','giveBack(); fprintf(stderr, "world built in'); open(p,'w').write(s)
