p='src/render.cpp'; s=open(p).read()
i=s.index('Renderer::Prog Renderer::build(')
s=s[:i]+'''// Compiling the big surface shader takes seconds, so drivers that can hand out a finished program get it back at the next start, under a hash of its text and of the driver's name.
static std::string cacheDir(); static uint64_t hashBytes(uint64_t h, const std::vector<uint8_t>& d);
static std::string progFile(const std::string& text) {
#ifdef __EMSCRIPTEN__
    return "";
#else
    static int can = -1; static std::string drv; if (can < 0) { GLint n = 0; glGetIntegerv(GL_NUM_PROGRAM_BINARY_FORMATS, &n); while (glGetError()) {} can = n > 0 && !getenv("NOPROGCACHE"); for (GLenum e : {GL_VENDOR, GL_RENDERER, GL_VERSION}) if (auto* c = (const char*)glGetString(e)) drv += c; } if (!can || cacheDir().empty()) return "";
    const std::string all = drv + text; char nm[40]; snprintf(nm, sizeof nm, "/%016llx.prog", (unsigned long long)hashBytes(14695981039346656037ull, std::vector<uint8_t>(all.begin(), all.end()))); return cacheDir() + nm;
#endif
}
static void putFile(const std::string& path, const std::vector<std::pair<const void*, size_t>>& parts) {      // under another name first, so that nobody reads half of it
    int one = 0; std::string t = path + "." + std::to_string(size_t(&one) ^ size_t(nowSeconds() * 1e6)); FILE* f = fopen(t.c_str(), "wb"); if (!f) return; bool ok = true; for (auto& p : parts) ok &= fwrite(p.first, 1, p.second, f) == p.second; ok &= fclose(f) == 0; std::error_code ec; if (ok) std::filesystem::rename(t, path, ec); else std::filesystem::remove(t, ec);
}
'''+s[i:]
old=s[s.index('    for (int k = 0; k < 2; k++) { std::string s = std::string(getenv("ES")'):s.index('GLuint b = glGetUniformBlockIndex(p.id, "Frame");')]
new='''    std::string text[2]; for (int k = 0; k < 2; k++) text[k] = std::string(getenv("ES") ? GLSL_ES : GLSL_HEADER) + def + ids + source("frame.glsl") + source(nm[k]); GLint ok = 0; const std::string keep = progFile(text[0] + text[1]);
#ifndef __EMSCRIPTEN__
    if (std::vector<uint8_t> z; !keep.empty() && readFile(keep, z) && z.size() > 4) { GLenum fmt; memcpy(&fmt, &z[0], 4); glProgramBinary(p.id, fmt, &z[4], GLsizei(z.size() - 4)); while (glGetError()) {} glGetProgramiv(p.id, GL_LINK_STATUS, &ok); if (!ok) { glDeleteProgram(p.id); p.id = glCreateProgram(); } }
#endif
    if (!ok) {
        for (int k = 0; k < 2; k++) { GLuint sh = glCreateShader(k ? GL_FRAGMENT_SHADER : GL_VERTEX_SHADER); const char* c = text[k].c_str(); glShaderSource(sh, 1, &c, nullptr); glCompileShader(sh); GLint good = 0; glGetShaderiv(sh, GL_COMPILE_STATUS, &good); if (!good) { char log[4096]; glGetShaderInfoLog(sh, sizeof log, nullptr, log); fprintf(stderr, "%s [%s]:\\n%.1800s\\n", nm[k], def.c_str(), log); } glAttachShader(p.id, sh); glDeleteShader(sh); }
#ifndef __EMSCRIPTEN__
        if (!keep.empty()) glProgramParameteri(p.id, GL_PROGRAM_BINARY_RETRIEVABLE_HINT, 1);
#endif
        glLinkProgram(p.id); glGetProgramiv(p.id, GL_LINK_STATUS, &ok); if (!ok) { char log[2048]; glGetProgramInfoLog(p.id, sizeof log, nullptr, log); fprintf(stderr, "link %s+%s: %s\\n", vs, fs, log); }
#ifndef __EMSCRIPTEN__
        else if (!keep.empty()) { GLint n = 0; glGetProgramiv(p.id, GL_PROGRAM_BINARY_LENGTH, &n); if (n > 0) { std::vector<uint8_t> z(size_t(n) + 4); GLenum fmt = 0; GLsizei got = 0; glGetProgramBinary(p.id, n, &got, &fmt, &z[4]); memcpy(&z[0], &fmt, 4); if (!glGetError() && got > 0) putFile(keep, {{z.data(), size_t(got) + 4}}); } while (glGetError()) {} }
#endif
    }
    '''
s=s.replace(old,new,1)
a=s.index('        if (!cache.empty() && w == size) {'); b=s.index('\n',a)
s=s[:a]+'        if (!cache.empty() && w == size) { std::vector<std::pair<const void*, size_t>> parts; for (auto& l : out[k]) parts.push_back({l.data(), l.size()}); putFile(cache, parts); }'+s[b:]
open(p,'w').write(s)
