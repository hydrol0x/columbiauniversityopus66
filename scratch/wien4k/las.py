import sys,numpy as np,laspy
sys.path.insert(0,'/home/user/columbiauniversityopus66/tools'); from frame import sp2loc,FT
out=[]
for t in ('992232','992230','995235','992235'):
    try: f=laspy.open(f'/tmp/claude-0/s/948675706019/scratchpad/riverside/laz/{t}.laz')
    except Exception as e: print(t,e); continue
    with f:
        n=0
        for c in f.chunk_iterator(4000000):
            x,y=sp2loc(np.asarray(c.x),np.asarray(c.y)); m=(x>196)&(x<296)&(y>-108)&(y<-8)
            if m.any(): out.append(np.c_[x[m],y[m],np.asarray(c.z)[m]*FT,np.asarray(c.classification)[m],np.asarray(c.return_number)[m]].astype(np.float32)); n+=m.sum()
        print(t,n)
a=np.concatenate(out); np.save('lid.npy',a); print(a.shape,np.unique(a[:,3],return_counts=True))
