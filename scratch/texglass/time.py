import sys,time; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/texglass'); from shade import *
import shade
def go(n,reps=30):
    f=load(n)
    try: shade.shade(f,'overcast')
    except Exception as e: print('x',e)
    q=ctx.query(time=True); 
    W=f.w; H=f.h; o=[ctx.texture((W,H),4,dtype='f2') for _ in range(3)]; fb=ctx.framebuffer(o)
    P=shade.P; tex={f'P{k}':f.t[k] for k in range(5)}
    npx=int(np.isin(f.mat,[M['M_GLASS'],M['M_CURTAINWALL'],M['M_LITROOM']]).sum())
    best=[]
    for k in range(reps):
        t=time.time()
        for p in ('s','i'): draw(P[p],fb,tex)
        ctx.finish(); best.append(time.time()-t)
    print(n,'glass px',npx,'ms',round(np.median(best)*1000,2),'ns/px',round(np.median(best)*1e9/max(npx,1)))
for n in sys.argv[1:]: go(n)
