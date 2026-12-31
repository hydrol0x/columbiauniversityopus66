// The rim of a headset's picture drawn with fewer sums: the lenses blur it, and it is most of the picture. On cards that can (GL_NV_shading_rate_image: GeForce RTX and GTX 16) one sum serves two or four pixels there; depth and edges of things stay as fine as ever.
#pragma once
#include <string>
struct EyeView;
namespace rim {
bool can();                       // does the card know how, and did it take what we asked for
void set(int how); int now();     // 0 fine everywhere, 1 the outer half coarser, 2 more of it
void on(const EyeView& e, int eye, int w, int h);      // what is drawn from here into a picture of w x h is drawn so
void off();                       // and from here not: smaller pictures and those that are put together from many
std::string about();              // a line for the log
}
