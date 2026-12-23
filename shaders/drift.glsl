// No wall and no pavement is of one hue. Blocks of one quarry run from cream to pink and grey, kiln batches differ, traffic and rain leave broad stains; without this a surface has the
// right mean colour and still looks painted. How much each kind wanders was measured on the walk's film against our own pictures: only what came back at the same half metre of wall in
// different frames counts (so no camera noise), and three quarters of what we lacked are added here. The mean stays as it is.
// p counts cells, oct 1 adds the next finer octave. The slopes of the ivy sheet at 32 or 64 pixels a side are two independent white noises, so one fetch gives all: mean 0, standard deviation 1, the third made of the
// first two and uncorrelated with both
vec3 drift3(vec2 p, float oct) { vec2 e = (textureLod(uNrm, vec3(p / 32., 17.), log2(float(textureSize(uNrm, 0).x)) - 5. - oct).ag - vec2(.5008, .499)) * mix(25., 19., oct); return vec3(e, clamp(.7 * e.x * e.y + .35 * (e.x * e.x - e.y * e.y), -2.2, 2.2)); }
float drift1(vec2 p) { return drift3(p, 0.).x; }      // silt.glsl
// unit: two random numbers of the stone or paver (x < 0: none), near: 1 where single pavers can be told apart
void hueDrift(int mat, bool bond, bool paver, vec3 gN, vec3 T, vec2 unit, float near, float dist, inout vec3 alb) {
    // x: lightness, y: red against green, z: yellow against blue, each as a standard deviation; A over some four metres, B over one metre or from stone to stone
    vec3 A, B; bool stone = false;
    if (mat == PALEST || mat == TERRAC) { A = vec3(.055, .010, .018); B = vec3(.050, .014, .028); stone = true; }
    else if (mat == LIMEST || mat == ASHLARM || mat == MARBLEM) { A = vec3(.035, .008, .012); B = vec3(.032, .015, .022); stone = true; }      // a wall of limestone is told apart stone by stone by its lightness, hardly by its hue (tour 1606, 1764)
    else if (mat == E_JURA) { A = vec3(.055, .016, .028); B = vec3(.055, .028, .045); stone = true; }
    else if (mat == CHAPELB) { A = vec3(.02, .036, .02); B = vec3(.05, .036, .05); }
    else if (bond) { A = vec3(.055, .013, .016); B = vec3(.060, .021, .026); }
    else if (paver) { A = vec3(.075, .020, .014); B = vec3(.080, .036, .034); }
    else if (mat == HEXP || mat == HEXPL || mat == ABLOCK || mat == SLABM || mat == WALKM || mat == AGGR || mat == ASPH) { A = vec3(.055, .020, .030); B = vec3(.045, .025, .020); }
    else if (mat == STEPM || mat == STEPPINK || mat == GRANITEM || mat == PINKGRAN || mat == PALEGR || mat == KERB) { A = vec3(.020, .010, .010); B = vec3(.040, .014, .022); stone = true; }
    else return;
    if (dist > 320.) return;
    vec2 q = mat3x2(.800, .597, -.960, .498, 0., -.979) * vP; vec3 d;      // one slanting view for every surface (no wall of the campus grid and no floor lies along it): no seams, and no stripes on columns, whose T turns with every pixel
    if (stone && unit.x >= 0.) d = drift3(q * .30, 0.) * A + vec3(fract(unit.x * 7.13 + unit.y * 3.71) - .5, unit - .5) * B * 3.46;
    else d = drift3(q * .50, 1.) * sqrt(A * A + B * B);
    d *= smoothstep(320., 160., dist);
    if (paver && near > 0. && unit.x >= 0.) d += vec3(fract(unit.x * 7.13 + unit.y * 3.71) - .5, unit - .5) * vec3(.10, .10, .06) * near;
    alb *= max(vec3(1. + d.x) + d.y * vec3(.77, -.23, 0.) + d.z * vec3(.07, .07, -.93), .5);
}
