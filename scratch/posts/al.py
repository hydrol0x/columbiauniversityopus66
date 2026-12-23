# al.py OUT x0 y0 x1 y1 ppm [dump]: aerial with the model's lamps as small rings
import sys,cv2,subprocess,os; sys.argv[1]=os.path.abspath(sys.argv[1])
o,x0,y0,x1,y1,p=sys.argv[1],*map(float,sys.argv[2:7]); subprocess.run(['python3','oc.py',o]+sys.argv[2:7],cwd='/tmp/claude-0/s/948675706019/scratchpad',stdout=subprocess.DEVNULL); im=cv2.imread(o)
for l in open(sys.argv[7] if len(sys.argv)>7 else '/tmp/claude-0/s/948675706019/scratchpad/posts/dump0.txt'):
    d=l.split()
    if ('lamp' in d[0] or 'flagpole' in d[0] or 'phone' in d[0]) and 'nyc' not in d[0]:
        x,y=float(d[1]),float(d[2])
        if x0<x<x1 and y0<y<y1: q=(int((x-x0)*p),int((y1-y)*p)); cv2.circle(im,q,9,(255,255,0) if 'campus_lamp'==d[0] else (0,140,255),1); cv2.putText(im,'%.1f,%.1f'%(x,y),(q[0]+10,q[1]+4),0,.36,(255,255,0),1,cv2.LINE_AA)
cv2.imwrite(o,im,[1,92])
