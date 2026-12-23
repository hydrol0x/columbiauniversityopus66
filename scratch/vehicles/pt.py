import sys,json,numpy as np
S='/tmp/claude-0/s/948675706019/scratchpad/'; sys.path.insert(0,'tools'); sys.argv=sys.argv[:1]; import video_match as v
v.FOV,v.K1,v.K2=55.5,-.08,.01; v.W,v.H=3840,2160; P=json.load(open(S+'refvid/tour.poses.json')); g=np.load(S+'furnald/gnd.npy')
def gz(x,y): m=np.argsort((g[:,0]-x)**2+(g[:,1]-y)**2)[:9]; return float(np.median(g[m,2]))
def pt(s,U,V,W,px,py):
    c=P[str(s)]; k=1400/W; u=U-W//2+px/k; w=V-W*9//32+py/k; z=42.
    for _ in range(25):
        a=v.unproject(np.array([[u,w]]),np.array([1.]),c)[0]; d=a-np.array(c[:3]); q=np.array(c[:3])+d*(z-c[2])/d[2]; z=.5*z+.5*gz(q[0],q[1])
    return q.round(2)
for n,a in {'cab front':(1038,700,1650,1400,205,585),'cab rear left edge':(1038,700,1650,1400,0,595),'blk front wheel':(1038,700,1650,1400,292,528),'blk rear wheel':(1038,700,1650,1400,480,520),'blk tail':(1038,700,1650,1400,572,505),'white rear wh':(1038,700,1650,1400,185,480),'white front wh':(1038,700,1650,1400,28,474),'far cab':(1038,700,1650,1400,1375,380),
 'sedan rear':(1042,2100,1650,1300,572,413),'sedan RL wheel':(1042,2100,1650,1300,490,405),'car2 rear':(1042,2100,1650,1300,463,228),'suv3 rear':(1042,2100,1650,1300,232,160),'jeep roof':(1042,2100,1650,1300,850,770),'cartcorner':(1042,2100,1650,1300,1040,700),
 'tow front wh':(964,2300,1800,1200,478,378-0),'tow rear wh':(964,2300,1800,1200,630,430),'rav rear wh':(964,2300,1800,1200,948,508),'rav front wh':(964,2300,1800,1200,795,450),'far suv rear wh':(964,2300,1800,1200,110,252),'kerb':(964,2300,1800,1200,1100,470)}.items(): print(n,pt(*a))
