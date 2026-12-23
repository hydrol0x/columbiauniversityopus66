exec(open('/tmp/claude-0/s/948675706019/scratchpad/plaza/pnp.py').read().split("if __name__")[0])
import sys
y=float(sys.argv[1])
for a in sys.argv[2:]: u,v=map(float,a.split(',')); print(a,np.round(inv(u,v,y),3))
