#ifdef _WIN32
#undef APIENTRY
#include <windows.h>
#include <psapi.h>
#include "winfile.h"
#include <cstdio>
#include <cstdlib>
#include <cstring>
#ifndef UNW_FLAG_NHANDLER
#define UNW_FLAG_NHANDLER 0
#endif
namespace winfile {
const uint8_t* map(const char* path, size_t& length) {
    length = 0; const HANDLE f = CreateFileA(path, GENERIC_READ, FILE_SHARE_READ | FILE_SHARE_DELETE, nullptr, OPEN_EXISTING, FILE_FLAG_SEQUENTIAL_SCAN, nullptr); if (f == INVALID_HANDLE_VALUE) return nullptr;
    LARGE_INTEGER n; n.QuadPart = 0; const void* p = nullptr; if (GetFileSizeEx(f, &n) && n.QuadPart > 0) if (const HANDLE m = CreateFileMappingA(f, nullptr, PAGE_READONLY, 0, 0, nullptr)) { p = MapViewOfFile(m, FILE_MAP_READ, 0, 0, 0); CloseHandle(m); }
    CloseHandle(f); if (p) length = size_t(n.QuadPart); return static_cast<const uint8_t*>(p);
}
void unmap(const uint8_t* p) { if (p) UnmapViewOfFile(p); }
double freeBytes(const char* folder) { ULARGE_INTEGER n; return GetDiskFreeSpaceExA(folder, &n, nullptr, nullptr) ? double(n.QuadPart) : -1; }
std::string program() { char b[4096]; const DWORD n = GetModuleFileNameA(nullptr, b, sizeof b); return n && n < sizeof b ? std::string(b, n) : ""; }
bool runs(int pid) { const HANDLE h = OpenProcess(PROCESS_QUERY_LIMITED_INFORMATION, FALSE, DWORD(pid)); if (!h) return GetLastError() == ERROR_ACCESS_DENIED; DWORD code = 0; const bool on = GetExitCodeProcess(h, &code) && code == STILL_ACTIVE; CloseHandle(h); return on; }
void held(long& now, long& most) { PROCESS_MEMORY_COUNTERS c; c.cb = sizeof c; if (K32GetProcessMemoryInfo(GetCurrentProcess(), &c, sizeof c)) now = long(c.PagefileUsage >> 20), most = long(c.PeakPagefileUsage >> 20); }
void memory(long& all, long& free, long& may) { MEMORYSTATUSEX m; m.dwLength = sizeof m; if (GlobalMemoryStatusEx(&m)) all = long(m.ullTotalPhys >> 20), free = long(m.ullAvailPhys >> 20), may = long(m.ullAvailPageFile >> 20); }
void quietConsole() { const HANDLE h = GetStdHandle(STD_INPUT_HANDLE); DWORD m = 0; if (h && h != INVALID_HANDLE_VALUE && GetConsoleMode(h, &m)) SetConsoleMode(h, (m & ~DWORD(0x40)) | 0x80); }
// names.txt beside the program: "address name" of every function in the order of their addresses, made with it (windows-vr.yml)
static std::string named(unsigned long long at) { std::string best; if (FILE* f = fopen("names.txt", "r")) { char b[400]; while (fgets(b, sizeof b, f)) { char* e = nullptr; unsigned long long a = strtoull(b, &e, 16); if (a >= 0x140000000ull) a -= 0x140000000ull; if (a > at) break; while (*e == ' ') e++; best = e; } fclose(f); } while (!best.empty() && best.back() < ' ') best.pop_back(); return best.substr(0, best.find('(')).substr(0, 60); }
static HANDLE gWatched = nullptr;
void watched() { DuplicateHandle(GetCurrentProcess(), GetCurrentThread(), GetCurrentProcess(), &gWatched, 0, FALSE, DUPLICATE_SAME_ACCESS); }
#ifdef __x86_64__
static std::string places(const DWORD64* at, int n) {
    std::string s, last; int own = 0;
    for (int k = 0; k < n; k++) { HMODULE m = nullptr; char b[MAX_PATH] = "?"; if (GetModuleHandleExA(GET_MODULE_HANDLE_EX_FLAG_FROM_ADDRESS | GET_MODULE_HANDLE_EX_FLAG_UNCHANGED_REFCOUNT, reinterpret_cast<const char*>(at[k]), &m) && m) GetModuleFileNameA(m, b, sizeof b); std::string name = b; name = name.substr(name.find_last_of("\\/") + 1); const bool mine = m && m == GetModuleHandleA(nullptr); if (mine) { if (own++ > 9) break; char q[40]; const auto a = (unsigned long long)(at[k] - reinterpret_cast<DWORD64>(m)); snprintf(q, sizeof q, "%llx", a); const std::string say = named(a); s += (s.empty() ? "" : " < ") + (say.empty() ? "morningside " + std::string(q) : say); last = "own"; } else if (name != last) { s += (s.empty() ? "" : " < ") + name; last = name; } }
    return s;
}
static void (*gTell)(const char*, const char*) = nullptr;
static LONG WINAPI died(EXCEPTION_POINTERS* e) {
    static LONG once = 0; if (InterlockedExchange(&once, 1) || !gTell || !e) return EXCEPTION_CONTINUE_SEARCH; char how[80]; snprintf(how, sizeof how, "%08lx at address %llx", e->ExceptionRecord->ExceptionCode, (unsigned long long)(e->ExceptionRecord->NumberParameters > 1 ? e->ExceptionRecord->ExceptionInformation[1] : 0));
    static CONTEXT c; c = *e->ContextRecord; static DWORD64 at[48]; int n = 0; while (n < 48 && c.Rip) { at[n++] = c.Rip; DWORD64 base = 0; PRUNTIME_FUNCTION f = RtlLookupFunctionEntry(c.Rip, &base, nullptr); if (!f) { if (n > 1) break; DWORD64 up = 0; SIZE_T got = 0; if (!ReadProcessMemory(GetCurrentProcess(), reinterpret_cast<const void*>(c.Rsp), &up, sizeof up, &got)) break; c.Rip = up; c.Rsp += 8; continue; } void* data = nullptr; DWORD64 frame = 0; RtlVirtualUnwind(UNW_FLAG_NHANDLER, base, c.Rip, f, &c, &data, &frame, nullptr); }
    gTell(how, places(at, n).c_str()); return EXCEPTION_CONTINUE_SEARCH;
}
void fallen(void (*tell)(const char*, const char*)) { gTell = tell; SetUnhandledExceptionFilter(died); }
#else
void fallen(void (*)(const char*, const char*)) {}
#endif
std::string where() {
#ifdef __x86_64__
    if (!gWatched) return ""; static CONTEXT c; DWORD64 at[48]; int n = 0; memset(&c, 0, sizeof c); c.ContextFlags = CONTEXT_FULL; if (SuspendThread(gWatched) == DWORD(-1)) return "";
    // while it stands still nothing may be asked for that it could be holding: no memory, no files
    if (GetThreadContext(gWatched, &c)) while (n < 48 && c.Rip) {
        at[n++] = c.Rip; DWORD64 base = 0; PRUNTIME_FUNCTION f = RtlLookupFunctionEntry(c.Rip, &base, nullptr); if (!f) { if (n > 1) break; DWORD64 up = 0; SIZE_T got = 0; if (!ReadProcessMemory(GetCurrentProcess(), reinterpret_cast<const void*>(c.Rsp), &up, sizeof up, &got)) break; c.Rip = up; c.Rsp += 8; continue; }
        void* data = nullptr; DWORD64 frame = 0; RtlVirtualUnwind(UNW_FLAG_NHANDLER, base, c.Rip, f, &c, &data, &frame, nullptr); }
    ResumeThread(gWatched); return places(at, n);
#else
    return "";
#endif
}
bool put(const char* from, const char* to) { return MoveFileExA(from, to, MOVEFILE_REPLACE_EXISTING) != 0; }
}
#endif
