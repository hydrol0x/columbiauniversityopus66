# cal.py PREFIX : mean and quartiles of film and ours over the same stretch of steps
import cv2,numpy as np,sys
D='/tmp/claude-0/s/948675706019/scratchpad/steps4k/'; P=sys.argv[1]
def lin(i): return (i[:,:,::-1]/255.)**2.2
R={'low216':(0,[(400,480,1400,1000)]),'low222':(1,[(0,330,1000,1090)]),'low226':(0,[(0,330,1500,1090)]),'pl190':(0,[(0,60,1300,470)]),'sl166':(0,[(300,300,650,690)]),'ur380':(1,None),'kent':(0,None)}
for n,(v,bs) in R.items():
    i=cv2.imread(D+P+n+'.jpg')
    if i is None or bs is None: continue
    i=lin(i); H,W=i.shape[:2]; f,o=(i[:H//2],i[H//2:]) if v else (i[:,:W//2],i[:,W//2:])
    for b in bs:
        q=[]
        for a in (f,o):
            p=cv2.GaussianBlur(a.astype(np.float32),(0,0),2)[b[1]:b[3],b[0]:b[2]].reshape(-1,3); l=p.mean(1); s=np.argsort(l); k=len(s); q.append([p[s[int(k*u):int(k*w)]].mean(0) for u,w in ((.05,.3),(.3,.7),(.7,.95))])
        for nm,a,c in zip(('dark','mid','light'),q[0],q[1]): print('%-7s %-5s film %s r/g %.2f g/b %.2f | ours %s r/g %.2f g/b %.2f | ratio %s'%(n,nm,a.round(3),a[0]/a[1],a[1]/a[2],c.round(3),c[0]/c[1],c[1]/c[2],(a/c).round(2)))
