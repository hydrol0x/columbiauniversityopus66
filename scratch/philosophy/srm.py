import sys; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/hamilton')
import sr,time
for t in sys.argv[1:]:
    a=time.time(); sr.sr(float(t),.24,'/tmp/claude-0/s/948675706019/scratchpad/philosophy/sr/%s.png'%t,3); print(time.time()-a,flush=True)
