import cv2,numpy as np,sys,json; sys.path.insert(0,'.')
from cmp import frame
P=json.load(open('/home/user/columbiauniversityopus66/.claude/worktrees/agent-addf053dde87434a2/poses_mine.json'))
def crop(sec,x0,y0,x1,y1,k,r=None):
    a=frame(sec,P[str(sec)][5]); t=[a]
    if r: t.append(cv2.resize(cv2.imread(f'r/{r}_{sec}.png'),(1280,720)))
    return np.hstack([cv2.resize(i[y0*2:y1*2,x0*2:x1*2],None,fx=k,fy=k,interpolation=cv2.INTER_CUBIC) for i in t])
if __name__=='__main__':
    o,s,x0,y0,x1,y1,k,r=sys.argv[1:]; cv2.imwrite(o,crop(int(s),*map(int,(x0,y0,x1,y1)),float(k),r))
