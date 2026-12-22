from pj import *
from scipy.optimize import least_squares
Xc=86.15; yN=lambda X:-244.45+(117.23-X)*(.21/62.15)
# columns as offsets from the axis (positive = east): unknown symmetric
cols=['C2','C1','B3','B2','B1','E1','E2','E3','E4','E5','E6']; ini=dict(C2=1.25,C1=3.7,B3=6.7,B2=9.1,B1=11.6,E1=14.8,E2=17.4,E3=19.8,E4=22.2,E5=24.6,E6=27.2)
W1532=dict(B1=[(135,275),(146,242),(157,211),(165,185),(175,162),(182,141),(189,122),(194,106)],B2=[(167,283),(177,250),(185,218),(192,192),(200,169),(206,148.5),(212,130),(217,114)],B3=[None,(205,256),(213,226),(219,200),(224,177),(229,156),(234,137),(239,121)],C1=[None,(238,262),(243,233),(247,206),(251,183),(255,163),(258,145),(261.5,128)],C2=[None,(265.5,267),(269,240),(271.5,213),(274,191),(276.5,169),(278.5,150),None],
 c2=[None,(291,273),(293,243),(294,217),(296,196),(297,175),(298,157),None],c1=[None,(316,278),(316,248),(316,224),(316,202),(316,181),(317,163.5),None],b2=[None,(364,292),(361,260),(358.5,235),(357,214),(355,195)],b1=[None,None,(380,265),(378,240),(376,219),(373,200)],e1=[None,None,(415,272),(411,248),(406.5,227)],e3=[None,None,(448,280),(443,256)],e4=[None,None,(464,282),(459,262)],e5=[None,None,(478,286),(472,264),(468,245)],e6=[(505,335),(499,311),(493,290),(485,268),(479,250)])
