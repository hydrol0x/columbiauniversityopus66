// Which variables that outlive their function does the building of the world change? Asked of the program's own memory and of its own list of names (Linux only). See kept.h for what the answer is good for.
#include "kept.h"
#include "core.h"
#if defined(__linux__) && defined(__GLIBC__)
#include <cstring>
#include <cxxabi.h>
#include <elf.h>
#include <link.h>
static std::vector<std::pair<const uint8_t*, size_t>> gPart; static std::vector<uint8_t> gCopy; static uintptr_t gBase = 0;
void staticsBefore() {
    gPart.clear(); dl_iterate_phdr([](dl_phdr_info* i, size_t, void*) { gBase = i->dlpi_addr; uintptr_t from = 0, to = 0; for (int k = 0; k < i->dlpi_phnum; k++) if (i->dlpi_phdr[k].p_type == PT_GNU_RELRO) from = gBase + i->dlpi_phdr[k].p_vaddr, to = from + i->dlpi_phdr[k].p_memsz; for (int k = 0; k < i->dlpi_phnum; k++) { auto& p = i->dlpi_phdr[k]; if (p.p_type != PT_LOAD || !(p.p_flags & PF_W)) continue; uintptr_t a = gBase + p.p_vaddr, b = a + p.p_memsz; if (from <= a && to > a) a = to; if (a < b) gPart.push_back({reinterpret_cast<const uint8_t*>(a), b - a}); } return 1; }, nullptr);
    size_t n = 0; for (auto& p : gPart) n += p.second; gCopy.resize(n); n = 0; for (auto& p : gPart) { memcpy(&gCopy[n], p.first, p.second); n += p.second; }
}
std::vector<Changed> staticsAfter() {
    std::vector<Changed> out; std::vector<uint8_t> f; if (gPart.empty() || !readFile("/proc/self/exe", f) || f.size() < sizeof(Elf64_Ehdr)) return out; const auto* H = reinterpret_cast<const Elf64_Ehdr*>(f.data()); const auto* S = reinterpret_cast<const Elf64_Shdr*>(&f[H->e_shoff]);
    for (int k = 0; k < H->e_shnum; k++) if (S[k].sh_type == SHT_SYMTAB) { const char* names = reinterpret_cast<const char*>(&f[S[S[k].sh_link].sh_offset]); const auto* y = reinterpret_cast<const Elf64_Sym*>(&f[S[k].sh_offset]); std::string file;
        for (size_t i = 0; i < S[k].sh_size / sizeof(Elf64_Sym); i++) { const int t = ELF64_ST_TYPE(y[i].st_info); if (t == STT_FILE) file = names + y[i].st_name; if (t != STT_OBJECT || !y[i].st_size) continue; const uint8_t* at = reinterpret_cast<const uint8_t*>(gBase + y[i].st_value); size_t from = 0; for (auto& p : gPart) { if (at >= p.first && at + y[i].st_size <= p.first + p.second) { if (memcmp(at, &gCopy[from + size_t(at - p.first)], y[i].st_size)) { int bad = 0; char* d = abi::__cxa_demangle(names + y[i].st_name, nullptr, nullptr, &bad); out.push_back({bad ? names + y[i].st_name : d, ELF64_ST_BIND(y[i].st_info) == STB_LOCAL ? file : "", at, y[i].st_size, y[i].st_value}); free(d); } break; } from += p.second; } } }
    return out;
}
#else
void staticsBefore() {} std::vector<Changed> staticsAfter() { return {}; }
#endif
