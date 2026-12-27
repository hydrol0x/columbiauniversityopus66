#pragma once
#include <cstddef>
#include <cstdint>
#include <cstring>
// Unpacks a zlib stream a piece at a time, so that no picture waits for ten megabytes. What goes in lies there whole, and what comes out has a size that is known beforehand. The same result as stbi_zlib_decode_buffer, which knows only all at once.
struct Inflate {
    const uint8_t* in = nullptr; size_t n = 0, ip = 0; uint8_t* out = nullptr; size_t m = 0, op = 0; bool bad = false;
    void begin(const uint8_t* i, size_t ni, uint8_t* o, size_t no) { *this = Inflate(); in = i; n = ni; out = o; m = no; if (n < 2 || (in[0] & 15) != 8 || (in[0] * 256 + in[1]) % 31 || (in[1] & 32)) bad = true; ip = 2; }
    // so many bytes more, or a few hundred beyond that; true: there is more to do
    bool step(size_t bytes) {
        const size_t stop = bytes < m - op ? op + bytes : m; bool room = true;      // one turn even when everything is out: the end of the stream has to be read
        while (!bad && kind != END && (op < stop || room)) {
            if (op >= stop) room = false;
            if (kind == HEAD) { if (last) { kind = END; break; } last = get(1); const int t = int(get(2)); room = true; if (t == 0) { bits >>= have & 7; have &= ~7; left = get(16); if ((left ^ 0xffff) != get(16)) bad = true; kind = PLAIN; } else if (t == 1) fixed(), kind = CODES; else if (t == 2) { if (!codes()) bad = true; kind = CODES; } else bad = true; }
            else if (kind == PLAIN) { size_t c = left; while (have >= 8 && c && op < m) out[op++] = uint8_t(bits), bits >>= 8, have -= 8, c--, left--; if (c > stop + 300 - op) c = stop + 300 - op; if (c > n - ip || c > m - op) { bad = true; break; } memcpy(out + op, in + ip, c); ip += c; op += c; left -= uint32_t(c); if (!left) kind = HEAD, room = true; }
            else for (;;) {
                fill(); int s = sym(lit); if (s < 256) { if (s < 0 || op >= m) { bad = true; break; } out[op++] = uint8_t(s); if (op >= stop && op < m) break; continue; } if (s == 256) { kind = HEAD; room = true; break; }
                static const uint16_t L[29] = {3, 4, 5, 6, 7, 8, 9, 10, 11, 13, 15, 17, 19, 23, 27, 31, 35, 43, 51, 59, 67, 83, 99, 115, 131, 163, 195, 227, 258}, D[30] = {1, 2, 3, 4, 5, 7, 9, 13, 17, 25, 33, 49, 65, 97, 129, 193, 257, 385, 513, 769, 1025, 1537, 2049, 3073, 4097, 6145, 8193, 12289, 16385, 24577}; static const uint8_t LX[29] = {0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 1, 1, 2, 2, 2, 2, 3, 3, 3, 3, 4, 4, 4, 4, 5, 5, 5, 5, 0}, DX[30] = {0, 0, 0, 0, 1, 1, 2, 2, 3, 3, 4, 4, 5, 5, 6, 6, 7, 7, 8, 8, 9, 9, 10, 10, 11, 11, 12, 12, 13, 13};
                if (s > 285) { bad = true; break; } size_t c = L[s - 257] + take(LX[s - 257]); s = sym(dst); if (s < 0 || s > 29) { bad = true; break; } const size_t d = D[s] + take(DX[s]); if (d > op || c > m - op) { bad = true; break; }
                uint8_t* o = out + op; const uint8_t* q = o - d; op += c; if (d >= c) memcpy(o, q, c); else while (c--) *o++ = *q++; if (op >= stop && op < m) break;
            } }
        return !bad && kind != END; }
    bool whole() const { return !bad && kind == END && op == m; }
private:
    enum { HEAD, PLAIN, CODES, END } kind = HEAD; uint32_t last = 0, left = 0; uint64_t bits = 0; int have = 0; struct Tree { uint16_t quick[1024], first[17], at[17], many[17], sym[288]; } lit, dst;      // quick: length << 9 | symbol for all codes of up to ten bits
    void fill() { while (have <= 56 && ip < n) bits |= uint64_t(in[ip++]) << have, have += 8; }
    uint32_t take(int k) { const uint32_t v = uint32_t(bits & ((uint64_t(1) << k) - 1)); bits >>= k; have -= k; if (have < 0) bad = true, have = 0; return v; }
    uint32_t get(int k) { fill(); return take(k); }
    int sym(const Tree& t) { const uint16_t q = t.quick[bits & 1023]; if (q) { const int l = q >> 9; bits >>= l; have -= l; if (have < 0) { have = 0; return -1; } return q & 511; } uint32_t c = 0; for (int l = 1; l < 16; l++) { c = c << 1 | uint32_t(bits >> (l - 1) & 1); if (c - t.first[l] < t.many[l] && c >= t.first[l]) { bits >>= l; have -= l; if (have < 0) { have = 0; return -1; } return t.sym[t.at[l] + c - t.first[l]]; } } return -1; }
    static bool make(Tree& t, const uint8_t* len, int k) {
        memset(&t, 0, sizeof t); for (int i = 0; i < k; i++) t.many[len[i]]++; t.many[0] = 0; uint32_t c = 0, a = 0; uint32_t next[17] = {}; for (int l = 1; l < 16; l++) { c = (c + t.many[l - 1]) << 1; t.first[l] = uint16_t(c); next[l] = c; t.at[l] = uint16_t(a); a += t.many[l]; if (c + t.many[l] > (1u << l)) return false; }
        for (int i = 0; i < k; i++) if (const int l = len[i]) { const uint32_t v = next[l]++; t.sym[t.at[l] + v - t.first[l]] = uint16_t(i); if (l <= 10) { uint32_t r = 0; for (int b = 0; b < l; b++) r |= (v >> b & 1) << (l - 1 - b); for (; r < 1024; r += 1u << l) t.quick[r] = uint16_t(l << 9 | i); } }
        return true; }
    void fixed() { uint8_t l[288]; for (int i = 0; i < 288; i++) l[i] = i < 144 ? 8 : i < 256 ? 9 : i < 280 ? 7 : 8; make(lit, l, 288); for (int i = 0; i < 32; i++) l[i] = 5; make(dst, l, 32); }
    bool codes() {
        static const uint8_t O[19] = {16, 17, 18, 0, 8, 7, 9, 6, 10, 5, 11, 4, 12, 3, 13, 2, 14, 1, 15}; const int nl = int(get(5)) + 257, nd = int(get(5)) + 1, nc = int(get(4)) + 4; uint8_t l[320 + 140] = {}; for (int i = 0; i < nc; i++) l[O[i]] = uint8_t(get(3)); if (nl > 286 || !make(lit, l, 19)) return false; memset(l, 0, sizeof l);
        for (int i = 0; i < nl + nd;) { fill(); const int s = sym(lit); if (s < 0 || s > 18) return false; if (s < 16) { l[i++] = uint8_t(s); continue; } if (s == 16 && !i) return false; const uint8_t v = s == 16 ? l[i - 1] : 0; int c = s == 16 ? 3 + int(get(2)) : s == 17 ? 3 + int(get(3)) : 11 + int(get(7)); if (i + c > nl + nd) return false; while (c--) l[i++] = v; }
        return !bad && make(lit, l, nl) && make(dst, l + nl, nd); }
};
