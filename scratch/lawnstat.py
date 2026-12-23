import cv2,numpy as np,sys
D=sys.argv[1] if len(sys.argv)>1 else '/tmp/claude-0/s/948675706019/scratchpad/edge/m4/'
R={'tour_0420':((520,820,1140,1070),(520,820,1140,1070)),'tour_0420m':((500,745,1100,800),(520,740,1100,800)),'tour_0172':((1300,860,1560,1030),(1160,880,1420,1030)),'tour_0204':((10,860,340,1010),(140,900,330,1070))}
for k,q in R.items():
    a=cv2.imread(D+k[:9]+'.jpg')
    for h,(x0,y0,x1,y1) in enumerate(q):
        L=cv2.cvtColor((a[h*1080+y0:h*1080+y1,x0:x1]/255.).astype(np.float32),cv2.COLOR_BGR2LAB); m=L.reshape(-1,3).mean(0); s=[1.2,3,7,16,38]; g=[L]+[cv2.GaussianBlur(L,(0,0),x) for x in s]
        print('%-11s %s L %.0f C %.0f h %.0f |'%(k,'film' if h==0 else 'ours',m[0],np.hypot(m[1],m[2]),np.degrees(np.arctan2(m[2],m[1]))),' '.join('%.1f/%.1f'%((g[i]-g[i+1])[...,0].std(),(g[i]-g[i+1])[...,1:].std(axis=(0,1)).mean()) for i in range(5)),'(L/ab sd, fine to broad)')
