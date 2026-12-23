def rep(s,a,b,n=1):
    assert s.count(a)==n,(s.count(a),a[:80]); return s.replace(a,b)
p='src/render.cpp'; s=open(p).read()
s=rep(s,'''    int n = int(files.size()), levels = 1; while ((size >> levels) > 0) levels++; bool dx5''','''    // A dozen layers are held at a time: read, sent, and let go of.
    int n = int(files.size()), levels = 1; while ((size >> levels) > 0) levels++; bool dx5''')
s=rep(s,'''GL_RGBA8; std::vector<std::vector<std::vector<uint8_t>>> out(n);
    parallelFor(n, [&](int k) {
        int w = 0''','''GL_RGBA8; std::vector<std::vector<std::vector<uint8_t>>> out(n); const int bs0 = dx5 ? 16 : 8;
    glGenTextures(1, &tex); glBindTexture(GL_TEXTURE_2D_ARRAY, tex); for (int l = 0; l < levels; l++) { const int s = std::max(1, size >> l), b = std::max(1, s / 4); if (!bc) glTexImage3D(GL_TEXTURE_2D_ARRAY, l, fmt, s, s, n, 0, GL_RGBA, GL_UNSIGNED_BYTE, nullptr); else { void* zero = calloc(size_t(b) * b * n, bs0); glCompressedTexImage3D(GL_TEXTURE_2D_ARRAY, l, fmt, s, s, n, 0, bs0 * b * b * n, zero); free(zero); } }
    const int BATCH = 12; for (int from = 0; from < n; from += BATCH) { const int many = std::min(BATCH, n - from); parallelFor(many, [&](int q) {
        const int k = from + q; int w = 0''')
s=rep(s,'''putFile(cache, parts); }
    });
    if (kind == 0) { gMean.resize(n); for (int k = 0; k < n; k++) {''','''putFile(cache, parts); }
    });
    for (int k = from; k < from + many; k++) { for (int l = 0; l < levels; l++) { const int s = std::max(1, size >> l), b = std::max(1, s / 4); if (bc) glCompressedTexSubImage3D(GL_TEXTURE_2D_ARRAY, l, 0, 0, k, s, s, 1, fmt, bs0 * b * b, out[k][l].data()); else glTexSubImage3D(GL_TEXTURE_2D_ARRAY, l, 0, 0, k, s, s, 1, GL_RGBA, GL_UNSIGNED_BYTE, out[k][l].data()); }
        if (kind == 0) {''')
s=rep(s,'''const uint8_t* q = out[k][levels - 1].data(); float c[3];''','''gMean.resize(n); const uint8_t* q = out[k][levels - 1].data(); float c[3];''')
i=s.index('std::pow(c[2], 2.2f)}; } }\n'); j=s.index('    glTexParameteri(GL_TEXTURE_2D_ARRAY, GL_TEXTURE_MIN_FILTER',i)
s=s[:i]+'std::pow(c[2], 2.2f)}; }\n        out[k] = {}; } }\n'+s[j:]
open(p,'w').write(s)
p='src/gl.h'; s=open(p).read()
i=s.index('COPYBUFFERSUBDATA'); print(s[i-60:i+60]); 
import re
if 'COMPRESSEDTEXSUBIMAGE3D' not in s:
    s=s[:i-2]+'X(COMPRESSEDTEXSUBIMAGE3D, CompressedTexSubImage3D) '+s[i-2:]
open(p,'w').write(s)
