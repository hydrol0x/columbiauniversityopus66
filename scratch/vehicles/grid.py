# film frames with a world grid on the carriageway: python3 grid.py out.jpg sec,sec cols scale
import sys,json,numpy as np,cv2,re,importlib.util
W='/home/user/columbiauniversityopus66/.claude/worktrees/agent-a8603a64798d56e99'; V=__file__.rsplit('/',1)[0]
src=open(V+'/mk.py').read(); HAND=eval(re.search(r'^HAND=(.*)$',src,re.M).group(1)); P=json.load(open(W+'/poses_mine.json'))
def cam(s): return P.get(str(s)) or HAND[s]
def basis(c):
    y,p,r=np.radians(c[3]),np.radians(c[4]),np.radians(c[6] if len(c)>6 else 0); f=np.array([np.cos(y)*np.cos(p),np.sin(y)*np.cos(p),np.sin(p)]); R=np.array([np.sin(y),-np.cos(y),0]); U=np.cross(R,f)
    return f,np.cos(r)*R-np.sin(r)*U,np.cos(r)*U+np.sin(r)*R
def proj(X,c,w,h):
    f,R,U=basis(c); d=np.asarray(X,float)-np.array(c[:3]); z=d@f; F=h/2/np.tan(np.radians(c[5])/2); a=d@R/np.maximum(z,1e-3); b=-(d@U)/np.maximum(z,1e-3); q=np.minimum(a*a+b*b,2.); k=1-.08*q+.01*q*q; return np.stack([w/2+F*a*k,h/2+F*b*k,z],-1)
if __name__=='__main__':
    secs=[int(a) for a in sys.argv[2].split(',')]; cols=int(sys.argv[3]); w=int(sys.argv[4]); h=w*9//16; T=[]
    for s in secs:
        im=cv2.resize(cv2.imread(f'{V}/../all/f_{s//2+1:04d}.jpg'),(w,h),interpolation=cv2.INTER_CUBIC); c=cam(s); zg=float(sys.argv[5]) if len(sys.argv)>5 else c[2]-1.8
        def line(a,b,col,txt=None):
            q=proj(np.linspace(a,b,60),c,w,h); done=False
            for i in range(59):
                if q[i,2]>.6 and q[i+1,2]>.6 and abs(q[i,:2]).max()<4000 and abs(q[i+1,:2]).max()<4000:
                    cv2.line(im,tuple(int(v) for v in q[i,:2]),tuple(int(v) for v in q[i+1,:2]),col,1,cv2.LINE_AA)
                    if txt and not done and 0<q[i,0]<w-20 and 10<q[i,1]<h: cv2.putText(im,txt,(int(q[i,0]),int(q[i,1])),0,.38,col,1,cv2.LINE_AA); done=True
        y0=round(c[1]/5)*5
        for y in range(y0-60,y0+65,5): line([-156.3,y,zg],[-144.6,y,zg],(0,255,255),str(y)); line([-137.2,y,zg],[-125.4,y,zg],(0,255,0),str(y))
        for x in (-156.3,-153.9,-144.6,-137.2,-127.8,-125.4): line([x,c[1]-60,zg],[x,c[1]+60,zg],(255,160,0),str(x))
        cv2.putText(im,str(s),(8,22),0,.7,(0,0,255),2); T.append(im)
    while len(T)%cols: T.append(np.zeros_like(T[0]))
    cv2.imwrite(sys.argv[1],np.vstack([np.hstack(T[i:i+cols]) for i in range(0,len(T),cols)]),[1,88])
