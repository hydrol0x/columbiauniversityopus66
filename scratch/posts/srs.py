# srs.py "T dt x0 y0 x1 y1 name" ...  (box in 640x360 pixels); writes crops name.png
import sys; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/hamilton'); import sr,cv2
for a in sys.argv[1:]:
    v=a.split(); x0,y0,x1,y1=map(int,v[2:6]); p=30
    im=sr.sr(float(v[0]),float(v[1]),'/tmp/claude-0/s/948675706019/scratchpad/posts/_t.jpg',5,(max(0,x0-p),max(0,y0-p),min(640,x1+p),min(360,y1+p))); cv2.imwrite('/tmp/claude-0/s/948675706019/scratchpad/posts/sr_%s.png'%v[6],im[y0*5:y1*5,x0*5:x1*5])
