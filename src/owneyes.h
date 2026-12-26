// Eyes as light as in a photograph, nostrils dark inside: lines of side A's shaders/face.frag that are other for heads of players' own, laid in while the program is made (Prog make() in render.cpp; tools/person/own/look.py reads this table for the door). Measured against the cheek the iris came out a quarter
// to a seventh as light as in the photographs and the white a half to a third. Side A means to take them over (tools/person/own/eyes.patch is the same as a patch); then this file goes: a line that is not found is left as it is
#pragma once
static const char* const OWN_EYES[][2] = {
    {R"~(* (fib * fib * 1.05 + .05);)~",
     R"~(* (.44 + 1.36 * fib * fib) /* nine tenths on the mean: the iris has the colour it was given */; iris = max(iris, vec3(.026, .019, .014) * (.6 + .7 * fib)) /* and the darkest is no hole */;)~"},
    {R"~(mix(vec3(.375, .325, .275), vec3(.32, .195, .160), smoothstep(6., 12.5, abs(p.y)) * .7))~",
     R"~(mix(vec3(.530, .480, .435), vec3(.460, .350, .305), smoothstep(6., 12.5, abs(p.y)) * .7))~"},
    {R"~(vec3(.22, .208, .204), smoothstep(8.2, 5.8, r) * .55))~",
     R"~(vec3(.27, .255, .25), smoothstep(8.2, 5.8, r) * .70))~"},
    {R"~(lid = mix(.10, .74, smoothstep(.10, .85, lid)); float over = smoothstep(5.2, .5, p.z))~",
     R"~(lid = mix(.24, .94, smoothstep(.10, .80, lid)); float over = smoothstep(5.6, 1.4, p.z))~"},
    {R"~(a *= mix(.52, 1., over); lid *= mix(.50, 1., over);)~",
     R"~(a *= mix(.66, 1., over); lid *= mix(.66, 1., over);)~"},
    {R"~(int kind = int(vX.x + .5);)~",
     R"~(if (vX.x > 6.5) { put(vec3(.010, .003, .002), 0., normalize(vN), .95, 100.5625); return; } /* up the nose (insideNose in src/headmath.cpp) no light comes */ int kind = int(vX.x + .5);)~"},
    {R"~(mix(.30, .75, smoothstep(6., 11.5, abs(p.y))))~", R"~(mix(.18, .40, smoothstep(6., 11.5, abs(p.y))))~"},
    {R"~(smoothstep(7.6, 9.4, m + .5 * veins)); })~", R"~(smoothstep(8., 9.6, m + .5 * veins) * .75); })~"},
};
