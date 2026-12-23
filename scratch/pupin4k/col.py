"""col.py TAG KEY...: linear colour of the same world patches in film and render, ratio film/ours; median over patches, ratios also relative to grey exposure (stone)"""
import cv2,numpy as np,sys
D='/tmp/claude-0/s/948675706019/scratchpad/pupin4k/'; sys.path.insert(0,D); import cam as C
lin=lambda c:np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
YS,YM=179.82,182.90; EC=[-46.18+2.885*i for i in range(4)]; EC=[-46.23,-43.35,-40.47,-37.6]; MC=[]
import re,subprocess
P={}
def q(n,x0,x1,z0,z1,y): P.setdefault(n,[]).append([(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1)])
ROW=[51.1,54.62,58.12,61.62,65.1]
for i in range(3):
    a,b=EC[i]+.76+.25,EC[i+1]-.76-.25
    for r in ROW: q('brick',a,b,r+.3,r+1.9,YS)
    q('brickA',a+.15,b-.15,72.0,72.9,YS); q('brickA',a+.35,b-.35,76.3,77.4,YS)
for z in np.arange(52,66,1.6): q('strip',-48.5,-47.7,z,z+1.2,YS-.1); q('strip',-36.1,-35.3,z,z+1.2,YS-.1)
for x in EC: q('panel',x-.6,x+.6,71.15,71.55,YS+.17)
q('blind',EC[3]-.55,EC[3]+.55,66.4,67.1,YS+.25); q('blind',EC[2]-.55,EC[2]+.55,62.9,63.6,YS+.25); q('blind',EC[3]-.55,EC[3]+.55,62.9,63.6,YS+.25); q('blind',EC[1]-.6,EC[1]+.6,70.0,70.6,YS+.25); q('blind',EC[2]-.6,EC[2]+.6,70.0,70.6,YS+.25)
for x in EC[:3]: q('belt',x,x+2,68.0,68.3,YS-.2)
q('gutter',-47,-37,78.95,79.3,YS-.75); q('crest',-47,-42,79.5,79.8,YS-.7)
th=np.linspace(0,1,1)
def run(tag,ks):
    T={}
    for k in ks:
        a=C.img(k); b=cv2.imread(D+f'o_{tag}_{k.replace(":","_")}.jpg'); c=C.cam(k)
        if b.shape!=a.shape: b=cv2.resize(b,(a.shape[1],a.shape[0]))
        print(k)
        for n,L in P.items():
            fa,fb=[],[]
            for r in L:
                uv,z=C.project(np.array(r),c)
                if (z<1).any() or (uv<8).any() or (uv[:,0]>3830).any() or (uv[:,1]>2150).any(): continue
                m=np.zeros(a.shape[:2],np.uint8); cv2.fillConvexPoly(m,np.int32(np.round(uv)),1); 
                if m.sum()<30: continue
                fa.append(np.median(lin(a[m>0][:,::-1]/255.),0)); fb.append(np.median(lin(b[m>0][:,::-1]/255.),0))
            if fa: A,B=np.median(fa,0),np.median(fb,0); print('  %-7s film %s ours %s ratio %s'%(n,np.round(A,3),np.round(B,3),np.round(A/B,2)),len(fa)); T.setdefault(n,[]).append(A/B)
    print('MEDIAN'); s=np.median(T['strip'],0)
    for n in T: m=np.median(T[n],0); print('  %-7s %s  rel. to strip %s'%(n,np.round(m,2),np.round(m/s,2)))
run(sys.argv[1],sys.argv[2:])
