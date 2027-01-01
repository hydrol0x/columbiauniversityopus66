// The way from the store to the page in fewer bytes, without losing one. The blocks of the world hold rows packed by meshoptimizer (Ark::row in cook.cpp): bytes side by side, as differences, and then bit by bit. The last of these hides from a second packer nearly all that it
// could still find. So the bundler undoes that last step (tight), brotli packs what comes out, and a helper of the page does it again (Loose): out comes the same file, bit for bit, and the engine knows nothing of all this. What cannot be undone so that the same bytes come back travels as
// it is; tools/web_bundle.py compares every file before it is used.
#pragma once
#include <cstddef>
#include <cstdint>
#include <vector>
std::vector<uint8_t> tight(const uint8_t* d, size_t n);      // a file as one stream for brotli
// The stream comes in pieces of any length, and the file goes on in pieces as well (give), so that it never lies here whole
struct Loose {
    uint32_t size = 0; size_t at = 0; bool good = true, done = false; void (*give)(void* who, const uint8_t* d, size_t n) = nullptr; void* who = nullptr;      // size: of the whole file, known before the first piece of it goes on; at: so much has gone
    void feed(const uint8_t* d, size_t n);
private:
    enum { HEAD, OP, LITERAL, ROW, PLANES } state = HEAD; uint8_t small[336] = {}; size_t have = 0, want = 8; uint32_t left = 0, n = 0, s = 0; std::vector<uint8_t> planes, rows; size_t got = 0; void turn(); void row(); void on(const uint8_t* d, size_t k);
};
size_t bitsAgain(uint8_t* to, size_t room, const uint8_t* planes, size_t n, size_t s, const uint8_t* first, const uint8_t* channels);      // planes of differences as meshoptimizer writes them; 0: no room
