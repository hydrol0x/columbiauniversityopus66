import sys,json; sys.path.insert(0,'tools'); import video_match as V, numpy as np, math
from scipy.optimize import least_squares
mx=lambda k:74.67+3.357*(k-10.5); yS=173.42; S=[51.45,55.15,58.85,62.5]; C=np.array([44.0,172.5]); R=7.75
def sol(row,a=0,c0=(30,158,47.85,45,2,55.5,0)):
    P=[];U=[]
    def A(x,y,z,u,v): P.append((x,y,z)); U.append((u/2.4,v/2.4))
    s1,s2=S[row],S[row+1]
    A(mx(a)-.64,yS,s1+1.85,300,98); A(mx(a)+.64,yS,s1+1.85,372,106); A(mx(a)-.64,yS,s2,308,2); A(mx(a)+.64,yS,s2,380,20)
    A(mx(a+1)-.64,yS,s2,472,62); A(mx(a+1)+.64,yS,s2,528,76); A(mx(a+2)-.64,yS,s2,601,112); A(mx(a+2)+.64,yS,s2,640,122); A(mx(a+2)-.64,yS,s2+1.85,601,33); A(mx(a+2)+.64,yS,s2+1.85,640,43); A(mx(a+3)-.64,yS,s2,700,147); A(mx(a+3)+.64,yS,s2,731,155); A(mx(a+3)-.64,yS,s2+1.85,700,80); A(mx(a+3)+.64,yS,s2+1.85,731,90)
    P=np.array(P); U=np.array(U); c0=np.array(c0,float); idx=[0,1,2,3,4,6]
    f=V.focal(55.5)
    def sil(c):
        d=C-c[:2]; D=np.hypot(*d); th=math.atan2(d[1],d[0]); al=math.asin(min(.999,R/D)); r=[]
        for s,u,z in ((1,197,47.85),(-1,918,47.85)):
            t=th+s*al; L=math.sqrt(max(D*D-R*R,.01)); q,_=V.project(np.array([[c[0]+L*math.cos(t),c[1]+L*math.sin(t),z]]),c); r.append(q[0,0]-u/2.4)
        n=C-d/D*R; q,_=V.project(np.array([[n[0],n[1],46.25]]),c); r.append(q[0,1]-553/2.4)
        return r
    def F(p):
        c=c0.copy(); c[idx]=p; q,z=V.project(P,c); return np.concatenate([(q-U).ravel(),np.array(sil(c))*2,[(c[2]-47.85)*60,c[6]]])
    s=least_squares(F,c0[idx],loss='soft_l1',f_scale=3); c=c0.copy(); c[idx]=s.x; r=F(s.x); print('row',row,'k',a,np.round(c,2),'rms %.1f'%np.sqrt((r**2).mean()),'sil',np.round(sil(c),1)); print(np.round(r[:28].reshape(-1,2),1).tolist())
    def cyl(u,v):
        d=(np.array([(u/2.4-320)/f,(v/2.4-180)/f,1])@V.basis(c[3],c[4],c[6])); o=c[:3]; A=d[0]**2+d[1]**2; e=o[:2]-C; B=2*(e@d[:2]); K=e@e-R*R; D=B*B-4*A*K
        if D<0: return None
        t=(-B-math.sqrt(D))/(2*A); p=o+d*t; return round(math.degrees(math.atan2(p[1]-C[1],p[0]-C[0]))%360,1),round(float(p[2]),2)
    for n,u,v in [('nL',200,345),('nR',227,340),('b1 TL',262,336),('b1 TR',458,328),('b1 BL',262,530),('w1 UL',315,243),('w1 LR',368,310),('m',308,370),('m',342,370),('m',380,370),('b2 TL',531,330),('b2 TR',768,340),('w2 UL',622,243),('w2 LR',691,315),('m',614,370),('m',652,370),('m',697,370),('b3 TL',820,348),('b3 TR',912,350),('w3 UL',868,280),('w3 LR',893,337),('rim',300,150),('rim',450,142),('rim',700,155),('rim',860,190),('base',500,552),('pier top',500,518)]: print(n,cyl(u,v),end=' | ')
    print(); return c
for row in (0,1): 
    c=sol(row); json.dump(c.tolist(),open(f'/tmp/claude-0/s/948675706019/scratchpad/mudd/c584_{row}.json','w'))
