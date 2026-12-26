// A d3dcompiler_47.dll that writes down every call (D3DC_DIR: calls.txt and the texts) and hands it to the real one, renamed to d3dc_real.dll. D3DC_FLAGS: other flags for all of them, in hex; "none": nothing is compiled, only written down
#include <windows.h>
#include <d3dcommon.h>
#include <cstdio>
#include <atomic>
#include <cstdlib>
#include <cstring>
#include <string>
typedef HRESULT(WINAPI* Fn)(LPCVOID, SIZE_T, LPCSTR, const D3D_SHADER_MACRO*, ID3DInclude*, LPCSTR, LPCSTR, UINT, UINT, ID3DBlob**, ID3DBlob**);
typedef HRESULT(WINAPI* Dis)(LPCVOID, SIZE_T, UINT, LPCSTR, ID3DBlob**);
static HMODULE real() { static HMODULE m = LoadLibraryA("d3dc_real.dll"); return m; }
static std::atomic<int> nth{0};
static double now() { LARGE_INTEGER f, c; QueryPerformanceFrequency(&f); QueryPerformanceCounter(&c); return double(c.QuadPart) / double(f.QuadPart); }
extern "C" __declspec(dllexport) HRESULT WINAPI D3DCompile(LPCVOID s, SIZE_T n, LPCSTR name, const D3D_SHADER_MACRO* m, ID3DInclude* inc, LPCSTR entry, LPCSTR target, UINT f1, UINT f2, ID3DBlob** code, ID3DBlob** err) {
    static Fn fn = (Fn)GetProcAddress(real(), "D3DCompile"); const int k = nth++; char dir[512] = "", path[700]; GetEnvironmentVariableA("D3DC_DIR", dir, sizeof dir);
    char tag[256] = ""; GetEnvironmentVariableA("D3DC_TAG", tag, sizeof tag);
    if (dir[0]) { snprintf(path, sizeof path, "%s\\%04d.%s.hlsl", dir, k, target); if (FILE* f = fopen(path, "wb")) { fwrite(s, 1, n, f); fclose(f); } }
    char fo[32] = ""; GetEnvironmentVariableA("D3DC_FLAGS", fo, sizeof fo); if (!strcmp(fo, "none")) return E_FAIL; if (fo[0]) f1 = strtoul(fo, nullptr, 16); const double t0 = now(); ID3DBlob* e = nullptr; HRESULT hr = fn(s, n, name, m, inc, entry, target, f1, f2, code, &e); const double t = now() - t0;
    std::string msg = e ? std::string((const char*)e->GetBufferPointer(), e->GetBufferSize()) : ""; if (msg.size() > 300) msg.resize(300); for (char& c : msg) if (c == '\n' || c == '\r') c = ' ';
    int ins = 0; if (fo[0] && SUCCEEDED(hr) && code && *code) { static Dis d = (Dis)GetProcAddress(real(), "D3DDisassemble"); ID3DBlob* o = nullptr; d((*code)->GetBufferPointer(), (*code)->GetBufferSize(), 0, nullptr, &o); if (o) { std::string t((char*)o->GetBufferPointer(), o->GetBufferSize()); const size_t q = t.rfind("Approximately "); if (q != t.npos) ins = atoi(t.c_str() + q + 14); o->Release(); } }
    if (dir[0]) { static CRITICAL_SECTION cs; static bool on = (InitializeCriticalSection(&cs), true); (void)on; EnterCriticalSection(&cs); snprintf(path, sizeof path, "%s\\calls.txt", dir); if (FILE* f = fopen(path, "ab")) { fprintf(f, "%04d %s flags=%x size=%u %.2fs hr=%08lx code=%u thread=%lu %s | %d ins %s\n", k, target, f1, unsigned(n), t, (unsigned long)hr, SUCCEEDED(hr) && code && *code ? unsigned((*code)->GetBufferSize()) : 0, GetCurrentThreadId(), tag, ins, msg.c_str()); fclose(f); } LeaveCriticalSection(&cs); }
    if (err) *err = e; else if (e) e->Release(); return hr;
}
extern "C" __declspec(dllexport) HRESULT WINAPI D3DDisassemble(LPCVOID s, SIZE_T n, UINT f, LPCSTR c, ID3DBlob** o) { static Dis fn = (Dis)GetProcAddress(real(), "D3DDisassemble"); return fn(s, n, f, c, o); }
