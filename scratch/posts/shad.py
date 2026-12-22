# shad.py : matched filter for the shadow of a lamp post in the aerial (shaft line plus the blob of the cup); writes shad.json and an npy
import sys,os,json,numpy as np,cv2; from scipy.ndimage import map_coordinates,maximum_filter,gaussian_filter
os.chdir('/tmp/claude-0/s/948675706019/scratchpad'); src=open('crop.py').read().split('\nif __name__')[0]; src='\n'.join(l for l in src.splitlines() if not l.startswith('crop(')); A0=sys.argv; exec(src); 
QX,QY,RX,RY,p=-122,-300,122,190,12; im=np.zeros((int((RY-QY)*p),int((RX-QX)*p),3),np.uint8)
for yy in range(QY,RY,49):
    for xx in range(QX,RX,61):
        try: q=crop(xx,yy,xx+61,yy+49,p)
        except Exception: continue
        if q is not None: a=int((RY-yy-49)*p); b=int((xx-QX)*p); h,w=min(q.shape[0],im.shape[0]-a),min(q.shape[1],im.shape[1]-b); im[a:a+h,b:b+w]=q[:h,:w]
g=np.asarray(im).astype(np.float32).mean(2); print(g.shape); np.save('posts/ortho_g.npy',g)
u=np.array([-.535,.845]); n=np.array([u[1],-u[0]])
st=.2; xs=np.arange(QX+4,RX-1,st); ys=np.arange(QY+1,RY-5,st); GX,GY=np.meshgrid(xs,ys)
def at(d,o,s=g): return map_coordinates(s,[(RY-(GY+u[1]*d+n[1]*o))*p,(GX+u[0]*d+n[0]*o-QX)*p],order=1,mode='nearest')
g1=gaussian_filter(g,.08*p)
best=np.full(GX.shape,-1e9); BL=np.zeros(GX.shape)
line=0; cnt=0; L=[]
for d in np.arange(.5,4.6,.2):
    c=at(d,0,g1); s=np.minimum(at(d,.38,g1),at(d,-.38,g1)); L.append(np.clip(s-c,-12,18))
L=np.array(L); ds=np.arange(.5,4.6,.2); cum=np.cumsum(L,0)
g2=gaussian_filter(g,.12*p)
for h,name in ((3.05,'B'),(3.9,'A')):
    k=int(np.searchsorted(ds,h-.3)); mean=cum[k]/(k+1); mn=np.sort(L[:k+1],0)[:max(2,(k+1)//4)].mean(0)
    b=np.max([at(h+e,0,g2) for e in (-.2,0,.2)],0)*0+at(h,0,g2); r=np.minimum.reduce([at(h,.5,g2),at(h,-.5,g2),at(h+.7,0,g2)]); blob=np.clip(r-b,-15,25)
    R=mean+.6*mn+.35*blob; m=R>best; best[m]=R[m]; BL[m]=h
np.save('posts/shad_R.npy',best); M=maximum_filter(best,9); pk=[(float(best[j,i]),float(xs[i]),float(ys[j]),float(BL[j,i])) for j,i in zip(*np.where((best==M)&(best>9)))]; pk.sort(reverse=True); json.dump(pk,open('posts/shad.json','w')); print(len(pk)); print([tuple(round(v,1) for v in q) for q in pk[:40]])
def val(x,y): j,i=int((y-ys[0])/st),int((x-xs[0])/st); w=best[max(0,j-4):j+5,max(0,i-4):i+5]; return w.max()
for q in ((23.1,-100.4),(9,-95.9),(-10,-100.3),(-37,-114.2),(-23.3,-109.2),(36.4,-109.5),(-32.5,-128.4),(-20.9,-128.5),(19.6,-128.2),(31,-128.4),(38.1,-128.2),(-11.2,-167.6),(9.6,-167.3),(-51.3,-162.7),(50.3,-175.7),(-16.3,157),(-27,160.5),(20,-60),(0,-110),(-30,-150)): print(q,round(float(val(*q)),1))
