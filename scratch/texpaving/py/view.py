"""view.py OUT.jpg SECS [old] : the ground of the walk seen from the film's own cameras through the lab, next to the film"""
import sys,os,numpy as np,cv2; sys.path.insert(0,sys.path[0]); from lab import *; import json; from seemap import load,tris
sys.path.insert(0,'/home/user/columbiauniversityopus66/tools'); import video_match as v
X=S+'texpaving/'; P=json.load(open(S+'poses_pool.json')); w,h=960,540
def mk(tex=X+'tex/',edge=True,gloss=[7],**k):
    L=Lab(tex=tex,gloss=gloss,**k)
    if edge:
        x0,y0,s,m=load(); e=L.g.texture((m.shape[1],m.shape[0]),4,m.tobytes(),dtype='u2'); e.filter=(moderngl.NEAREST,)*2; L.edge=e; L.edgeR=(x0,y0,1/s,0)
    return L
T=tris(); TT=[('M_HERRINGBONE',T['brick']),('M_DECKBRICK',T['deckbrick']),('M_TANPAVER',T['tanpaver']),('M_PAVER',np.concatenate([T['bluestone'],T['pupinpav']]))]
def film(sec,up=1.5): i=cv2.imread(S+f'all/f_{sec//2+1:04d}.jpg'); return cv2.resize(v.undistort(i,v.FOV,v.K1),(w,h),interpolation=cv2.INTER_CUBIC)
def ours(L,sec,n=6): o=L.shot(P[str(sec)],[],w,h,n=n,tri=TT); return o
if __name__=='__main__':
    L=mk(); R=[]
    for s in map(int,sys.argv[2].split(',')):
        o=ours(L,s); f=film(s); m=cv2.resize(cv2.imread(S+f'full/{s:04d}.png'),(w,h)) if os.path.exists(S+f'full/{s:04d}.png') else f*0; R.append(np.hstack([f,o,m])); cv2.putText(R[-1],str(s),(8,30),0,1,(0,255,255),2)
    cv2.imwrite(sys.argv[1],np.vstack(R),[1,92])
