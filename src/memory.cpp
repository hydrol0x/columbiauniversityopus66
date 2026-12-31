// What the program holds in memory, and the marks that the start leaves behind (rss() in render.cpp): the speed test prints both.
#include "meter.h"
#include <cstdio>
#include <cstring>
#ifdef __APPLE__
#include <mach/mach.h>
#include <sys/resource.h>
#endif
#ifdef _WIN32
#include "winfile.h"
#endif
const char* volatile gPassNow = ""; std::vector<Mark> gMarks; void (*gMarkTold)(const char*) = nullptr; void (*gPassTold)(const char*) = nullptr; const double gBegun = nowSeconds(); double gCost[24] = {};
long heldMB(long* most) {
    long now = 0, top = 0;
#if defined(__APPLE__)
    task_vm_info_data_t i; mach_msg_type_number_t n = TASK_VM_INFO_COUNT; if (task_info(mach_task_self(), TASK_VM_INFO, task_info_t(&i), &n) == KERN_SUCCESS) now = long(i.phys_footprint >> 20);      // what the activity monitor shows, the GPU's share included
    rusage u; if (!getrusage(RUSAGE_SELF, &u)) top = long(u.ru_maxrss >> 20);
#elif defined(__linux__)
    if (FILE* f = fopen("/proc/self/status", "r")) { char l[256]; while (fgets(l, sizeof l, f)) { sscanf(l, "VmRSS: %ld", &now); sscanf(l, "VmHWM: %ld", &top); } fclose(f); } now >>= 10; top >>= 10;
#elif defined(_WIN32)
    winfile::held(now, top);
#endif
    if (most) *most = top > now ? top : now; return now;
}
