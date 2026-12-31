#ifdef _WIN32
#undef APIENTRY
#include <windows.h>
#include <psapi.h>
#include "winfile.h"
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
bool put(const char* from, const char* to) { return MoveFileExA(from, to, MOVEFILE_REPLACE_EXISTING) != 0; }
}
#endif
