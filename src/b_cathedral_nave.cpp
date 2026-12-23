#include "cathedral.h"
static void build(World& w) { Building* b = hero(w, 1082706); if (!b) return; b->hero = true; cath::west(w); }
static Own reg({1082706}, build);
