# contrast of flat stone in 4K crops (film | ours): k4.py DIR ; boxes are full-size picture coordinates in the film half and in our half
import cv2,numpy as np,sys
D=sys.argv[1]; B=(1,2,4,8,16)
BX={'jj1504':[((520,240,170,200),(1490,400,200,160)),((520,480,190,220),(1690,500,190,150)),((60,480,110,180),(1370,590,110,170))],
 'kent1244':[((330,640,450,190),(1880,530,420,100)),((90,300,260,110),(1450,220,220,100))],
 'low334':[((40,790,380,330),(1700,840,350,250)),((1000,60,280,270),(1700,300,330,60))],
 'jour1888':[((490,240,200,60),(1410,250,80,50)),((250,560,300,50),(1180,560,300,50))],
 'phil976':[((700,100,80,450),(2120,100,70,400)),((400,300,60,30),(1220,250,40,250))],
 'low216':[((230,260,70,400),(1590,330,60,350))]}
R=[]
for n,L in BX.items():
    i=cv2.imread(f'{D}/{n}.jpg'); 
    if i is None: continue
    l=np.log(cv2.cvtColor(i,cv2.COLOR_BGR2GRAY).astype(np.float32)/255.+.01); lab=cv2.cvtColor(i.astype(np.float32)/255.,cv2.COLOR_BGR2LAB)
    for f,o in L:
        q=[]
        for x,y,w,h in (f,o):
            p=l[y:y+h,x:x+w]; c=lab[y:y+h,x:x+w].reshape(-1,3); q.append(([float((cv2.GaussianBlur(p,(0,0),a)-cv2.GaussianBlur(p,(0,0),2*a)).std()) for a in B],np.median(c,0),c[:,1].std(),c[:,2].std()))
        print(f'{n:9s} film',np.round(q[0][0],4),'Lab',q[0][1].round(1),'| ours',np.round(q[1][0],4),'Lab',q[1][1].round(1),'| ratio',np.round(np.array(q[1][0])/q[0][0],2)); R.append(np.array(q[1][0])/q[0][0])
print('median ratio',np.median(R,0).round(2))
