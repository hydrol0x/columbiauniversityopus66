// tools/web_bundle.py calls this with a file of the world on stdin: out comes its stream for brotli (src/tight.h), once it is proved that the page will get the same bytes again. Ends with 1 if not: then the file travels as before.
//   c++ -std=c++17 -O3 -Isrc src/tight.cpp tools/tight.cpp -o build-web/tight
#include "tight.h"
#include <cstdio>
int main() {
    std::vector<uint8_t> d, o; uint8_t b[1 << 16]; for (size_t n; (n = fread(b, 1, sizeof b, stdin)) > 0;) d.insert(d.end(), b, b + n); if (d.empty()) return 1;
    const std::vector<uint8_t> s = tight(d.data(), d.size()); Loose l; l.who = &o; l.give = [](void* w, const uint8_t* p, size_t n) { auto& v = *(std::vector<uint8_t>*)w; v.insert(v.end(), p, p + n); }; for (size_t k = 0; k < s.size(); k += 65521) l.feed(&s[k], s.size() - k < 65521 ? s.size() - k : 65521);
    if (!l.good || !l.done || o != d) { fprintf(stderr, "tight: not the same bytes again\n"); return 1; } return fwrite(s.data(), 1, s.size(), stdout) == s.size() && !fflush(stdout) ? 0 : 1;
}
