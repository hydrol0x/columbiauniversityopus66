#include "campus.h"
#include "render.h"
#include <cstdio>
int main() { static World w; loadWorld(w); buildKit(w); loadModels(w); buildGround(w); footprints(w); runOwn(w, 0); static Occluder o; o.build(w); }
