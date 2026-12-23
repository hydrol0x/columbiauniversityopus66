p='src/b_law.cpp'; s=open(p).read()
def R(a,b):
    global s
    assert a in s,a[:90]; s=s.replace(a,b)
R('MAHO{146, 125, 110}','MAHO{140, 126, 120}'); R('{x, 42.31f + .02f, x + 1.0f, 43.49f - .02f}','{x, 43.51f, x + 1.0f, 44.65f}'); R('sm{28.15f, 42.33f, 29.15f, 43.47f}','sm{28.15f, 43.51f, 29.15f, 44.65f}')
R('m.quad({px - .10f, d - .034f, gd + 1.45f}, {px + .10f, d - .034f, gd + 1.45f}, {px + .10f, d - .034f, gd + 1.95f}, {px - .10f, d - .034f, gd + 1.95f}, M_PAINT)','m.quad({px - .08f, d - .034f, gd + 1.22f}, {px + .08f, d - .034f, gd + 1.22f}, {px + .08f, d - .034f, gd + 1.62f}, {px - .08f, d - .034f, gd + 1.62f}, M_PAINT)'); R('S.on(m, {150, 40, 34})','S.on(m, {112, 28, 28})'); R('m.tint = {44, 70, 128}; const float px','m.tint = {40, 58, 104}; const float px')
open(p,'w').write(s)
p='tools/blender/b_law.py'; t=open(p).read(); t=t.replace('(92, 136, 118)','(106, 134, 122)'); open(p,'w').write(t)
