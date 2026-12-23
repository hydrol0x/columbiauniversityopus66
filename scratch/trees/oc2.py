import sys,cv2,json,numpy as np
sys.argv=[sys.argv[0]]+sys.argv[1:]
src=open('crop.py').read().split('\nif __name__')[0]; src='\n'.join(l for l in src.splitlines() if not l.startswith('crop(')) ; exec(src)
def show(x0,y0,x1,y1,ppm):
    r=crop(x0,y0,x1,y1,ppm); r=r if r is not None else None
    return r
x0,y0,x1,y1,ppm=map(float,sys.argv[2:7]); im=crop(x0,y0,x1,y1,ppm).copy(); f=json.load(open('/home/user/columbiauniversityopus66/.claude/worktrees/agent-acf33857333232c13/assets/world/features.json'))
P=lambda x,y:(int((x-x0)*ppm),int((y1-y)*ppm))
for t in f['trees']:
    if x0<t[0]<x1 and y0<t[1]<y1: cv2.circle(im,P(t[0],t[1]),5,(0,255,255),2)
for g in range(int(x0//10)*10,int(x1)+1,10): cv2.line(im,P(g,y0),P(g,y1),(255,255,255) if g%50==0 else (150,150,150),1); cv2.putText(im,str(g),(P(g,y1)[0]+2,12),0,.42,(0,255,0),1)
for g in range(int(y0//10)*10,int(y1)+1,10): cv2.line(im,P(x0,g),P(x1,g),(255,255,255) if g%50==0 else (150,150,150),1); cv2.putText(im,str(g),(2,P(x0,g)[1]-2),0,.42,(0,255,0),1)
cv2.imwrite(sys.argv[1],im)
