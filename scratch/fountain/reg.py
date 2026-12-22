# reg.py TAG : medians of named patches, film and ours, and the factor in linear light
import cv2,numpy as np,sys; F='/tmp/claude-0/s/948675706019/scratchpad/fountain/'; tag=sys.argv[1]
R={'tour:206':{'lip top':(1300,1530,120,30),'lip low':(1300,1590,150,14),'wall':(1500,1655,150,40),'wall foot':(1500,1735,120,14),'dish':(1450,1440,-1,0),'dishR':(1800,1430,60,30),'drum':(1500,1480,90,30),'shaft':(1560,1330,60,50),'neck':(1560,1195,80,10),'under':(1500,1135,150,10),'rim':(1500,1058,150,10),'fin':(1555,1010,50,14),'corn':(1555,915,60,20),'ring':(1450,1790,150,12),'granite wall':(1080,1230,60,18),'terrace wall':(1300,1200,60,12),'lawn':(1100,1340,60,8)},
'tour:208':{'lip top':(900,2010,150,25),'lip low':(1350,1930,60,20),'dish':(1230,1570,50,50),'dishR':(1580,1620,60,40),'floor':(1080,1760,50,14),'drum':(700,1780,90,50),'shaft':(730,1420,70,80),'neck':(730,1200,90,12),'under':(700,1100,200,25),'rim':(710,968,120,10),'fin':(750,880,60,30),'corn':(755,740,70,30),'wallR':(1700,2000,40,30),'granite wall':(1100,1190,60,18),'ring':(1850,1950,40,30)},
'drone1:300':{'dish':(2480,2060,40,30),'in':(2650,1880,40,20),'in mid':(2830,1905,30,12),'rim':(2700,1950,80,8),'fin':(2762,1800,30,20),'base':(2760,1880,30,8),'corn':(2762,1740,40,15),'shaft':(2790,2060,40,40),'dishR':(2950,2060,50,30)}}
sh=int(sys.argv[2]) if len(sys.argv)>2 else 0; lin=lambda c:np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
for q,P in R.items():
    n=q.replace(':','_'); u=cv2.imread(F+f'u_{n}.jpg'); r=cv2.imread(F+f'c_{n}_{tag}.jpg')
    if r is None: continue
    for k,(x,y,w,h) in P.items():
        if w<0: continue
        a,b=[np.median(i[y-h//2:y+h//2+1,x-w//2:x+w//2].reshape(-1,3),0)[::-1] for i in (u,r)]; f=lin(a/255.)/lin(b/255.); print(f'{q:11} {k:13} film {a.astype(int)} ours {b.astype(int)}  factor {f.round(2)}  lum {f@[.3,.59,.11]:.2f}')
