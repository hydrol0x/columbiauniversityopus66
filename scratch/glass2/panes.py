import sys,numpy as np,cv2; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/glass2'); sys.argv=[sys.argv[0]]
import stat_ as T
T.pm=40; r=T.rect(T.F.film(*T.F.view('tour:526')),'tour:526',3840); lab=cv2.cvtColor(r.astype(np.float32)/255,cv2.COLOR_BGR2LAB); H=r.shape[0]; TH=2.84; rows=[]; v=r.copy(); info={}
for i in range(13,-1,-1):
    s=''
    for k in range(21):
        a=T.c0+1.645*(k-1) if k else 0; b=T.c0+1.645*k; y0=H-int((i+1)*TH*40)+int(.30*40)-0; y1=H-int(i*TH*40)-int(.14*40)
        p=np.median(lab[y0:y1,int((a+.3)*40):int((b-.3)*40),0],1); p=cv2.GaussianBlur(p[:,None],(1,5),0)[:,0]; n=len(p); best=(0,None)
        for c in range(6,n-5):
            u,d=np.median(p[:c]),np.median(p[c:])
            g=(u-d)*min(1,min(c,n-c)/14)
            e=np.abs(p[:c]-u).mean()+np.abs(p[c:]-d).mean()
            q=np.abs(p-np.median(p)).sum()-np.abs(p[:c]-u).sum()-np.abs(p[c:]-d).sum()
            if u-d>5 and q>best[0]: best=(q,c,u,d)
        m=np.median(p); info[i,k]=(best,m)
        if best[1]: o=1-best[1]/n; s+=str(min(8,max(1,round(o*10)))); y=y0+best[1]; cv2.line(v,(int((a+.2)*40),y),(int((b-.2)*40),y),(0,0,255),2); m=best[2]
        else: s+='?'
        cv2.putText(v,'%d'%m,(int((a+.4)*40),y0+30),0,.7,(0,255,255),1)
    rows.insert(0,s)
for i in range(14): print(i,rows[i])
cv2.imwrite(T.S+'panes.jpg',v)
