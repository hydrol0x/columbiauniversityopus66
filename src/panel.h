// The settings panel (key M): day, hour and weather, and a row for every switch that a part of the program offers. A row is one line, from anywhere, before or after the start:
//     panel::toggle("Picture", "HDR", [] { return hdrOn(); }, [](bool on) { setHdr(on); }, "K");
//     panel::slider("Sound", "Volume", [] { return volume(); }, [](float v) { setVolume(v); }, 0, 1, .05f, panel::percent);
//     panel::choice("Walking", "View", {"First person", "Third person"}, [] { return view(); }, [](int k) { setView(k); }, "C");
// The first word names the tab: "Weather", "Picture", "Sound", "Walking" stand in this order, any other comes after them. The last word, if given, is the key that does the same.
#pragma once
#include <functional>
#include <string>
#include <vector>
struct GLFWwindow;
namespace panel {
using Show = std::function<std::string(float)>; std::string percent(float v); std::string number(float v);
void toggle(const char* tab, const char* name, std::function<bool()> get, std::function<void(bool)> set, const char* key = "");
void slider(const char* tab, const char* name, std::function<float()> get, std::function<void(float)> set, float lo, float hi, float step, Show show = number, const char* key = "");
void choice(const char* tab, const char* name, std::vector<std::string> options, std::function<int()> get, std::function<void(int)> set, const char* key = "", int columns = 2);
void button(const char* tab, const char* name, std::function<void()> press, const char* key = "");
void note(const char* tab, std::function<std::string()> text);      // a line of small text
// ---- for the window (main.cpp) and the weather's own rows
enum Look { PLAIN, HOURS, MONTHS, SKIES }; void style(const char* name, Look look);      // how the row of that name is drawn: a track with the light of the day, with the months; options with small pictures of the weather
void title(std::function<std::string()> big, std::function<std::string()> small);
bool open(); void show(bool on, const char* tab = nullptr); void settle();      // settle: for stills, no fading in
void poll(GLFWwindow* w, float dt, int fbw, int fbh, bool free);      // reads mouse and keys; free: the mouse is not looking round
bool takes(int key);                                                  // this key belongs to the panel now
bool over();                                                          // the mouse is on it
using Text = float (*)(std::vector<float>& o, float x, float y, float px, const std::string& s, const float rgba[4], bool measure);
void draw(std::vector<float>& v, int w, int h, Text text);
}
