import os
exec(open(os.path.dirname(os.path.abspath(__file__))+'/ed.py').read())
ed('src/trees.cpp',[
("st.r.push_back(mixf(s0.r[k], s0.r[k + 1], t) * (1 - K.B.waist * smoothstep(1.f, .35f, u))); }","st.r.push_back(mixf(s0.r[k], s0.r[k + 1], t) * (1 - K.B.waist * smoothstep(1.1f, .15f, u)) * (K.B.cord > 0 ? mixf(.97f, K.B.cord > .1f ? .62f : .78f, smoothstep(.05f, .85f, u)) : 1)); }      // the core tapers away inside the ridges"),
("const float R = T.r.back(), S = T.s.back(), strong = K.B.cord > .1f ? q.range(.72f, 1.30f) : 1.f;","const float R = K.R0, S = T.s.back(), strong = K.B.cord > .1f ? q.f() < .35f ? q.range(1.25f, 1.60f) : q.range(.66f, 1.1f) : 1.f;"),
("Bole::at(T, s) + R * K.B.cord * mixf(.7f, 1.2f, t) - rr * q0)","R * (1 - K.B.waist * smoothstep(1.1f, .15f, t)) * (1 + K.B.cord * mixf(.8f, 1.f, t)) - rr * q0)"),
("foot + h * std::max(0.f, R * (1 + K.B.cord) - rr * .97f) + up * (R * .30f)","foot + h * std::max(0.f, R * (1 + K.B.cord) - rr * .97f) + up * (R * .15f)"),
("K.R0 = Bole::at(K.t[0], std::min(L * .6f, 1.5f));\n","K.R0 = K.B.cord > 0 && top < 1.6f ? s0.r.back() : Bole::at(K.t[0], std::min(L * .6f, 1.5f));\n"),
("const float R = cords ? K.t[0].r.back() : up->trunk","const float R = up->trunk"),
('return {.05f, 5, .26f, .07f, .07f, 2, 3, 0, 1, 0, .55f, .85f, .24f, .05f};','return {.04f, 5, .22f, .07f, .07f, 0, 2, 0, 1, 0, .55f, .85f, .30f, .05f};'),
])
