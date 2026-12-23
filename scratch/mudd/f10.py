import sys,json,os,math,numpy as np; sys.path.insert(0,'tools'); import video_match as V
from scipy.optimize import least_squares
f=V.focal(55.5); mx=lambda k:74.67+3.357*(k-10.5); yw=195.38
def res(p,full=0):
    c=[p[0],p[1],p[2],p[3],p[4],55.5,p[5]]; r=[]
    def line(y,z,A,B):
        A=np.array(A)/2.4;B=np.array(B)/2.4; n=np.array([A[1]-B[1],B[0]-A[0]]); n/=np.linalg.norm(n); q,_=V.project(np.array([[c[0]+4,y,z],[c[0]+25,y,z]]),c); r.extend(((q-A)@n).tolist())
    line(yw,46.2,(940,478),(1536,770)); line(196.0,50.2,(935,437),(1345,20))
    def pt(x,y,z,u,v,wv=1): q,_=V.project(np.array([[x,y,z]]),c); r.append(q[0,0]-u/2.4); r.append((q[0,1]-v/2.4)*wv)
    pt(112.28,yw,46.2,940,478,.3)
    for k,uf,vf,un,vn in ((4,1100,215,1118,195),(3,1175,125,1213,95)): pt(mx(k)+.64,yw,51.45,uf,vf); pt(mx(k)-.64,yw,51.45,un,vn)
    for k,uf,vf,un,vn in ((4,1113,545,1135,557),(5,1070,520,1080,530),(2,1340,632,1470,688)): pt(mx(k),yw,46.5,(uf+un)/2,(vf+vn)/2,.5)
    pt(mx(3),yw,46.24,(1187+1230)/2,601,.5); r.append(p[5]*.2); r.append((p[2]-47.85)*1); return np.array(r)
s=least_squares(res,[40.5,198.2,47.85,9.7,2.1,1.0],loss='soft_l1',f_scale=2); p=s.x; c=[p[0],p[1],p[2],p[3],p[4],55.5,p[5]]; print(np.round(c,2)); print(np.round(s.fun,1).tolist())
def hit(u,v,y):
    d=np.array([(u/2.4-320)/f,(v/2.4-180)/f,1])@V.basis(c[3],c[4],c[6]); t=(y-c[1])/d[1]; q=np.array(c[:3])+d*t; return round(float(q[0]),2),round(float(q[2]),2)
def hitz(u,v,z):
    d=np.array([(u/2.4-320)/f,(v/2.4-180)/f,1])@V.basis(c[3],c[4],c[6]); t=(z-c[2])/d[2]; q=np.array(c[:3])+d*t; return round(float(q[0]),2),round(float(q[1]),2)
for n,u,v,y in [('wide far bot',1340,632,yw),('wide near bot',1470,688,yw),('wide near top glass',1455,180,195.2),('panel near',1455,60,195.2),('transom far',1345,350,195.2),('door far bot',1187,592,yw),('door near bot',1230,610,yw),('door transom',1190,397,195.3),('door head',1190,310,195.3),('w4 far bot',1113,545,yw),('w4 near',1135,557,yw),('lamp',1187,263,195.5),('floodlamp',1455,250,195.7)]: print(n,hit(u,v,y),end=' | ')
print(); print('cap outer near',[hitz(u,v,47.16) for u,v in ((560,840),(770,560))],'cap inner',[hitz(u,v,47.16) for u,v in ((850,615),(800,790),(870,540))],'rail',[hitz(u,v,47.3) for u,v in ((895,480),(845,863),(880,640))])
K=json.load(open(os.environ['POSES'])); K['616']=np.round(c,3).tolist(); json.dump(K,open(os.environ['POSES'],'w'),indent=0)
