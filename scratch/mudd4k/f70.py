# f70.py OUT.jpg : October film 1070 and our render from the neighbour's refitted camera, Mudd's avenue wall (video_match, morningside)
import sys,os; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad'); import film as F, numpy as np, cv2
a=F.film('oct23','1070') if False else cv2.imread('/tmp/claude-0/s/948675706019/scratchpad/mudd4k/o70.jpg'); F.lens('oct23'); F.size(3840,2160); e=F.v.Engine(os.environ.get('TMPDIR','/tmp')+'/f70',tex=2048,frames=14); r=e.shot('s',[143.27,-16.84,50.13,100.03,3.40,36.07,-1.30],'overcast').rgb; e.close()
c=[q[1330:1580,1960:2310] for q in (a,r)]; cv2.imwrite(sys.argv[1],np.hstack([cv2.resize(q,(1400,1000),interpolation=cv2.INTER_CUBIC) for q in c]))
for n,(x,y,w,h) in {'wall':(2075,1385,12,20),'wall2':(2100,1385,6,20),'parapet':(2085,1341,20,6)}.items(): print(n,[q[y:y+h,x:x+w].reshape(-1,3).mean(0)[::-1].round().tolist() for q in (a,r)])
