# tri.py OUT KEYNAME x y w h [W]: film | old | new at the same crop (4K pixels), side by side or stacked
import sys,cv2,numpy as np,os
sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/cepsr/ba'); a=sys.argv[1:]; sys.argv=['x']; import cam as C
out,k,(x,y,w,h)=a[0],a[1],map(int,a[2:6]); new=a[6] if len(a)>6 else 'n2'; S='/tmp/claude-0/s/948675706019/scratchpad/cepsr/'
cache=S+'filmc/'; os.makedirs(cache,exist_ok=True); f=cache+k+'.jpg'
if not os.path.exists(f):
    import rendlib; cv2.imwrite(f,rendlib.film(k),[1,95])
P=[cv2.imread(f)]+[cv2.imread(S+d+'/raw/'+k+'.jpg') for d in (['old',new] if new!='only' else [])]
P=[cv2.resize(p,(3840,2160)) if p.shape[1]!=3840 else p for p in P if p is not None]; P=[p[y:y+h,x:x+w] for p in P]; b=np.zeros((h,10,3),np.uint8); v=np.zeros((10,w,3),np.uint8)
g=np.hstack([q for p in P for q in (p,b)][:-1]) if h>=w*.8 else np.vstack([q for p in P for q in (p,v)][:-1]); s=min(1,float(os.environ.get("MX","1900"))/max(g.shape)); g=cv2.resize(g,None,fx=s,fy=s,interpolation=cv2.INTER_AREA) if s<1 else g; cv2.imwrite(S+out,g,[1,90])
