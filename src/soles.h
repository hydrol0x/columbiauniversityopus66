// The dark crack under the soles of everybody near by, laid into the light of the sky only (shaders/sole.frag)
#pragma once
struct Renderer; struct Camera; struct vec4; struct mat4;
struct Soles { static void draw(Renderer& r, const Camera& cam); static bool cast(Renderer& r, const mat4& m, int map) /* into a shadow map; true: nobody is left to draw there */; };
