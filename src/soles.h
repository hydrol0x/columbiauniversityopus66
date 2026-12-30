// The dark crack under the soles of everybody near by, laid into the light of the sky only (shaders/sole.frag)
#pragma once
struct Renderer; struct Camera; struct vec4;
struct Soles { static void all(Renderer& r, const Camera* seen); static void load(Renderer& r) { all(r, nullptr); } /* its program, asked for with those of the things in hands: the first picture with people waits for neither */ static void draw(Renderer& r, const Camera& cam) { all(r, &cam); } };
