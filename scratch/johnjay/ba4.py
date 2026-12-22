from pj import *
from scipy.optimize import least_squares
import ba3
PW=ba3.PW; obs=dict(ba3.obs); T=[2.02,5.2,8.88,12.08,15.28,18.48,21.68]
obs['1662']=dict(corner=[(6.84,431,40)],arch={0:((391,160),(398.5,155),(395,152)),1:((412,158),None,None)},soff=[(0,381,155)],belt=[(6.84,436,81)])
out={}
for s,o in obs.items():
    def res(p,full=0):
        cm=[p[0],p[1],p[5],p[2],p[3],55.5,p[4]]; r=[];L=[]
        def ob(t,z,uv,cp,n): q,_=vm.project(np.array([PW(t,z)]),cm,vm.K1); d=((q[0,0]-uv[0])*cp[0],(q[0,1]-uv[1])*cp[1]); r.extend(d); L.append((n,np.round(d,1).tolist()))
        for t,u,v in o['corner']: ob(t,42 if v>60 else 50,(u,v),(1,0),'corner')
        for i,(l,rr,tt) in o['arch'].items():
            if l: ob(T[i]-.86,44.29,l,(1,.5),f'a{i}l')
            if rr: ob(T[i]+.86,44.29,rr,(1,.5),f'a{i}r')
            if tt: ob(T[i],45.15,tt,(.5,1),f'a{i}t')
        for t,u,v in o['soff']: ob(t,45.8,(u,v),(0,1),'soff')
        for t,u,v in o.get('belt',[]): ob(t,47.9,(u,v),(0,1),'belt')
        for t,u,v in o.get('ground',[]): ob(t,39.79,(u,v),(0,1),'g')
        r+=[p[4]*.7,(p[5]-(41.2 if s=='1666' else 40.2 if s=='1662' else 41.4))*(3 if s in('1666','1662') else 20)]; return L if full else np.array(r)
    g=ba3.g0.get(s,[47,-260,80,10,0]); r=least_squares(res,g+[41.2],loss='soft_l1',f_scale=1.5,x_scale=[.5,.5,1,1,1,.2],max_nfev=300); p=r.x; out[s]=[float(v) for v in (p[0],p[1],p[5],p[2],p[3],55.5,p[4])]; print(s,round(r.cost,1),np.round(out[s],2).tolist(),[l for l in res(p,1) if max(map(abs,l[1]))>3])
json.dump(out,open('ba4.json','w'))
gm=lambda r:(((r/255.)**.6)*255).astype(np.uint8)
for s in out: r=rect(pic(s),out[s],(55.10,-237.40),np.radians(-90.2),24,39,60,40); cv2.imwrite(f'RW_{s}.jpg',grid(gm(r),40,60,1))
