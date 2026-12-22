import sys,time,numpy as np
S='/tmp/claude-0/s/948675706019/scratchpad'; sys.path.insert(0,S+'/shrubs/stub')
src=open('/home/user/columbiauniversityopus66/.claude/worktrees/agent-a0fdb3174ee1dd13a/tools/blender/shrubs.py').read().split('# ---- rendering')[0]
sys.argv=['x','--','/tmp/none']; g={}; exec(src,g)
for n,f in g['TILES'].items():
    t0=time.time()
    try: t=f(); v=np.concatenate(t.v); print('%-12s %7d points  x %.3f..%.3f y %.3f..%.3f of %.3f  nan %d  %.1fs'%(n,len(v),v[:,0].min(),v[:,0].max(),v[:,1].min(),v[:,1].max(),t.size,np.isnan(v).any(),time.time()-t0))
    except Exception as e: import traceback; print(n,'FAILED',repr(e)); traceback.print_exc(limit=-2)
