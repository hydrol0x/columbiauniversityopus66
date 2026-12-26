// Eyes as light as in a photograph: lines of side A's shaders/face.frag that are other for heads of players' own, laid in while the program is made (Prog make() in render.cpp; tools/person/own/look.py reads this table for the door). Measured against the cheek the iris came out a quarter
// to a seventh as light as in the photographs and the white a half to a third. Side A means to take them over (tools/person/own/eyes.patch is the same as a patch); then this file goes: a line that is not found is left as it is
#pragma once
static const char* const OWN_EYES[][2] = {
    {R"~(* (fib * fib * 1.05 + .05);)~",
     R"~(* (.44 + 1.36 * fib * fib) /* nine tenths on the mean: the iris has the colour it was given */;)~"},
    {R"~(mix(vec3(.375, .325, .275), vec3(.32, .195, .160), smoothstep(6., 12.5, abs(p.y)) * .7))~",
     R"~(mix(vec3(.47, .435, .405), vec3(.40, .26, .22), smoothstep(6., 12.5, abs(p.y)) * .7))~"},
    {R"~(vec3(.22, .208, .204), smoothstep(8.2, 5.8, r) * .55))~",
     R"~(vec3(.36, .345, .335), smoothstep(8.2, 5.8, r) * .55))~"},
    {R"~(lid = mix(.10, .74, smoothstep(.10, .85, lid)); float over = smoothstep(5.2, .5, p.z))~",
     R"~(lid = mix(.18, .86, smoothstep(.10, .75, lid)); float over = smoothstep(5.8, 2.6, p.z))~"},
    {R"~(a *= mix(.52, 1., over); lid *= mix(.50, 1., over);)~",
     R"~(a *= mix(.62, 1., over); lid *= mix(.60, 1., over);)~"},
};
