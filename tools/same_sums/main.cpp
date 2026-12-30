#include "same.h"
#include "moment.h"
#include "online.h"
#include "gesture.h"
#include "interact.h"
#include "hold.h"
#include "places.h"
#include "platform.h"
#include "scenes.h"
#include "person.h"
#include "player.h"
#include "drone.h"
#include "board.h"
#include "pogo.h"
#include "washer.h"
#include "sled.h"
#include "snowball.h"
#include "chalk.h"
#include "timetable.h"
#include <cstring>
void a_core(); void a_day(); void a_bvh(); void a_nav(); void a_person(); void a_occ(); void a_shut(); void a_lists(); void a_sun();
Moment momentShown() { return {}; }      // main.cpp is not part of this
extern "C" int same(const char* w) { static World none; const std::string s = w; setvbuf(stdout, nullptr, _IOFBF, 1 << 16); int r = 0;
#define A(N) if (s == #N) a_##N();
    A(core) A(day) A(bvh) A(nav) A(person) A(occ) A(shut) A(lists) A(sun)
#define T(N, F) if (s == N) r = F;
    T("t_online", onlineTest()) T("t_gesture", gesture::test()) T("t_use", use::test()) T("t_hold", hold::test()) T("t_platform", platformTest()) T("t_scenes", scenes::test()) T("t_pocket", pocketTest()) T("t_clothes", clothesTest()) T("t_move", moveTest(none)) T("t_drone", drone::test()) T("t_board", board::test()) T("t_pogo", pogo::test()) T("t_washer", washer::test()) T("t_sled", sled::test()) T("t_snowball", snowball::test()) T("t_chalk", chalk::test()) T("t_timetable", timetableTest())
    printf("= %d\n", r); fflush(stdout); return r; }
#ifndef __EMSCRIPTEN__
int main(int n, char** a) { return same(n > 1 ? a[1] : "core") & 0; }
#endif
