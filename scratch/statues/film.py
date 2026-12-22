"""lion volume seen through the film's own cameras: film.py OUT zoom n:x:y:w:h ... -> [film | film with the outline | render]"""
import sys,os

sys.path.insert(0,'/home/user/columbiauniversityopus66/.claude/worktrees/agent-a2d57a06d48bf86c0/tools/blender')
from march import *
from facetri import ray,loc,np,C
def view(G,n,x,y,w,h,z,col=None,dz=.12):
    W,H=w*z,h*z; c=loc(C[n][1]); D=np.zeros((H,W,3)); K=4   # rays on a coarse net, interpolated
    gx=np.arange(0,W+K,K); gy=np.arange(0,H+K,K); g=np.array([[loc(C[n][1]+ray(n,x+a/z,y+b/z)[1])-c for a in gx] for b in gy],np.float32); g/=np.linalg.norm(g,axis=-1,keepdims=True)
    yy,xx=np.mgrid[0:H,0:W].astype(np.float32); D=cv2.remap(g,xx/K,yy/K,cv2.INTER_LINEAR); im=cv2.imread('fr/n%06d.png'%n)[y:y+h,x:x+w]; im=cv2.resize(im,(W,H),interpolation=cv2.INTER_CUBIC)
    r,m=look(G,c+np.array([0,0,dz]),(0,0,0),W,H,rays=D,bg=im,col=col); o=im.copy(); k,_=cv2.findContours(m.astype(np.uint8),cv2.RETR_LIST,cv2.CHAIN_APPROX_NONE); cv2.drawContours(o,k,-1,(60,60,255),1); return np.hstack([im,o,r])
class Vg: pass
if __name__=='__main__':
    import b_statues as B; q=np.load('lionG.npz'); f=q['f']; G=B.Grid(q['lo'],q['lo']+float(q['h'])*(np.array(f.shape)-1)-1e-6,float(q['h'])); G.f=f; B.GRIDS.append(G); cf=lambda P,N: 1.25*(lambda c: (.8*c*c*(.3*c+.7)))(B.lion_colour(P,N,np.clip(.5+.5*G.sample(np.clip(P+N*.05,G.lo,G.lo+G.h*(G.n-1)-1e-3))/.05,.2,1)))[:,::-1]; z=int(sys.argv[2]); T=[view(G,*map(int,a.split(':')),z,col=cf) for a in sys.argv[3:]]; w=max(t.shape[1] for t in T); cv2.imwrite(sys.argv[1],np.vstack([cv2.copyMakeBorder(t,0,0,0,w-t.shape[1],cv2.BORDER_CONSTANT) for t in T]))
