import place; from place import *
W=[l.split() for l in open('where2.txt')]; WP=np.array([[float(t) for t in w[1:4]] for w in W]); g0=place.gz
def gz2(x,y):
    d=np.hypot(WP[:,0]-x,WP[:,1]-y); i=d.argmin(); return float(WP[i,2]) if d[i]<4 and WP[i,2]<47.7 else g0(x,y)
place.gz=gz2
if __name__=='__main__':
    K={'cu_bench':'S2','cu_bench3':'S3','cu_strap_bench':'MB','cu_strap_long':'ML','cu_pew_n':'PW','cu_pew_s':'PW','cu_wall_seat':'LB','cu_slab_bench':'SL','cu_butler_bench':'BB'}
    KIND['S2']=(2.44,.70,.49); KIND['S3']=(4.0,.68,.49); KIND['MB']=(1.83,.7,.88)
    for w in W:
        if w[0] not in K: continue
        x,y,z=map(float,w[1:4]); yaw=float(w[5]); 
        for df in ((0,1) if w[0]=='cu_bench3' else (0,)):
            r=fit((x,y,yaw),K[w[0]],gates=(1.1,.7,.45),dimfree=bool(df))
            if not r: print(w[0],x,y,'-'); continue
            rt=[t for t in r['A'] if t[0]=='tour']; dx,dy=r['x']-x,r['y']-y
            print(f"{w[0]:15s} {x:8.2f} {y:8.2f} {yaw:5.0f} -> {r['x']:8.2f} {r['y']:8.2f}  d {dx:5.2f} {dy:5.2f}{' *' if math.hypot(dx,dy)>.45 else '  '} n{r['n']} t{len(rt)} rms {r['rms']:.1f} {[round(float(t),2) for t in r['dim']] if df else ''}")
