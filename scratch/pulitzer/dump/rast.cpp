// rast IN.bin OUT.raw W H f  px py pz  r00..r22 (rows: right, down, forward): z, normal and colour buffers, one thread
#include <cstdio>
#include <cstdlib>
#include <vector>
#include <cmath>
#include <algorithm>
struct V { float x, y, z; };
int main(int c, char** a) {
    FILE* f = fopen(a[1], "rb"); fseek(f, 0, SEEK_END); size_t n = ftell(f) / 32; fseek(f, 0, SEEK_SET); std::vector<float> d(n * 8); if (fread(d.data(), 32, n, f) != n) return 1; fclose(f);
    int W = atoi(a[3]), H = atoi(a[4]); float F = atof(a[5]), p[3], R[9]; for (int k = 0; k < 3; k++) p[k] = atof(a[6 + k]); for (int k = 0; k < 9; k++) R[k] = atof(a[9 + k]);
    std::vector<float> o(size_t(W) * H * 9, 0.f); for (size_t i = 0; i < size_t(W) * H; i++) o[i * 9] = 1e9f;
    for (size_t t = 0; t + 2 < n; t += 3) {
        const float* q[3] = {&d[t * 8], &d[t * 8 + 8], &d[t * 8 + 16]}; V w[3]; for (int k = 0; k < 3; k++) { float x = q[k][0] - p[0], y = q[k][1] - p[1], z = q[k][2] - p[2]; w[k] = {R[0] * x + R[1] * y + R[2] * z, R[3] * x + R[4] * y + R[5] * z, R[6] * x + R[7] * y + R[8] * z}; }
        float ux = q[1][0] - q[0][0], uy = q[1][1] - q[0][1], uz = q[1][2] - q[0][2], vx = q[2][0] - q[0][0], vy = q[2][1] - q[0][1], vz = q[2][2] - q[0][2], nx = uy * vz - uz * vy, ny = uz * vx - ux * vz, nz = ux * vy - uy * vx, L = std::sqrt(nx * nx + ny * ny + nz * nz) + 1e-12f; nx /= L; ny /= L; nz /= L;
        bool back = nx * (p[0] - q[0][0]) + ny * (p[1] - q[0][1]) + nz * (p[2] - q[0][2]) < 0;
        std::vector<V> g; const float N = .1f; for (int k = 0; k < 3; k++) { V A = w[k], B = w[(k + 1) % 3]; if (A.z > N) g.push_back(A); if ((A.z > N) != (B.z > N)) { float s = (N - A.z) / (B.z - A.z); g.push_back({A.x + (B.x - A.x) * s, A.y + (B.y - A.y) * s, N}); } }
        for (size_t k = 1; k + 1 < g.size(); k++) { V T[3] = {g[0], g[k], g[k + 1]}; float X[3], Y[3], I[3]; for (int j = 0; j < 3; j++) { X[j] = T[j].x / T[j].z * F + W / 2.f; Y[j] = T[j].y / T[j].z * F + H / 2.f; I[j] = 1 / T[j].z; }
            float ar = (X[1] - X[0]) * (Y[2] - Y[0]) - (X[2] - X[0]) * (Y[1] - Y[0]); if (std::fabs(ar) < 1e-9f) continue; int x0 = std::max(0.f, std::floor(std::min({X[0], X[1], X[2]}))), x1 = std::min(W - 1.f, std::ceil(std::max({X[0], X[1], X[2]}))), y0 = std::max(0.f, std::floor(std::min({Y[0], Y[1], Y[2]}))), y1 = std::min(H - 1.f, std::ceil(std::max({Y[0], Y[1], Y[2]})));
            for (int y = y0; y <= y1; y++) for (int x = x0; x <= x1; x++) { float sx = x + .5f, sy = y + .5f, b0 = ((X[1] - sx) * (Y[2] - sy) - (X[2] - sx) * (Y[1] - sy)) / ar, b1 = ((X[2] - sx) * (Y[0] - sy) - (X[0] - sx) * (Y[2] - sy)) / ar, b2 = 1 - b0 - b1; if (b0 < 0 || b1 < 0 || b2 < 0) continue; float z = 1 / (b0 * I[0] + b1 * I[1] + b2 * I[2]); float* O = &o[(size_t(y) * W + x) * 9]; if (z < O[0]) { O[0] = z; O[1] = nx; O[2] = ny; O[3] = nz; O[4] = q[0][3]; O[5] = q[0][4]; O[6] = q[0][5]; O[7] = q[0][6]; O[8] = q[0][7] + (back ? 1000 : 0); } } } }
    f = fopen(a[2], "wb"); fwrite(o.data(), 4, o.size(), f); fclose(f);
}
