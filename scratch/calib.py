import pickle,sys,os,math; sys.path.insert(0,'/home/user/columbiauniversityopus66/tools'); from video_match import *
from scipy.optimize import least_squares
S='/tmp/claude-0/s/948675706019/scratchpad/'; D={}
for k in (0,1): D.update(pickle.load(open(S+'poses%d.pkl'%k,'rb')))
use=[s for s in sorted(D) if D[s].get('P') is not None and D[s]['inl']>80]; print(use)
def proj(P,c,L):
    f,k1,k2,asp,cx,cy=L; q=(P-c[:3])@basis(c[3],c[4],c[5]).T; z=np.maximum(q[:,2],.1); x=q[:,0]/z; y=q[:,1]/z; r2=x*x+y*y; d=1+k1*r2+k2*r2*r2; return np.stack([x*d*f*asp+W/2+cx,y*d*f+H/2+cy],1)
g={s:D[s]['at'][2] for s in use}
def run(L0,mask,keep=None):
    x0=[*L0]; 
    for s in use: c=D[s]['cam']; x0+=[*c[:5],c[6]]
    x0=np.array(x0,float); sc=np.array([300,.1,.1,.02,3,3]+[1,1,.3,1,1,.5]*len(use)); fr=np.array(mask+[1]*(6*len(use)),bool)
    def res(v):
        x=x0.copy(); x[fr]=v*sc[fr]; o=[]
        for i,s in enumerate(use):
            q=D[s]; c=x[6+6*i:12+6*i]; r=(proj(q['P'],c,x[:6])-q['uv']); n=np.sqrt((r**2).sum(1)); w=np.sqrt(np.log1p((n/4)**2))*4/np.maximum(n,1e-6)/math.sqrt(len(n))*10; o.append((r*w[:,None]).ravel()); o.append([(c[2]-hg[s]-1.6)/.25*3])
        return np.concatenate(o)
    r=least_squares(res,x0[fr]/sc[fr],method='trf',max_nfev=60); x=x0.copy(); x[fr]=r.x*sc[fr]; return x,r.cost
hg=pickle.load(open(S+'ground.pkl','rb')) if os.path.exists(S+'ground.pkl') else {}
for s in use: hg.setdefault(s,D[s]['ground'] if 'ground' in D[s] else D[s]['at'][2]-1.6)
for mask in ([1,1,0,0,0,0],[1,1,1,0,0,0],[1,1,1,1,0,0],[1,1,1,1,1,1]):
    x,c=run([300,-.07,0,1,0,0],mask); print(mask,'cost %.1f'%c,'f %.1f vfov %.2f k1 %.4f k2 %.4f aspect %.4f c %.1f %.1f'%(x[0],2*math.degrees(math.atan(180/x[0])),*x[1:6]))
    for i,s in enumerate(use): q=D[s]; r=np.linalg.norm(proj(q['P'],x[6+6*i:12+6*i],x[:6])-q['uv'],axis=1); print('   ',s,np.round(x[6+6*i:12+6*i],2),'eye %.2f med %.2f <3px %d of %d'%(x[8+6*i]-hg[s],np.median(r),(r<3).sum(),len(r)))
