import time,sys; t0=time.time()
from prev import *
import types; sys.argv=['x','--','/tmp']
import figurelib
src=open('/home/user/columbiauniversityopus66/.claude/worktrees/agent-a2d57a06d48bf86c0/tools/blender/alma.py').read().split('if __name__')[0]
A_=types.ModuleType('al'); A_.__file__='/home/user/columbiauniversityopus66/.claude/worktrees/agent-a2d57a06d48bf86c0/tools/blender/alma.py'; sys.modules['al']=A_; exec(compile(src,'alma.py','exec'),A_.__dict__)
class FM:                    # collects leaves as points
    def __init__(s): s.P=[];s.N=[]
    def grid(s,P,cu=False,cv=False,flip=False):
        P=np.asarray(P,float); 
        for i in range(P.shape[0]-1):
            for j in range(P.shape[1]):
                a,b,c,d=P[i,j],P[i+1,j],P[i+1,(j+1)%P.shape[1]],P[i,(j+1)%P.shape[1]]; n=np.cross(b-a,d-a); n/=np.linalg.norm(n)+1e-12
                for u in np.linspace(0,1,14):
                    for v in np.linspace(0,1,8): s.P.append((a*(1-u)+b*u)*(1-v)+(d*(1-u)+c*u)*v); s.N.append(n)
    def tube(s,C,r,seg,**k):
        C=np.asarray(C); 
        for i in range(len(C)-1):
            for u in np.linspace(0,1,10): 
                for a in np.linspace(0,6.28,10): o=np.array([math.cos(a),math.sin(a),0]); s.P.append(C[i]*(1-u)+C[i+1]*u+o*.006); s.N.append(o)
    def ball(s,c,r,*a):
        for a in np.linspace(0,6.28,12):
            for b in np.linspace(-1.5,1.5,8): o=np.array([math.cos(a)*math.cos(b),math.sin(a)*math.cos(b),math.sin(b)]); s.P.append(np.array(c)+o*r); s.N.append(o)
    def surf(s,k=.35): P=np.array(s.P);N=np.array(s.N); return [(P,N,np.ones(len(P))*.8,np.ones((len(P),3))*k),(P,-N,np.ones(len(P))*.8,np.ones((len(P),3))*k)]
def headvol(h=.0024):
    c=A_.HT; G=Grid(c+V(-.205,-.20,-.13),c+V(.205,.25,.42),h); A_.alma_head(G); return G
def old(G):
    m=src.split('if parts in ("all", "head"):')[1].split('put(G.mesh("head"')[0]; m='\n'.join(l[8:] if l.startswith('        ') else l for l in m.split('\n')); m=m.split('G = Grid(',1)[0]+m.split('.0024);',1)[1]; ns=dict(A_.__dict__); ns['G']=G; exec(m,ns)
if __name__=='__main__':
    G=headvol(); S=[surf(G)]; f=FM(); A_.wreath(f,0); S+=f.surf(); shot.h=.0024; print('vol',time.time()-t0); H=A_.HT; R='/tmp/claude-0/s/948675706019/scratchpad/refvid/alumni/'; c=H+V(0,0,.14)
    w=520; hh=520; col=(.62,.68,.74)
    views=[(look(H+V(.22,-1.3,-.30),c,26,4),R+'f_0119.jpg',(690,260,1010,580),(.6,-.5,.7)),(look(H+V(-.92,-1.0,-.30),c,26,-3),R+'f_0110.jpg',(740,290,1080,630),(-.6,-.5,.6)),(look(H+V(0,1.3,.10),c,27),R+'f_0113.jpg',(770,260,1130,620),(.2,.5,.8))]
    o=[]
    for cam,p,b,sun in views: o.append(np.vstack([crop(p,b,w,hh),shot(S,cam,w,hh,sun,col=col)]))
    cv2.imwrite('alh.jpg',np.hstack(o)); print(time.time()-t0)
