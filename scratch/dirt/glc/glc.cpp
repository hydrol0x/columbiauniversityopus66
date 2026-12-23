// glc FILE [from to]: compile a GLSL ES fragment shader; with from/to blank one line at a time and say when the int to float message goes
#include "gl.h"
#include <GLFW/glfw3.h>
#include <cstdio>
#include <cstdlib>
#include <fstream>
#include <sstream>
#include <string>
#include <vector>
#include <algorithm>
static std::string log(const std::string& s) { GLuint sh = glCreateShader(GL_FRAGMENT_SHADER); const char* c = s.c_str(); glShaderSource(sh, 1, &c, nullptr); glCompileShader(sh); char b[4096] = ""; glGetShaderInfoLog(sh, sizeof b, nullptr, b); glDeleteShader(sh); return b; }
int main(int n, char** a) {
    glfwInit(); glfwWindowHint(GLFW_VISIBLE, 0); glfwWindowHint(GLFW_CONTEXT_VERSION_MAJOR, 4); glfwWindowHint(GLFW_CONTEXT_VERSION_MINOR, 1); glfwWindowHint(GLFW_OPENGL_PROFILE, GLFW_OPENGL_CORE_PROFILE); auto* w = glfwCreateWindow(64, 64, "", nullptr, nullptr); if (!w) { puts("no window"); return 1; } glfwMakeContextCurrent(w); if (!glLoad([](const char* n) { return (void*)glfwGetProcAddress(n); })) { puts("no gl"); return 1; }
    std::ifstream f(a[1]); std::vector<std::string> L; for (std::string l; std::getline(f, l);) L.push_back(l); auto all = [&](int skip) { std::string s; for (int i = 0; i < (int)L.size(); i++) s += (i == skip ? std::string() : L[i]) + "\n"; return s; };
    printf("whole:\n%s\n", log(all(-1)).c_str()); if (n < 4) return 0;
    for (int k = atoi(a[2]) - 1; k < std::min((int)L.size(), atoi(a[3])); k++) { if (std::count(L[k].begin(), L[k].end(), '{') != std::count(L[k].begin(), L[k].end(), '}')) continue; std::string r = log(all(k)); if (r.find("implicit cast from \"int\"") == std::string::npos) printf("GONE without %d: %.260s\n   now: %.160s\n", k + 1, L[k].c_str(), r.c_str()); }
}
