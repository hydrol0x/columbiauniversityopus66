import cv2,numpy as np,glob,json,sys; from multiprocessing import Pool
S='/tmp/claude-0/s/948675706019/scratchpad/'; cv2.setNumThreads(1)
def one(f):
    i=cv2.imread(f,cv2.IMREAD_REDUCED_COLOR_2)
    if i is None: return []
    h=cv2.cvtColor(i,cv2.COLOR_BGR2HSV); m=((h[...,0]>66)&(h[...,0]<92)&(h[...,1]>95)&(h[...,2]>55)).astype(np.uint8); m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((5,9),np.uint8)); n,_,st,_=cv2.connectedComponentsWithStats(m); r=[]
    for x,y,w,hh,a in st[1:]:
        if w>38 and hh>12 and 1.7<w/hh<7.5 and a>.72*w*hh:
            c=i[y:y+hh,x:x+w]; g=h[y:y+hh,x:x+w]; wh=float(((g[...,1]<110)&(g[...,2]>120)).mean())
            if .06<wh<.6: r.append((w*hh,f,int(x*2),int(y*2),int(w*2),int(hh*2),cv2.Laplacian(cv2.cvtColor(c,cv2.COLOR_BGR2GRAY),cv2.CV_64F).var()))
    return r
if __name__=='__main__':
    F=sorted(sum((glob.glob(S+f'refvid/{k}/f_*.jpg') for k in ('tour','kid','oct23')),[]))
    with Pool(6) as p: R=sum(p.map(one,F,chunksize=16),[])
    json.dump(R,open(S+'lettering/green.json','w')); print(len(F),len(R))
