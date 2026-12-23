import sys
sys.argv=['x']
exec(open('/tmp/claude-0/s/948675706019/scratchpad/lewisohn/gz.py').read().split("if __name__")[0])
cr=lambda a,b:a[0]*b[1]-a[1]*b[0]
def z(x,y,names=('sidewalk','curb','road','brick','lawn','concrete','granite')):
    r=[]
    for k in names:
        for t in S[k]:
            if t[:,0].min()<=x<=t[:,0].max() and t[:,1].min()<=y<=t[:,1].max():
                a,b,c=t; A=cr(b[:2]-a[:2],c[:2]-a[:2]); p=np.array([x,y])
                if abs(A)<1e-9: continue
                u=cr(b[:2]-p,c[:2]-p)/A; v=cr(c[:2]-p,a[:2]-p)/A
                if u>=-1e-4 and v>=-1e-4 and u+v<=1.0001: r.append((k,round(float(u*a[2]+v*b[2]+(1-u-v)*c[2]),3)))
    return r
if __name__=='__main__':
    for y in (-62,-50,-39,-28,-16.5,-14,-8,-2,1,4,10,17): print(y,z(-119,y),z(-124.8,y))
