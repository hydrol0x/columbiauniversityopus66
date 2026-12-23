exec(open('/tmp/claude-0/s/948675706019/scratchpad/light/fit4.py').read())
import time
NK0=NK; z=np.load(S+'f5.npz'); E0,C0=z['E'],z['C']
# the shader's own curve: g = a, b, sat ; the rest fixed
def fwdP(g,E,C):
    f=D['f0']; c=np.maximum(D['nf'],1e-5)*np.exp(C); c=c*(1-f[:,None])+D['fc']*f[:,None]; c=c+g[4]*(D['V'][:,1]+D['V'][:,2])/2+g[5]*(D['V'][:,3]+D['V'][:,4])/2+g[6]*D['V'][:,5]; c=c*np.exp(E)*np.exp2(-D['lum'])[:,None]*(1-g[3]*D['r2'])[:,None]
    v=np.maximum(c@M,1e-7)/.18; y=v**g[0]; v=y*(1+1e-4*y**3)/(y+g[1]); l=(v@Lw)[:,None]; v=l+(v-l)*g[2]; return np.minimum(v@I,1.05)
fwd=fwdP
NK=1; G0=7; #  solve() slices: no knots to smooth
def run(t,free,g,PWc,it=15):
    global PW; PW=PWc; t0=time.time(); R=solve(fs,free,np.array(g,float),E0=E0,C0=C0,it=it); g=R[0]; print(f'{t:28} cost {R[4]:.0f} med {255*err(R[3],slice(None))[0]:.2f} mean {255*err(R[3],slice(None))[1]:.2f}  a {g[0]:.3f} b {g[1]:.2f} sat {g[2]:.2f} vig {g[3]:.2f} veil',np.round(g[4:],4),'%.0fs'%(time.time()-t0),flush=True); return R
# solve() clamps g[NK+1:NK+3] and g[NK+4:] at zero: harmless here
R=run('curve fixed, sat 1.2',[6],[.835,1.45,1.2,.22,0,0,0],60.)
R=run('sat free',[2],[.835,1.45,1.2,.22,0,0,0],60.)
R=run('sat free, classes stiffer',[2],[.835,1.45,1.2,.22,0,0,0],600.)
R=run('sat, vignette free',[2,3],[.835,1.45,1.2,.22,0,0,0],60.)
R=run('+ veil',[2,3,4,5,6],[.835,1.45,1.2,.22,.01,.01,.01],60.)
R=run('all',[0,1,2,3,4,5,6],[.835,1.45,1.2,.22,.01,.01,.01],60.)
