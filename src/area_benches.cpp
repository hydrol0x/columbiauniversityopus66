// Every bench on the campus, one table. The models come from tools/blender/benches.py (slabs, scrolls, straps and lettering measured from the 4K films);
// the places are fits of each model's box to the films through the solved cameras, the tour of December 2021 first. Yaw in degrees: 0 faces south, 90 east.
// The park and street benches stand where their own files put them (area_broadway.cpp, area_riverside.cpp, props.cpp).
#include "campus.h"
namespace {
struct Bench { const char* n; float x, y, yaw, z = -1; };      // z: only where the paving the bench stands on is modelled apart from the ground
const Bench B[] = {
    // Low: the exedra of the class of 1886 and the Goetze bench, both with their circle's centre as origin (seconds 316, 472, 1012)
    {"exedra_bench", 38.1f, 0, 90}, {"goetze_bench", -37.5f, .1f, -90},
    // by the great steps (276), before the hedges north of Low (376, 392 to 400), the walk by Buell (290, 296)
    {"cu_bench", 19.4f, -42.3f, 0}, {"cu_bench", -19.65f, -42.3f, 0}, {"cu_bench", 24.6f, -21.8f, -46}, {"cu_bench", 10.6f, 36.95f, 180}, {"cu_bench", -19.9f, 37.0f, 180}, {"cu_bench", 14.55f, 47.95f, -90}, {"cu_bench", 14.55f, 55.1f, -90}, {"cu_bench", -14.55f, 47.95f, 90}, {"cu_bench", -14.55f, 55.1f, 90}, {"cu_bench", 26.95f, 47.95f, -90}, {"cu_bench", 26.95f, 55.1f, -90}, {"cu_bench", -26.95f, 47.95f, 90}, {"cu_bench", -26.95f, 55.1f, 90},
    // Havemeyer's walk and the court of the Lion (436)
    {"cu_bench", -40.85f, 71.5f, -90}, {"cu_bench", -54.6f, 94.6f, 90}, {"cu_bench", -54.4f, 60.95f, 90}, {"cu_bench", -51.5f, 57.9f, 180}, {"cu_bench", -47.0f, 57.95f, 180}, {"cu_bench", -68.2f, 62.8f, 180}, {"cu_strap_bench", -54.8f, 82.3f, 90}, {"cu_strap_bench", -42.85f, 90.1f, -90}, {"cu_strap_bench", -42.85f, 93.6f, -90},
    // beside Earl Hall's steps (February film 386 to 394)
    {"cu_bench", -60.3f, 9.3f, 90}, 
    // the walk to Mathematics and the pair before its door (drone2 284, 302; photographs of 2026)
    {"cu_bench", -88.1f, 22.1f, 90}, {"cu_bench", -88.1f, 31.55f, 90}, {"cu_bench", -92.35f, 43.75f, 180}, {"cu_bench", -92.35f, 37.35f, 0},
    // before its west door and north-west corner (drone2 202)
    {"cu_bench", -100.75f, 4.1f, -90}, {"cu_bench", -100.75f, -3.3f, -90}, {"cu_bench", -98.4f, 8.6f, 180},
    // engineering terrace and Schapiro (566 to 704)
    {"cu_strap_bench", 43.4f, 145.75f, 0}, {"cu_strap_bench", 35.2f, 143.5f, 0}, {"cu_strap_bench", 43.15f, 159.8f, 180},
    // court behind the chapel (804, 844 to 872)
    {"cu_bench", 79.95f, 22.7f, 0}, {"cu_bench", 92.7f, 22.7f, 0}, {"cu_bench", 79.9f, 58.1f, 0}, {"cu_bench", 92.65f, 58.1f, 0}, {"cu_strap_long", 84.3f, 32.25f, 180, 46.85f}, {"cu_strap_long", 88.4f, 32.25f, 180, 46.85f}, {"cu_strap_long", 84.1f, 48.35f, 0, 46.85f}, {"cu_strap_long", 88.2f, 48.35f, 0, 46.85f},
    // Philosophy's walk (938), the lawns before Kent (kid 1724 to 1780) and the long three-legged slabs by the lawns of the lower plaza (1256, 1272)
    {"cu_bench", 96.5f, -20.35f, 90}, {"cu_bench", 96.5f, -26.6f, 90}, {"cu_bench", 96.45f, -32.95f, 90}, {"cu_bench", 84.8f, -51.9f, 90}, {"cu_bench", 88.4f, -51.8f, -90}, {"cu_bench", 91.05f, -46.8f, 180}, {"cu_bench3", -32.45f, -59.75f, 0}, {"cu_bench3", 31.6f, -59.4f, 0}, {"cu_bench3", 27.9f, -81.4f, 0},
    // Revson Plaza (1164)
    {"cu_slab_bench", 143.9f, -58.9f, 90}, {"cu_slab_bench", 143.9f, -54.2f, 90}, {"cu_slab_bench", 143.9f, -49.0f, 90}, {"cu_slab_bench", 143.9f, -43.9f, 90}, {"cu_slab_bench", 143.9f, -39.0f, 90}, {"cu_slab_bench", 143.9f, -34.0f, 90}, {"cu_slab_bench", 143.9f, -29.2f, 90}, {"cu_slab_bench", 143.9f, -24.3f, 90},
    // College Walk and the plaza's edges (100, 166, 1288, 1316)
    {"cu_bench", 47.0f, -97.9f, -90}, {"cu_bench", 47.0f, -111.3f, -90}, {"cu_bench", -48.6f, -97.6f, 90}, {"cu_bench", -27.4f, -119.95f, 180}, {"cu_bench", -37.3f, -120.1f, 180}, {"cu_bench", 36.8f, -120.1f, 180}, {"cu_bench", 25.1f, -120.1f, 180},
    {"cu_bench", -22.95f, -126.9f, 0}, {"cu_bench", -14.9f, -126.8f, 0}, {"cu_bench", 12.9f, -126.9f, 0}, {"cu_bench", 21.05f, -127.0f, 0}, {"cu_bench", 27.6f, -127.0f, 0},
    // the middle walks of the south lawns
    {"cu_bench", -9.85f, -136.5f, 90}, {"cu_bench", 9.0f, -136.6f, -90}, {"cu_bench", -9.85f, -152.0f, 90}, {"cu_bench", 9.0f, -152.0f, -90}, {"cu_bench", -9.85f, -167.4f, 90}, {"cu_bench", 8.95f, -167.3f, -90}, {"cu_bench", -9.8f, -182.65f, 90}, {"cu_bench", 9.0f, -182.6f, -90},
    // Journalism and Furnald (1884 to 1912)
    {"cu_bench", -43.1f, -139.1f, 90}, {"cu_bench", -59.9f, -145.5f, 0}, {"cu_bench", -64.6f, -145.5f, 0}, {"cu_bench", -69.8f, -145.5f, 0}, {"cu_bench", -77.0f, -153.7f, 90}, {"cu_bench", -77.0f, -157.7f, 90}, {"cu_bench", -77.0f, -162.4f, 90}, {"cu_bench", -77.0f, -167.1f, 90}, {"cu_bench", -77.0f, -171.9f, 90}, {"cu_bench", -77.0f, -176.1f, 90}, {"cu_bench", -77.0f, -180.7f, 90}, {"cu_bench", -96.25f, -170.4f, 90}, {"cu_bench", -95.5f, -151.2f, 90}, {"cu_bench", -95.5f, -155.05f, 90},
    // Hamilton, Hartley and John Jay (1356 to 1376, 1396, 1588)
    {"cu_bench", 66.45f, -137.85f, 0}, {"cu_bench", 76.6f, -144.7f, 0}, {"cu_bench", 96.3f, -144.6f, 0}, {"cu_bench", 59.9f, -228.8f, 0}, {"cu_bench", 62.6f, -228.8f, 0}, {"cu_bench", 65.9f, -228.95f, 0}, {"cu_bench", 71.4f, -229.0f, 0},
    {"cu_bench", 80.75f, -163.3f, 90}, {"cu_bench", 81.55f, -173.0f, 90}, {"cu_bench", 90.3f, -163.9f, 90}, {"cu_bench", 90.2f, -173.65f, 90}, {"cu_bench", 82.7f, -220.3f, 90}, {"cu_bench", 80.95f, -208.5f, 90}, {"cu_bench", 90.35f, -218.9f, 90}, {"cu_bench", 90.4f, -208.9f, 90},
    // the two long seats that face the Van Amringe memorial (1514), the seat along Wallach's area, the polished slabs against Butler (1764)
    {"cu_pew_n", 85.9f, -183.0f, 0}, {"cu_pew_s", 85.75f, -198.9f, 180}, {"cu_wall_seat", 97.3f, -211.5f, -90}, {"cu_butler_bench", -4.1f, -209.65f, 180, 41.18f}, {"cu_butler_bench", 3.35f, -209.65f, 180, 41.18f},
};
void build(World& w) {
    for (const Bench& b : B) { if (w.proto(b.n) < 0) continue; w.put(b.n, {b.x, b.y, b.z > 0 ? b.z : w.groundZ(b.x, b.y)}, b.yaw * PI / 180); }
}
Own reg({}, build, 1);
}
