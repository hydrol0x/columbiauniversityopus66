// When the program dies, it says where: signal, thread and calls go to the terminal and to crash.txt in this folder, so that they can be sent on. (Before, a crash left nothing.) On Linux the calls are offsets for addr2line: exporting the names would export gl.h's pointers too, and a library between us and the driver would take them for functions.
#include "crash.h"
#include <cstdlib>      // first: it says whether this is glibc
#if defined(__unix__) || defined(__APPLE__)
#if defined(__EMSCRIPTEN__) || (defined(__linux__) && !defined(__GLIBC__))
void crashReports() {}
#else
#include <csignal>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <execinfo.h>
#include <exception>
#include <fcntl.h>
#include <initializer_list>
#include <unistd.h>
static void put(int fd, const char* s) { if (write(fd, s, strlen(s)) < 0) {} }
static char why[256];      // what an exception that nobody caught had to say
static void uncaught() {      // also of a helper thread
    if (std::exception_ptr e = std::current_exception()) { try { std::rethrow_exception(e); } catch (const std::exception& x) { snprintf(why, sizeof why, "nobody caught: %s\n", x.what()); } catch (...) { snprintf(why, sizeof why, "nobody caught an exception of an unknown kind\n"); } } abort();
}
static void died(int sig, siginfo_t* si, void*) {      // only calls that are allowed in a signal handler, but for backtrace(), which crashReports() has loaded beforehand
    static volatile sig_atomic_t once = 0; if (once) { signal(sig, SIG_DFL); raise(sig); return; } once = 1; void* at[64]; const int n = backtrace(at, 64); char a[24] = "0x"; { unsigned long v = (unsigned long)(si ? si->si_addr : nullptr); int k = 2; for (int s = int(sizeof v) * 8 - 4; s >= 0; s -= 4) a[k++] = "0123456789abcdef"[v >> s & 15]; a[k] = 0; }
    const int f = open("crash.txt", O_WRONLY | O_CREAT | O_TRUNC, 0644); for (int fd : {2, f}) { if (fd < 0) continue; put(fd, "\nColumbia University has crashed: "); put(fd, sig == SIGSEGV ? "SIGSEGV" : sig == SIGBUS ? "SIGBUS" : sig == SIGILL ? "SIGILL" : sig == SIGFPE ? "SIGFPE" : "SIGABRT"); put(fd, " at "); put(fd, a); put(fd, ", built " __DATE__ " " __TIME__ "\n"); put(fd, why); backtrace_symbols_fd(at, n, fd); }
    if (f >= 0) { close(f); put(2, "This is also in crash.txt in this folder: please send it.\n"); } signal(sig, SIG_DFL); raise(sig);
}
void crashReports() {
    std::set_terminate(uncaught); void* warm[4]; if (backtrace(warm, 4) < 0) return; static char stack[65536]; stack_t st{}; st.ss_sp = stack; st.ss_size = sizeof stack; sigaltstack(&st, nullptr);      // a stack of its own: the first thread's may be what ran out
    struct sigaction sa{}; sa.sa_sigaction = died; sa.sa_flags = SA_SIGINFO | SA_ONSTACK; sigemptyset(&sa.sa_mask); for (int s : {SIGSEGV, SIGBUS, SIGILL, SIGFPE, SIGABRT}) sigaction(s, &sa, nullptr);
}
#endif
#else
void crashReports() {}
#endif
