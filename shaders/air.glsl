// Clear air over the campus (after Hillaire 2020), in kilometres: the same model as src/sky.cpp, drawn on the graphics card for any place of the sun. Used by air.frag and clouds.frag.
const float R0 = 6360., R1 = 6460.; uniform float uHaze; uniform sampler2D uTr, uMs; uniform vec4 uSun; uniform vec3 uE0; uniform float uLow;      // towards the sun; its light above the air (klux, times the gain of the hour); 1: the sun is down
vec3 airExt(float h, out vec3 sr, out float sm) { float r = exp(-h / 8.), m = exp(-h / 1.2) * (.4 + 3.2 * uHaze), oz = max(0., 1. - abs(h - 25.) / 15.); sr = mix(vec3(5.802e-3, 13.558e-3, 33.1e-3), vec3(6.95e-3, 14.6e-3, 33.1e-3), uLow) * r; sm = 3.996e-3 * m; return sr + vec3(sm + 4.4e-4 * m) + mix(vec3(.650e-3, 1.881e-3, .085e-3), vec3(1.75e-3, 1.80e-3, .085e-3), uLow) * oz; }      // red is met at 680 nm by day; the long ways of dusk need it where a screen has it, at 615 to 650: there the ozone takes much, and the sky after sunset is blue instead of violet
float airExit(float r, float mu, out bool ground) { float b = r * mu, dg = b * b - r * r + R0 * R0; ground = dg >= 0. && mu < 0.; return ground ? -b - sqrt(dg) : -b + sqrt(max(0., b * b - r * r + R1 * R1)); }
vec3 airTrans(float r, float mu) {      // what is left of the sunlight at height r, with the sun at cosine mu; the disc of half a degree goes down behind the horizon by and by
    float hz = -sqrt(max(0., 1. - R0 * R0 / (r * r))), k = smoothstep(hz - .0046, hz + .0046, mu); if (k <= 0.) return vec3(0); mu = max(mu, hz + .0005);
    float h = clamp((r - R0) / (R1 - R0), 0., 1.), u = clamp((mu + .3) / 1.3, 0., 1.); return k * textureLod(uTr, vec2((sqrt(h) * 63. + .5) / 64., (u * 255. + .5) / 256.), 0.).rgb;
}
float hg(float mu, float g) { float d = 1. + g * g - 2. * g * mu; return (1. - g * g) / (4. * PI * d * sqrt(d)); }
vec3 airMarch(float r, vec3 d, vec3 s, int N, bool iso, out vec3 F) {      // radiance for a sun of strength one
    bool g; float D = airExit(r, d.z, g), mu = dot(d, s), pr = 3. / (16. * PI) * (1. + mu * mu), pm = hg(mu, .8) * .92 + hg(mu, -.3) * .08; vec3 T = vec3(1), L = vec3(0); F = vec3(0); if (iso) pr = pm = 1. / (4. * PI);
    for (int k = 0; k < N; k++) {
        float t = (float(k) + .5) / float(N), dx = 2. * t * D / float(N); vec3 p = vec3(0, 0, r) + d * (t * t * D); float rr = length(p), sm; vec3 up = p / rr, sr, e = airExt(max(0., rr - R0), sr, sm), st = exp(-e * dx); float mus = dot(up, s); vec3 S = airTrans(rr, mus) * (sr * pr + sm * pm), sc = sr + sm;
        if (!iso) S += textureLod(uMs, (vec2(clamp((rr - R0) / (R1 - R0), 0., 1.), clamp(mus * .5 + .5, 0., 1.)) * 31. + .5) / 32., 0.).rgb * sc; vec3 I = (1. - st) / e; L += T * S * I; F += T * sc * I; T *= st;
    }
    if (g) { vec3 up = normalize(vec3(0, 0, r) + d * D); float m = dot(up, s); L += T * airTrans(R0 + .001, m) * (max(0., m) * .22 / PI); } return L;
}
vec3 skyDirOf(vec2 uv) { float el = uv.y * uv.y * PI * .5, a = (uv.x - .5) * 2. * PI; return vec3(cos(el) * cos(a), cos(el) * sin(a), sin(el)); }      // the inverse of skyUV
