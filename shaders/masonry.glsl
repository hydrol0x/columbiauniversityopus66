// Brickwork laid by hand (src/masonry.h). Static walls of a brick material carry two spare bytes:
//   ex[3] >= 6: a cell mode. ex[3] is the height of one brick with its joint in millimetres, ex[1] its length in units of 2 mm, and uv counts bricks (whole part: which one,
//               fraction: where in it). Whatever way the brick lies (upright, slanting, splayed in an arch), it shows the face of a brick of the sheet with its own joints.
//   ex[3] == 0: the running wall. ex[1] bit 0: a strip of half a pair right of a corner or jamb, bit 1: the same left of one. Flemish bond puts the narrow closer behind the
//               header there, not on the edge. Bits 2 to 6: a diaper of dark headers, so many courses high; 31: a grid of glazed headers, one to two pairs and two courses.
// place a on a brick of length len -> place on a brick of the sheet of length src: the joint and arris at both ends keep their width, the face between is pressed together or drawn out
float sliceTo(float a, float len, float src) { float e = min(.007, len * .2), t = clamp((a - e) / (len - 2. * e), 0., 1.); return a < e ? a : a > len - e ? src - (len - a) : e + t * (src - 2. * e); }
void layBricks(vec2 code, vec4 mt, float inv, vec3 gN, inout vec2 uv, inout vec2 st, inout vec2 gx, inout vec2 gy, inout vec2 bo, inout float tone, inout vec2 id, inout vec3 T, inout vec3 B) {
    vec2 bond = mt.zw; float kd = floor(bond.y * .01), C = bond.y - kd * 100., pair = 1. / (inv * bond.x), crs = 1. / (inv * C);
    if (code.y > 5.5) {
        vec3 dpx = dFdx(vP), dpy = dFdy(vP); vec2 du = dFdx(uv), dv = dFdy(uv); vec3 p2 = cross(dpy, gN), p1 = cross(gN, dpx), t = p2 * du.x + p1 * dv.x, b = p2 * du.y + p1 * dv.y; T = t / max(length(t), 1e-12); B = b / max(length(b), 1e-12);
        vec2 size = vec2(code.x * .002, code.y * .001); id = floor(uv); vec2 f = uv - id, q = f * size, h = hash22(id + 31.7); float S = kd < 1.5 ? pair * .66667 : pair, off = 0., row = floor(h.y * C);
        if (kd > 2.5) row = floor(h.y * C / 6.) * 6. + floor(hash11(h.x * 91.) * 5.);      // the plain courses of common bond
        if (size.x < S * .75 && kd < 1.5) { S = pair * .33333; off = .66667; }
        q = vec2(sliceTo(q.x, size.x, S), abs(size.y - crs) < crs * .3 ? f.y * crs : sliceTo(q.y, size.y, crs));
        st = vec2((floor(h.x * bond.x) + .5 * mod(row, 2.) + off) / bond.x, row / C) + q * inv; gx = vec2(du.x, dv.x) * size * inv; gy = vec2(du.y, dv.y) * size * inv; bo = vec2(0.);
        tone = (hash12(id + 7.3) - .5) * smoothstep(1.2, 3., crs * inv / (max(length(gx), length(gy)) + 1e-6)); uv = vec2(dot(vP.xy, normalize(vec2(-gN.y, gN.x) + 1e-6)), vP.z); return;
    }
    int k = int(code.x + .5), side = k & 3, dia = k >> 2; float r = floor(st.y * C), x = st.x * bond.x - .5 * mod(r, 2.), f = fract(x), g = f;
    if (kd < 1.5) {
        bool near = false; float cl = pair / 6., hd = pair / 3.; if (side == 1 && f > .5) g = f < .83333 ? f + .16667 : .66667 + sliceTo((f - .83333) * pair, cl, hd) / pair;
        if (side == 2 && (f > .66667 || f < .16667)) { float p = fract(f - .66667); g = (p < .16667 ? .66667 + sliceTo(p * pair, cl, hd) / pair : p + .5) - (f < .5 ? 1. : 0.); near = p < .16667; }
        if (side == 1 && f > .83333) near = true; if (g != f) { st.x += (g - f) / bond.x; float add = near ? 5. : 0.; bo = brickPick(st + vec2(add / bond.x, 0.), gx, gy, bond, tone, id); id.x += 977.; }      // the closer is another brick than the header
    }
    if (dia == 31) { if (kd < 1.5 && fract(g) > .66667 && mod(r, 2.) < .5 && mod(floor(x) + r * .5, 2.) < .5) tone = -4.; }
    else if (dia > 0) {                                          // lozenges: the headers of a course lie one half pair further each course up
        bool head = kd < 1.5 ? fract(g) > .66667 : kd > 2.5 ? mod(r, 6.) > 4.5 : false; float hx = 2. * floor(x) + mod(r, 2.), P = float(dia); if (head && (mod(hx + r, P * 2.) < .5 || mod(hx - r, P * 2.) < .5)) tone = -2.4;
    }
}
