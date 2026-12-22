import sys
p=sys.argv[1]; s=open(p).read()
def rep(a,b,n=1):
    global s
    c=s.count(a); assert c==n,(c,a[:90]); s=s.replace(a,b)
rep('return 66.52f + .92f * (1 - t * t)','return 66.12f + .92f * (1 - t * t)'); rep('BAND{118, 150, 156}','BAND{186, 224, 238}')
rep('for (float z : {67.86f, 72.42f}) q.box(0, SW, .02f, .10f, z, z + (z < 70 ? .10f : .06f), M_SASH, FR, 0);','for (float z : {67.80f, 72.12f}) q.box(0, SW, .02f, .10f, z, z + (z < 70 ? .10f : .06f), M_SASH, FR, 0); if (e) q.box(0, SW, .03f, .09f, 67.46f, 67.52f, M_SASH, FR, 0);')
rep('zb(x), 72.42f, M_SASH, FR','zb(x), 72.12f, M_SASH, FR'); rep('{67.86f, 71.78f}) q.box','{67.80f, 71.78f}) q.box')
rep('{SW, ya, 71.70f}, {0, ya, 71.70f}, {200, 212, 222});','{SW, ya, 71.70f}, {0, ya, 71.70f}, {150, 196, 214}); r2.day = .42f; for (int e = 0; e < 2; e++) for (int b = 0; b < 2; b++) { const float y = e ? yb2 : ya, z0 = b ? 70.86f : 67.97f, z1 = b ? 71.70f : 68.92f, x0 = e ? 0 : SW, x1 = e ? SW : 0; r2.quad({x0, y, z0}, {x1, y, z0}, {x1, y, z1}, {x0, y, z1}, {150, 214, 232}); }')
rep('light(w, r.at(10.5f, P - .9f, 47.2f), WARM, 520, 7);','light(w, r.at(8.0f, P - 1.0f, 49.7f), {1.f, .42f, .12f}, 700, 7);')
rep('P(q.c, R + .02f, 49.49f), yaw, .40f, .44f','P(q.c, R + .06f, 49.49f), yaw, .40f, .44f')
rep('SU{212, 212, 208}','SU{216, 236, 255}'); rep('STUC{214, 218, 220}','STUC{222, 240, 255}'); rep('M_LIMESTONE, {222, 216, 206}, 0, 50.2f)','M_LIMESTONE, {230, 244, 255}, 0, 50.2f)')
rep('BRICK{204, 203, 199}','BRICK{228, 226, 236}'); rep('BD{120, 92, 94}, CP{206, 178, 174}','BD{205, 165, 185}, CP{255, 246, 255}')
rep('50.2f, MZB, M_SASH, {70, 66, 68}, 0)','50.2f, MZB, M_SASH, {38, 35, 38}, 0)'); rep('50.35f, MZB, M_SASH, {70, 68, 68}, 0)','50.35f, MZB, M_SASH, {38, 35, 38}, 0)')
rep('curved(A0, AM, zh, 50.80f, R, S, SU, 50.80f); curved(AM, AE, zh, 50.35f, R, S, SU, 50.35f);','curved(A0, AM, zh, 50.80f, R, S, SU); curved(AM, AE, zh, 50.35f, R, S, SU);'); rep('curved(a, q.c - q.h, z0, zh, R, S, SU, 50.80f)','curved(a, q.c - q.h, z0, zh, R, S, SU)'); rep('curved(a, AE, z0, zh, R, S, SU, 50.80f)','curved(a, AE, z0, zh, R, S, SU)')
rep('light(w, P(q.c, R + 1.0f, 48.6f), INDOOR, 800, 9)','light(w, P(q.c, R + 1.0f, 48.2f), INDOOR, 480, 8)')
open(p,'w').write(s)
