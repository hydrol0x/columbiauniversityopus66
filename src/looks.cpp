#include "looks.h"
#include "core.h"
#include "switches.h"
#include <cstdlib>
#include <sstream>
static int gLooks = -1;
bool setLooks(const std::string& names) {
    static const char* N[] = {"shade", "kept", "eye", "people"}; int v = 0; std::istringstream in(names); for (std::string w; std::getline(in, w, ',');) { if (w == "all") v = LOOK_ALL; else if (w == "none") v = 0; else { int k = 0; while (k < 4 && w != N[k]) k++; if (k > 3) return false; v |= 1 << k; } }
    gLooks = v; setSwitch("kept", v & LOOK_KEPT); return true;
}
int looks() {
    if (gLooks < 0) {
#ifdef __EMSCRIPTEN__
        setLooks("all");
#else
        const char* e = getenv("LOOKS"); if (!e || !setLooks(e)) setLooks(getenv("ES") ? "all" : "none");      // ES: as the browser draws
#endif
    }
    return gLooks;
}
std::string lookDefs() { const int v = looks(); auto one = [&](const char* n, int b) { return std::string("#define ") + n + (v & b ? " 1\n" : " 0\n"); }; return one("LOOK_SHADE", LOOK_SHADE) + one("LOOK_EYE", LOOK_EYE) + one("LOOK_PEOPLE", LOOK_PEOPLE); }
