import cv2,numpy as np
R={'tour_1068':[(60,380,100,420),(60,380,100,420)],'tour_1072':[(40,300,1020,1300),(40,300,1000,1300)],'tour_1076':[(40,340,1160,1340),(40,340,1160,1340)],'tour_1084':[(20,260,1360,1500),(20,260,1360,1500)],'drone1_0260':[(60,560,1000,1140),(60,560,960,1120)],'drone1_0264':[(320,640,1340,1560),(320,640,1340,1560)]}
for f,(a,b) in R.items():
    i=cv2.imread('/tmp/claude-0/s/948675706019/scratchpad/law4k/a/'+f+'.jpg'); n=i.shape[0]//2
    def q(r,o):
        p=i[o+r[0]:o+r[1],r[2]:r[3]].reshape(-1,3)[:,::-1].astype(float); l=p.mean(1); lo,hi=np.percentile(l,[60,85]); s=p[(l>=lo)&(l<=hi)].mean(0); return s.round()
    A,B=q(a,0),q(b,n); lin=lambda c:((c/255+.055)/1.055)**2.4; print(f,'film',A,'ours',B,'lin film/ours',(lin(A)/lin(B)).round(2))
