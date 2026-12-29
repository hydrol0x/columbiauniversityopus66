// The last touch: how broad a head looks hangs on how far away one stands, for from near by its sides fall back. Players see each other from some metres, their photographs were taken from an arm's length to a room's. A head that is right therefore looks broader on the campus than in its owner's picture: 15 % from 35 cm, 11 % from 45 cm, 2 % from 1.5 m.
// Eight viewers, twelve known heads: beside a selfie from 40 cm the true head at 3 m came last 24 times of 24, two thirds of the way back to the picture came first 20 times; beside a second picture from 1.5 m the true head came first 15 times, a third of the way back 9 times, two thirds never. So people get half of the way where the file tells the distance.
// Where it does not (messengers take it out), nobody knows: the points mistake a slim face for a near one. Then as if the picture came from FAR metres: about right for a portrait, and a selfie keeps the proportions it is known by. Until then all faces were 6 to 12 % broader at 3 m than in their photographs (edge of the skin, nose to chin).
// All else is worked out before, in the measures it was tuned in; here the finished places are drawn together towards the line on which the face looks ahead, more the farther back they lie, and hair, beard and glasses with them.
#include "head.h"
#include "light.h"
static const double BACK = .5, SEEN = 3., FAR = 1.6;
double Far::to(const Person& s) const { const double z = s.dist; return z <= 0 ? 0 : std::max(z, s.told ? z >= SEEN ? z : 1 / ((1 - BACK) / z + BACK / SEEN) : FAR); }
Far::Far(const Person& s) {
    z0 = s.dist; z1 = to(s); if (z0 <= 0 || s.P.empty()) { z1 = z0 = 1; return; } for (int k = 0; k < 468; k++) for (int j = 0; j < 3; j++) mid += s.P[M.lmt[k * 3 + j]] * (M.lmb[k * 3 + j] / 468); mid.y = 0;
}
V3 Far::operator()(V3 p) const {
    if (z1 <= z0) return p; double t = (mid.x - p.x) / SCALE; const double most = .11; if (t > most - .04) t = most - .04 + .04 * (1 - std::exp(-(t - most + .04) / .04));      // the back of the head is seen in no picture: it goes along with the ears
    const double k = 1 + ((z1 + t) / (z0 + t) * z0 / z1 - 1) * smooth(1.44, 1.53, p.z); /* the neck ends in the body's collar */ return {p.x, p.y * k, mid.z + (p.z - mid.z) * k};
}
void Far::strands(Vec<u8>& b) const {      // the bytes of groomOut (grow.cpp): five rows of a number for each strand, then x, y, z of all points as steps, low bytes and high bytes apart
    if (z1 <= z0 || b.size() < 4) return; const size_t n = b[0] | b[1] << 8, T = b[2] | b[3] << 8, at = 4 + n * 5; const u8* many = &b[4 + n]; if (b.size() < at + T * 6) return; Vec<int> v[3];
    for (int c = 0; c < 3; c++) { const u8* q = &b[at + c * T * 2]; int first = 0; size_t i = 0; for (size_t g = 0; g < n; g++) { int was = first; for (int k = 0; k < many[g]; k++, i++) { was += (int16_t)(q[i] | q[T + i] << 8); if (!k) first = was; v[c].push_back(was); } } }
    for (size_t i = 0; i < T; i++) { const V3 p = (*this)(V3(v[0][i] * 5e-5, v[1][i] * 5e-5, v[2][i] * 5e-5 + 1.6)); for (int c = 0; c < 3; c++) v[c][i] = clamp((int)std::lround((p[c] - (c == 2 ? 1.6 : 0)) / 5e-5), -32000, 32000); }
    for (int c = 0; c < 3; c++) { u8* q = &b[at + c * T * 2]; int first = 0; size_t i = 0; for (size_t g = 0; g < n; g++) { int was = first; for (int k = 0; k < many[g]; k++, i++) { const int x = v[c][i], d = x - was; was = x; if (!k) first = x; q[i] = (u8)d; q[T + i] = (u8)(d >> 8); } } }
}
