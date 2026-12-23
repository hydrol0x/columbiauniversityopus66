import sys,numpy as np,shapely,cv2,os
sys.path.insert(0,'/home/user/columbiauniversityopus66/.claude/worktrees/agent-ad2a2e1538358379f/tools')
from kerb import outl,ground
import broadway as BW
G=ground('/home/user/columbiauniversityopus66/.claude/worktrees/agent-ad2a2e1538358379f/assets/world/ground.bin') if len(sys.argv)<2 else None
R=outl(['road','paint','median'],-175,-110,-300,420); P=BW.paint(R); print(len(P))
def draw(out,x0,y0,x1,y1,s):
    I=np.full((int((y1-y0)*s),int((x1-x0)*s),3),200,np.uint8); f=lambda r:np.round((np.array(r.coords)-[x0,y1])*[s,-s]).astype(int)
    for g in getattr(R,'geoms',[R]): cv2.fillPoly(I,[f(g.exterior)]+[f(i) for i in g.interiors],(80,80,80))
    for g in P: cv2.fillPoly(I,[f(g.exterior)],(255,255,255))
    cv2.imwrite(out,I)
draw('p1.jpg',-165,-290,-118,-60,5); draw('p2.jpg',-165,-60,-118,170,5); draw('p3.jpg',-165,170,-118,400,5)
a=[cv2.imread(f'p{i}.jpg') for i in (1,2,3)]; cv2.imwrite('pp.jpg',np.hstack(a))
