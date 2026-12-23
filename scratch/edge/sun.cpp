#include "world.h"
#include "moment.h"
#include <cstdio>
int main() { struct Q { const char* n; float d, h; }; for (Q q : {Q{"25 Sep 18:56", 268, 18 + 56 / 60.f}, Q{"5 Oct 17:45", 278, 17.75f}, Q{"17 Nov 12:07", 321, 12 + 7 / 60.f}, Q{"3 Nov 16:40", 307, 16 + 40 / 60.f}, Q{"13 Mar 07:03", 72, 7.05f}, Q{"27 Dec 15:15", 361, 15.25f}, Q{"21 Jun 13:00", 172, 13}, Q{"30 Mar 19:08", 89, 19 + 8 / 60.f}}) { Moment m; m.day = q.d; m.hour = q.h; vec3 s = sunAt(m); float az = std::atan2(s.x, s.y) * 57.2958f + 28.85f; if (az < 0) az += 360; vec4 y = yearAt(q.d); printf("%-14s elevation %6.2f  azimuth %6.1f   leaf %.2f autumn %.2f bloom %.2f\n", q.n, std::asin(s.z) * 57.2958f, az, y.y, y.z, y.w); } }
