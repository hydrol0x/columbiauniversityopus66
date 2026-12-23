# lion with the volume kept on disk between runs (test only)
import sys,os,numpy as np; W='/tmp/claude-0/s/948675706019/scratchpad/st/tb/tools/blender'; sys.path.insert(0,W); import b_statues as b
C='/tmp/claude-0/s/948675706019/scratchpad/st/lionvol.npz'; V0=b.lion_volume
def vol(h):
    if os.path.exists(C) and '--new' not in sys.argv: d=np.load(C); G=b.Vol((-.68,-1.54,1.19),(.66,1.50,3.08),h); G.f=d['f'].astype(np.float32); return G
    G=V0(h); np.savez(C,f=G.f.astype(np.float16)); return G
b.lion_volume=vol; b.scholars_lion()
