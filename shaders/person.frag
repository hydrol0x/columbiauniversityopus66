in vec3 vUV; flat in vec2 vK; uniform highp sampler2DArray uAlb;      // vUV.z: how open the place is, made with the mesh; vK: layer, kind (tools/person/pack.py)
#ifdef SHADOW
void main() { if (vK.y == 2. && texture(uAlb, vec3(vUV.xy, vK.x)).a < .4) discard; }
#else
in vec3 vP; in vec3 vN; in vec4 vNow; in vec4 vWas; flat in vec4 vT; uniform highp sampler2DArray uNrm;
layout(location = 0) out vec4 o0; layout(location = 1) out vec4 o1; layout(location = 2) out vec4 o2;
void main() {
    int kind = int(vK.y + .5); vec3 at = vec3(vUV.xy, vK.x); vec4 c = texture(uAlb, at), t = texture(uNrm, at); if (kind == 2 && c.a < mix(.35, ign(gl_FragCoord.xy + FRAME * 5.3), .5)) discard;
    vec3 N = normalize(vN); if (!gl_FrontFacing) N = -N; vec3 px = dFdx(vP), py = dFdy(vP); vec2 ux = dFdx(vUV.xy), uy = dFdy(vUV.xy); vec3 a = cross(py, N), b = cross(N, px), T = a * ux.x + b * uy.x, B = -(a * ux.y + b * uy.y); float s = inversesqrt(max(max(dot(T, T), dot(B, B)), 1e-20));
    vec2 q = vec2(t.a, t.g) * 2. - 1.; if (abs(q.x) < .006) q.x = 0.; if (abs(q.y) < .006) q.y = 0.; if (kind == 1) q *= .6; N = normalize(N * sqrt(max(.05, 1. - dot(q, q))) + (T * q.x + B * q.y) * s); float rough = kind == 2 ? .30 + .70 * t.r : kind != 1 && t.r > .80 ? 1. : t.r;      /* wool and cotton have no gleam at flat angles */ vec3 alb = c.rgb * vT.rgb;
    o0 = vec4(sqrt(sat3(alb)), vUV.z * (kind == 2 ? 1. : c.a)); o1 = vec4(octEnc(N), rough, 0.); o2 = moved(vNow, vWas, 1.); o2.b = kind == 1 ? 101. : kind == 2 ? 102. : 0.;
}
#endif
