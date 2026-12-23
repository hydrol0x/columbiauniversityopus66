import json,cv2,numpy as np
S='/tmp/claude-0/s/948675706019/scratchpad/ownphotos/'; L=json.load(open(S+'list.json')); st=np.array([.255,.222,.185])
lin=lambda c:np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
def box(i,b,mode):
    a=cv2.imread(S+'img/'+L[i][1]); h,w=a.shape[:2]; s=790/max(w,h*790/520); b=[int(v/s) for v in b]; q=lin(cv2.resize(a[b[1]:b[3],b[0]:b[2]],None,fx=.25,fy=.25,interpolation=cv2.INTER_AREA).reshape(-1,3)[:,::-1]/255.); l=q.mean(1); q=q[(l>np.percentile(l,10))&(l<np.percentile(l,97))]
    g=q[:,1]/q[:,0]
    if mode=='all': return np.median(q,0)
    if mode=='brick': k=g<np.percentile(g,30); return np.median(q[k],0)
    l=q.mean(1); return np.median(q[l>np.percentile(l,75)],0)
T=[(1,'paving','Low wall',(470,380,640,500),'all',(10,150,70,180),'stone'),(1,'Kent brick','own stone',(380,190,480,240),'brick',(380,190,480,240),'stone'),(8,'Earl brick','own columns',(450,120,485,180),'brick',(580,120,610,230),'stone'),(51,'hall brick','own stone',(180,100,235,150),'brick',(250,120,285,200),'stone'),(51,'wet paving','own stone',(90,450,270,510),'all',(250,120,285,200),'stone'),(53,'Extension brick','Havemeyer stone',(100,40,145,140),'brick',(48,30,85,200),'stone'),(57,'Hamilton brick','own stone',(500,170,590,270),'brick',(500,170,590,270),'stone'),(58,'Hamilton brick','own stone',(680,100,785,340),'brick',(680,100,785,340),'stone'),(58,'Hartley brick','own stone',(280,160,480,320),'brick',(280,160,480,320),'stone'),(63,'Hamilton brick','own stone',(570,120,690,200),'brick',(570,120,690,200),'stone'),(72,'plaza brick','own granite',(180,350,330,440),'brick',(180,350,330,440),'stone'),(72,'hall brick','own stone',(600,60,785,200),'brick',(600,60,785,200),'stone')]
for i,n,sn,b1,m1,b2,m2 in T:
    a,b=box(i,b1,m1),box(i,b2,m2); c=a/b*st; print('photo %2d %-16s against %-16s  raw %s  as albedo %.3f %.3f %.3f  g %.2f b %.2f'%(i,n,sn,(a/a.max()).round(2),*c,c[1]/c[0],c[2]/c[1]))