W1528=dict(B1=[(265,97),(266,68),(267,40),(267,14)],B2=[(290,98),(291,69),(291.5,41),(292,14)],B3=[(315,98),(316,70),(317,42),(318,15)],C1=[(343,98.5),(343,70),(343.5,43),(343,15)],C2=[(368,98),(368,71),(368,43),(368,17)],c1=[None,(415,73),(414.5,46),(413,18)],b3=[(441,101),(440,75),(440,48),(437,20)],b2=[(464.5,103),(463,77),(461,51),(458,23)],b1=[(485.5,104.5),(484,79),(482,53),(480,27)],e1=[(523,108),(521,81),(518.5,55),(516,32),(513,7)],e2=[(543,109.5),(540,84),(538,58),(536,33),(533,10)],e3=[(562,110.5),(560,84),(557.5,60),(555,36),(552,12)],e4=[(580,112),(578,86),(575,60),(572,39),(569,15)],e5=[(597,114),(595,90),(592,66),(589,41)])
piers={'152':dict(p1=[(74.5,145)],p2=[(92,145),(90,190)],p3=[(115,145),(112.5,195)],p4=[(135,125),(133,150),(131,195)])}
def main():
    # params: 11 col offs, a1,a2, z1,f,z8, string,belt,eave, | cams 1528,1532,152: x,y,yaw,pitch,roll
    x0=[ini[c] for c in cols]+[5.1,13.2]+[52.3,2.95,73.6,72.2,50.3,80.8]+[95,-212,265,8,0]+[95,-214,262,25,8]+[-.4,-118.3,-89.43,5.47,.35]
    def cam(p,k,eye): q=p[19+5*k:24+5*k]; return [q[0],q[1],eye,q[2],q[3],55.5,q[4]]
    def off(p,c): 
        i=cols.index(c.upper()); return p[i] if c[0].isupper() else -p[i]
    def res(p,full=False):
        z1,f,z8,zs,zb,ze=p[13:19]; r=[];tag=[]
        def add(P3,uv,cm,w=1,t='',comp=(1,1)):
            q,_=vm.project(np.array([P3],float),cm,vm.K1); r.extend([(q[0,0]-uv[0])*w*comp[0],(q[0,1]-uv[1])*w*comp[1]]); tag.append((t,q[0]-uv))
        for k,D in ((0,W1528),(1,W1532)):
            cm=cam(p,k,39.8+1.6)
            for c,l in D.items():
                for j,uv in enumerate(l):
                    if uv is None: continue
                    X=Xc+off(p,c); add((X,yN(X),z8 if j==7 else z1+j*f),uv,cm,1,f'{k} {c} r{j+1}')
        cm=cam(p,0,41.4); add((94.02,-233.46,39.79),(298.5,232),cm,1,'blockNE'); add((77.91,-233.4,45),(536.5,150),cm,1,'blockNW',(1,0)); 
        for s,X in ((1,Xc+p[12]),(1,Xc+p[11])): pass
        for X,u,v in ((Xc+p[12],246.5,60),(Xc+p[11],330.5,70),(Xc-p[11],428,50),(Xc-p[12],498,60)): add((X,yN(X),54.5),(u,v),cm,1,'pier28',(1,0))
        cm=cam(p,1,41.4); add((94.02,-233.46,47),(180,295),cm,.5,'32blk',(1,0))
        for X,u,v,z in ((Xc+p[11],219,275,0),(Xc+p[11],247,125,0)): pass
        cm=cam(p,2,43.448); c152=np.array(P['152'])
        for i,s in ((0,1),(1,1),(3,.3),(4,.3),(2,.3)):
            pass
        q=p[29:34]; r.extend([(q[0]-c152[0])*.3,(q[1]-c152[1])*.3,(q[4]-.35)*2])
        for n,l in piers['152'].items():
            X=Xc+{'p1':p[12],'p2':p[11],'p3':-p[11],'p4':-p[12]}[n]
            for uv in l: add((X,yN(X),60),uv,cm,1,'152'+n,(1,0))
        for X,uv in ((117.23,(40,125)),(55.08,(179.5,125))): add((X,yN(X),78),uv,cm,1,'152 corner',(1,0))
        for z,u,v in ((zs,170,138.2),(zs,134,139),(zs,100,140.3),(zb,160,195.2),(zb,125,195.8),(ze,170,115.5),(ze,100,118),(ze,42,120)):
            X=117.23-(u-40)/139.5*62.15; add((X,yN(X),z),(u,v),cm,1,f'152 z',(0,1))
        for j,v in enumerate((189.5,182,174,167,160,152.3,144,136)):
            X=Xc+off(p,'e3'); add((X,yN(X),z8 if j==7 else z1+j*f),(145,v),cm,1,f'152 r{j+1}',(0,1))
        # Butler's corner in 152 keeps the azimuth honest
        r.extend([(p[14]-2.95)*.5]); return np.array(r) if not full else tag
    s=least_squares(res,x0,loss='soft_l1',f_scale=1.5,x_scale=np.maximum(np.abs(np.array(x0))*.01,.05)); p=s.x
    print('cols',{c:round(v,2) for c,v in zip(cols,p)}); print('piers',p[11:13].round(2)); print('z1 %.2f f %.3f z8 %.2f string %.2f belt %.2f eave %.2f'%tuple(p[13:19])); print('cams',p[19:].reshape(3,5).round(2).tolist()); t=res(p,True); e=[(np.linalg.norm(d),n,d.round(1).tolist()) for n,d in t]; print('rms',np.sqrt((res(p)**2).mean())); print(sorted(e,reverse=True)[:14]); json.dump(p.tolist(),open('ba.json','w'))
    K=json.load(open(W+'/poses_mine.json'))
    for k,s2 in ((0,'1528'),(1,'1532')): K[s2]=[float(v) for v in cam(p,k,41.4)]
    K['152b']=[float(v) for v in cam(p,2,43.448)]; json.dump(K,open('poses_ba.json','w'))
main()
