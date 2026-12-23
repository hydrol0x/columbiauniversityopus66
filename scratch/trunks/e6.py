import os
exec(open(os.path.dirname(os.path.abspath(__file__))+'/ed.py').read())
ed('src/trees.cpp',[
("take = R * 1.5f; std::vector<float> at{0}; for (size_t k = 1; k < n; k++) at.push_back(at[k - 1] + length(f.p[k] - f.p[k - 1])); size_t k = 1; while (k < n && at[k] <= take) k++; if (k + 1 >= n) return 0.f;","take = R * 1.5f; std::vector<float> at; for (auto& p : f.p) at.push_back(length(p - foot)); size_t k = 1; for (size_t i = 1; i < n && i < 12; i++) if (at[i] <= take) k = i + 1; if (k + 1 >= n) return 0.f;"),
("const float rr = rr0 * strong, r = r0 * strong,","const float rr = rr0 * strong, r = r0 * strong, thin = smoothstep(.30f, .17f, rr / R),"),
("root = R * std::max(0.f, q.range(-.25f, .85f));","root = R * std::max(0.f, q.range(-.25f, .85f)) * (1 - thin);"),
("mixf(.8f, 1.f, t)) - rr * q0)","mixf(.8f, 1.f, t)) - rr * q0 - thin * R * .5f * smoothstep(1.f, .5f, t))"),
])
