from ship import *; from ship import _body
c=corners(); N=Bin(FA+'face.bin'); g=G()
g.become(g.V0); g.look={}; A.wake(g); A.bite(g); eng,W,k,wh=A.join(g,g.V,_body()); g.become(g.V0); eng[(g.G['teeth']>.5)|(g.G['gums']>.5)|(g.G['tongue']>.5),0]-=.0018; v=N.r[0][0]; i=c[0]; ok=i>=0; d=np.zeros(len(v)); d[ok]=np.linalg.norm(v['p'][ok]-eng[i[ok]],axis=1)*1000
for a in (0,1,4,5): m=(v['x'][:,0]==a)&ok; print(a,m.sum(),np.percentile(d[m],[50,75,90,95,99,100]).round(3))
m=(v['x'][:,0]==0)&ok&(d>.5); print(m.sum(), np.histogram(v['p'][m][:,2],8)); 
