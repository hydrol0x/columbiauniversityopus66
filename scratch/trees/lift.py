"""heroes: traced limbs -> src/tree_shapes.h"""
import sys; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/trees')
from geo import *
SH=[]
class Hero:
    def __init__(h,id,x,y,habit,dbh,height,R,base,cx=0,cy=0): h.a=(id,x,y,habit,dbh,height,R,base,cx,cy); h.x,h.y=x,y; h.z=gz(x,y); h.L=[]; SH.append(h)
    def view(h,s,shift=(0,0)): h.s=float(s); h.sh=shift; h.o=None; return h      # frame used by the limbs that follow; shift: pixels by which the pose misses this trunk
    def p(h,u,v,dz=0.):
        C,R,_=PS[h.s]; f=np.array([R[2][0],R[2][1]]); f/=np.linalg.norm(f); o,d=ray(h.s,u+h.sh[0],v+h.sh[1]); t=((np.array([h.x,h.y])-o[:2])@f+dz)/(d[:2]@f); return o+d*t,t
    def limb(h,w0,w1,pts,m=None):
        """w0, w1: thickness in pixels at both ends (or m=(d0,d1) metres); pts: (u, v[, metres behind the trunk])"""
        q=[h.p(*a) for a in pts]; C,R,_=PS[h.s]; zz=[float((p-C)@R[2]) for p,_ in q]; P=[p-[h.x,h.y,h.z] for p,_ in q]; h.o=P[0]+[0,0,.06] if h.o is None else h.o; P=[a-h.o for a in P]; r=(w0*zz[0]/F/2,w1*zz[-1]/F/2) if m is None else (m[0]/2,m[1]/2); h.L.append((r,P)); return h
    def raw(h,d0,d1,pts): h.L.append(((d0/2,d1/2),[np.array(p,float) for p in pts])); return h
    def up(h,dz):
        for r,P in h.L:
            for p in P:
                if p[2]>.3: p[2]+=dz
        return h
    def line(h):
        i,x,y,hb,dbh,ht,R,base,cx,cy=h.a; t=' '.join('%.3g %.3g %s;'%(r[0],r[1],' '.join('%g %g %g'%tuple(np.round(p,2)) for p in P)) for r,P in h.L); return '    {"%s", %gf, %gf, "%s", %gf, %gf, %gf, %gf, %gf, %gf,\n     "%s"},\n'%(i,x,y,hb,dbh,ht,R,base,cx,cy,t)
HEAD='''// Trees whose trunk and main limbs were traced in the film: pixels along a limb in one solved frame, laid into the plane of the trunk, with the depth from a second frame or a guess.
// x, y: foot of the trunk; habit: bark and twigs (an id of treegrow.h); dbh: trunk diameter; height, R: height and half width of the crown, base: height of its lowest twigs, cx, cy: how far the crown's middle stands off the foot (metres).
// limbs: "r0 r1 x y z x y z ...;" metres from the foot (x east, y north); the first one is the trunk, the others start at the nearest point of an earlier one and grow on by themselves where the picture ended.
#pragma once
struct Shape { const char* id; float x, y; const char* habit; float dbh, height, R, base, cx, cy; const char* limbs; };
static const Shape kShapes[] = {
'''
def fl(v): return v
def write():
    t=HEAD
    for h in SH: t+=h.line()
    import re
    t=re.sub(r'(?<![\w.])(-?\d+)f',r'\1.0f',t)      # 6f -> 6.0f
    open(W+'/src/tree_shapes.h','w').write(t+'};\n')
def check(h):
    print(h.a[0],'z',round(h.z,2)); 
    for r,P in h.L: print('   d %.2f->%.2f'%(r[0]*2,r[1]*2),' '.join('(%.1f %.1f %.1f)'%tuple(p) for p in P))
