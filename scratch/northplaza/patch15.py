R='/home/user/columbiauniversityopus66/.claude/worktrees/agent-a5a7fd7eae456067e/'
def sub(f,pairs):
    s=open(R+f).read()
    for a,b in pairs:
        assert s.count(a)==1,(f,s.count(a),a[:100]); s=s.replace(a,b)
    open(R+f,'w').write(s)
s=open(R+'shaders/gbuffer.frag').read()
i=s.index('    if (mat == ABLOCK) { float u = -37.2 - p.x'); j=s.index('\n',i)
s=s[:i]+'''    if (mat == ABLOCK) {      // across the head of the ramp the boards lie the other way, 20 cm wide; the deck ends on both sides in ribbed grey plates (their rows count from 5000)
        bool ew = p.y < 129.48, edge = p.y > 139.5; float a = ew ? p.y - 126.87 : -37.2 - p.x, x = ew ? p.x : p.y; bool rib = a < 0. && (ew || edge), wide = ew || edge && a < .82;
        float w = rib ? .285 : wide ? .2015 : .1535, l = rib ? 2.9 : wide ? 2.3 : 3.66, v = rib || wide ? a : a - .806, r = floor(v / w); x = x / l + hash11(r * 3.1 + w); float k = floor(x), c = (v / w - r) * 2. - 1.;
        id = vec2(k, r + 900. * w + (rib ? 5000. : 0.)); f = vec2((x - k) * 2. - 1., ew ? c : -c); b = vec2(l, w) * .5; return;
    }'''+s[j:]
i=s.index('            } else {                                        // boards: open gaps'); j=s.index('            rough = min(1., rough + .12 * j);',i)
s=s[:i]+'''            } else {                                        // boards: open gaps between them, their ends butted; grey-brown with age, the soft grain washed out, an edge standing up here and there
                bool ew = vP.y < 129.48, rib = sid.y > 4000.; vec2 lp = ew ? vP.yx : vP.xy, fl = ew ? fw.yx : fw, d = ((1. - e) * sb).yx; float lift = smoothstep(.72, .90, vnoise(vec2(lp.y * .31, sid.y * 7.3))), g0 = rib ? .0012 : ew ? .0022 : .0028 + .0028 * lift;
                vec2 cv = clamp((vec2(g0, .0014) - d) / fl + .5, 0., 1.) * min(vec2(2. * g0, .0028) / fl, 1.); seen = clamp(1.4 - max(fl.x / sb.y * .5, fl.y / 1.5) * 2., 0., 1.); j = max(cv.x * (rib ? .55 : 1.), cv.y * .8); g = vec2(0.);
                if (rib) {                                  // plates with a rib every 15.9 mm, dirt in the furrows and black specks
                    float ph = 6.28318 * lp.x / .0159, near = clamp(1.6 - fl.x * 200., 0., 1.); alb = tint * vec3(.0633, .0826, .1090) * mix(.87, 1. - .40 * smoothstep(.1, .9, .5 - .5 * cos(ph)), near) * (.90 + .20 * h1) * (.88 + .24 * vnoise(vec2(lp.x * 9., lp.y * .7)));
                    alb *= 1. - .55 * spots(vP.xy, .16, .003, .007, .25, fl.x); g.x = sin(ph) * .5 * near; ao *= mix(.95, .82 + .18 * cos(ph), near); rough = .62;
                } else {
                    vec3 q = textureLod(uAlb, vec3(st, m0.w), 9.).rgb * m0.rgb * tint; float gr = dot(alb / q, vec3(.3, .5, .2)), fine = vnoise(vec2(lp.x * 210. + h1 * 60., lp.y * 3.1)), run = vnoise(vec2(lp.x * 38. + h2 * 40., lp.y * .9)); gr = mix(1., gr, .55 * clamp(1.6 - fl.x * 260., 0., 1.)) * (1. + .22 * (fine - .5) * clamp(1.5 - fl.x * 300., 0., 1.) + .16 * (run - .5));
                    alb = q * gr * mix(1., .955 + .09 * h1, seen) * mix(vec3(1.), mix(vec3(.99, 1., 1.012), vec3(1.012, 1., .985), h2), seen); if (ew) alb *= vec3(1.06, 1., .95); alb *= 1. - .20 * smoothstep(.60, .92, vnoise(vec2(lp.x * 2.3 + sid.y, lp.y * .8))) - .06 * smoothstep(.016, .0, d.x);
                    g = vec2(sign(sf.y), sign(sf.x)) * smoothstep(.009, .001, d) * step(fl, vec2(.008)) + (vec2(h1, h2) - .5) * vec2(.11, .027) * seen;
                }
                alb = mix(alb, vec3(.012, .011, .010), j * .92); N = normalize(N + vec3((ew ? g.yx : g) * .45, 0.)); ao *= 1. - .45 * j;
            }
'''+s[j:]
a='stoneAt(mat, vP.xy, sid, sf, sb); st += hash22(sid + 71.) * 3.; }'; assert s.count(a)==1
s=s.replace(a,'stoneAt(mat, vP.xy, sid, sf, sb); if (mat == ABLOCK && vP.y < 129.48) { st = st.yx; gx = gx.yx; gy = gy.yx; } st += hash22(sid + 71.) * 3.; }')
open(R+'shaders/gbuffer.frag','w').write(s)
f=R+'src/area_northplaza.cpp'; s=open(f).read()
i=s.index('    // three rows of long grey planks between the deck'); j=s.index('    // joints of the ramp slabs and of the band of flags',i)
s=s[:i]+'''    // the pale raised strips that hold the edge of the slabs beside the deck and of the bricks at the head of the ramp (the owner's photographs; 500, 516, 522); the ribbed grey plates next to them are drawn by the shader
    for (float y = 139.5f; y < 180.9f; y += 5.19f) { const float z = w.groundZ(-36.32f, y + 2.6f); boxW(w, {-36.262f, y, z - .02f}, {-36.197f, std::min(y + 5.185f, 181.f), z + .013f}, M_PAINT, {146, 146, 141}, 16); }
    boxW(w, {-53.0f, 126.0f, rampZ(126) - .02f}, {-43.6f, 126.06f, rampZ(126) + .012f}, M_PAINT, {200, 200, 196}, 16);
'''+s[j:]
open(f,'w').write(s)
sub('tools/campus_layout.py',[
 ('R(-53, 125.3, -43.6, 127.45))','R(-53, 125.3, -43.6, 126.03)); add("plaza", "uramp", R(-53, 126.02, -43.6, 126.87))'),
 ('; add("flagstone", "north", R(-37.2, 139.5, -36.17, 181))      # dark ground under the grey planks and their pale edge (area_northplaza.cpp)',''),
])
