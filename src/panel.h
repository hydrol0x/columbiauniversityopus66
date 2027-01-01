// The pause menu (Esc: the world stands still) with its pages of settings, and the page "Day and weather" as a sheet beside the running picture (key T). Every switch of the program is a row here, made in one line, from
// anywhere, before or after the start:
//     panel::toggle("Graphics", "HDR", [] { return hdrOn(); }, [](bool on) { setHdr(on); }, "K");
//     panel::slider("Sound", "Volume", [] { return volume(); }, [](float v) { setVolume(v); }, 0, 1, .05f, panel::percent);
//     panel::choice("Controls", "View", {"First person", "Third person"}, [] { return view(); }, [](int k) { setView(k); }, "C");
// The first word names the page: "Weather", "Graphics", "Sound", "Controls" stand in this order, any other comes after them. The last word, if given, is the key that does the same.
// What the player changes on every page but "Weather" is kept in a small file (Application Support, XDG config) and set again at the next start of the window; --shots, --walk and --bench never read it.
#pragma once
#include <functional>
#include <string>
#include <vector>
struct GLFWwindow;
namespace panel {
using Show = std::function<std::string(float)>; std::string percent(float v); std::string number(float v);
void toggle(const char* page, const char* name, std::function<bool()> get, std::function<void(bool)> set, const char* key = "");
void slider(const char* page, const char* name, std::function<float()> get, std::function<void(float)> set, float lo, float hi, float step, Show show = number, const char* key = "");
void choice(const char* page, const char* name, std::vector<std::string> options, std::function<int()> get, std::function<void(int)> set, const char* key = "", int columns = 2);
void button(const char* page, const char* name, std::function<void()> press, const char* key = "");
void note(const char* page, std::function<std::string()> text);      // a line of small text
void hint(const char* page, const char* key, const char* what);       // a key and what it does; a single key can be changed by a click (keymap.h)
void hint(const char* page, std::function<std::string()> key, const char* what);       // the same, of a key whose name changes
void beside(const char* name, std::function<std::string()> text);     // small, at the right of the name of a choice
void settled(const char* name);                                       // the row has its present value from another one: it is not kept as the player's own
float kept(const char* what, float none);                             // "Graphics/Quality" as it was kept, also before load()
bool showing(const char* page);                                       // the menu is open at this page
bool paused();                                                        // the world stands still: no walking, traffic, falling drops, sound of steps
// ---- for the window (main.cpp) and the weather's own rows
enum Look { PLAIN, HOURS, MONTHS, SKIES }; void style(const char* name, Look look);      // how the row of that name is drawn: a track with the light of the day, with the months; options with small pictures of the weather
void title(std::function<std::string()> big, std::function<std::string()> small);        // what stands over the page of the weather
void dontKeep(const char* name); void load(); void save();                               // load: from now on settings are kept; call it when the window is there
float recall(const char* what); void remember(const char* what, float v);      // a number that is kept with the settings and is no row of the menu; 0: never kept
bool& dev();      // --dev, or ?dev=1 on the page: the page "Developer" and its keys are there; the players do not see them, and nothing of it is kept
void onQuit(std::function<void()> f);                                                    // without it there is no "Quit"
bool open(); void show(bool on); void pause(bool on, const char* page = nullptr); void settle();      // the sheet or the menu is there; settle: for stills, no fading in
void poll(GLFWwindow* w, float dt, int fbw, int fbh, bool free);      // reads mouse, keys and gamepad; free: the mouse is not looking round
bool takes(int key);                                                  // this key belongs to the panel now
bool over();                                                          // the mouse is on it
// for a page that has its own controls: all rows as JSON, {big, small, pages: [{name, title, rows: [{kind, name, at, lo, hi, step, say, options, look}]}]} without the keys, and one of them set
std::string rows(); bool press(const std::string& page, const std::string& name, float v);
using Text = float (*)(std::vector<float>& o, float x, float y, float px, const std::string& s, const float rgba[4], bool measure);
void draw(std::vector<float>& v, int w, int h, Text text);
}
