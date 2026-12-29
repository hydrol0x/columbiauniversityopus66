// Nostrils dark inside and the line of the lashes: lines of side A's shaders/face.frag that are other for heads of players' own, laid in while the program is made (Prog make() in render.cpp; tools/person/own/look.py reads this table for the door). The eyes that stood here too are theirs now
#pragma once
static const char* const OWN_EYES[][2] = {
    {R"~(int kind = int(vX.x + .5);)~",
     R"~(if (vX.x > 6.5) { put(vec3(.010, .003, .002), 0., normalize(vN), .95, 100.5625); return; } /* up the nose (insideNose in src/headmath.cpp) no light comes */ int kind = int(vX.x + .5);)~"},
    // Lashes: a photograph shows them at two metres as one dark line along the edge of the lid, single hairs only from nearer by. So their roots stand close (upper lid; lighter below), and each hair counts half as much again
    {R"~(if (h.g < cut) discard;)~",
     R"~(if (kind == 2) h.g = max(h.g * 1.5, (vUV.x < .5 ? .95 : .42) * smoothstep(.575, .52, vUV.y)); if (h.g < cut) discard;)~"},
};
