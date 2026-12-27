// The dark inside of the houses (src/cores.cpp). Moved away from the eye along the line of sight, eight times as far: on the screen it stays where it is, but the rooms
// that are built behind clear glass, the far wall of the house and all else that is really drawn lie before it. Only where there would be sky it shows.
layout(location = 0) in vec4 aP; flat out int vS;
void main() { vS = int(aP.w + .5); gl_Position = seat(uCam.xyz + (aP.xyz - uCam.xyz) * 8., 0.); }
