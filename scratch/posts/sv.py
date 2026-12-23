# sv.py OUT ppm x0 y0 x1 y1 [thr]: aerial, contrast stretched, with candidates of shad.json (magenta: foot and expected blob)
import sys,os,cv2,json,subprocess,numpy as np; sys.argv[1]=os.path.abspath(sys.argv[1])
o,p=sys.argv[1],float(sys.argv[2]); x0,y0,x1,y1=map(float,sys.argv[3:7]); thr=float(sys.argv[7]) if len(sys.argv)>7 else 13
subprocess.run(['python3','oc.py',o]+sys.argv[3:7]+[sys.argv[2]],cwd='/tmp/claude-0/s/948675706019/scratchpad',stdout=subprocess.DEVNULL); q=cv2.imread(o); g=cv2.GaussianBlur(q.astype(np.float32),(0,0),3*p); q=np.clip(118+(q-g)*1.35+(g-118)*.35,0,255).astype(np.uint8)
P=lambda x,y:(int((x-x0)*p),int((y1-y)*p))
for r,x,y,h in json.load(open('/tmp/claude-0/s/948675706019/scratchpad/posts/shad.json')):
    if r>thr and x0<x<x1 and y0<y<y1: cv2.circle(q,P(x,y),4,(255,0,255),1); cv2.putText(q,'%.1f,%.1f'%(x,y),(P(x,y)[0]+6,P(x,y)[1]+10),0,.34,(255,0,255),1,cv2.LINE_AA)
for l in open('/tmp/claude-0/s/948675706019/scratchpad/posts/dump0.txt'):
    d=l.split()
    if 'lamp' in d[0] and 'nyc' not in d[0] and x0<float(d[1])<x1 and y0<float(d[2])<y1: cv2.circle(q,P(float(d[1]),float(d[2])),8,(255,255,0),1)
cv2.imwrite(o,q,[1,92])
