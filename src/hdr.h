// Light above paper white, on screens that have it (docs/HDR.md). Off until asked for; whatever goes wrong, the ordinary picture stays.
#pragma once
#include <string>
#include <vector>
struct GLFWwindow;
// for keys and panels
void hdrAsk(bool on); bool hdrAsked();                  // the switch
bool hdrShown();                                        // is the picture on the screen brighter than paper white in places right now?
float hdrPeak();                                        // the brightest light the picture may use at the moment, 1 = paper white
void hdrSetLimit(float most); float hdrLimit();         // the owner's own ceiling, 1.5 to 8 times paper white (default 6)
std::string hdrStatus();                                // one line for people
bool hdrNews(std::string& line);                        // true once after the switch was used and the outcome is known
// around a frame
unsigned hdrBegin(GLFWwindow* w, int W, int H, float dt); // the framebuffer that the frame and all that lies over it are drawn into: 0, the window, unless HDR is on
void hdrShow(GLFWwindow* w);                            // instead of glfwSwapBuffers
int hdrInfo();                                          // morningside --hdr-info
// the curve
struct HdrKnee { float at, light, steep, peak, lift; };
HdrKnee hdrKnee(float slope, float half, float shoulder, float peak, float lift);
struct Renderer; struct Camera; void hdrTest(Renderer& r, const Camera& cam, const std::string& out);      // HDRSHOT=1.5,3,6 with --shots: the same frame for screens with that much room, as .hdr (light, 1 = paper white) and as a map of false colours, compared with the ordinary one
// what the system has to do (hdr_mac.mm; elsewhere a stub at the foot of hdr.cpp)
struct HdrScreen { std::string name, space, why = "this screen shows nothing brighter than paper white at the moment"; double now = 1, most = 1, reference = 0; };      // times paper white: at present, with luck, and without the screen's own adjusting
namespace hdrsys {
HdrScreen screen(GLFWwindow* w);
bool open(GLFWwindow* w, bool linear, std::string& why);                      // lays a view with a floating-point context over the window
void close(GLFWwindow* w);
bool enter(GLFWwindow* w, int W, int H); void leave(GLFWwindow* w, bool show); // makes that context current, and the window's own again
std::string describe(GLFWwindow* w);
}
