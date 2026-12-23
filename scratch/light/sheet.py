import sys; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/light')
from post import *
def sheet(ss,out,ds):
    R=[]
    for s in ss:
        c=[]
        for D in ds:
            d=load(S+D+'/%04d.npz'%s)
            if not c: f=d['film'].copy(); cv2.putText(f,str(s),(8,20),0,.6,(0,255,255),2); c.append(f)
            c.append(d['rgb'])
        R.append(np.hstack(c))
    cv2.imwrite(S+out,np.vstack(R),[1,93])
if __name__=='__main__': ds=sys.argv[1].split(','); [sheet([int(q) for q in a.split(',')],'s%d.jpg'%(i+1),ds) for i,a in enumerate(sys.argv[2:])]
