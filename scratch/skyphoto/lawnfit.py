# what the lawn's colour has to be multiplied by, camera and exposures as fitted; given exposures from the other materials only
import sys; F=sys.argv[1]; ids='27 28 29 30 36 39 61 59 44 45 41 14 8 0 57 58'.split(); sys.argv=['fit','m4']+ids; exec(open('/tmp/claude-0/s/948675706019/scratchpad/skyphoto/fit.py').read().split("if __name__")[0])
import re,ast
t=open(F).readline(); a,b=re.findall(r'\[.*?\]',t); th=np.array(ast.literal_eval(a)+ast.literal_eval(b)); s,h,z,sat,cb,kw,ks,sr,sg,sb,k2=th[:11]; E=th[11:]
import itertools
def lab(p,pi,r,f):
    wb=p['white']**(kw if p['el']<15 else k2); c=(r['c']-r['o']+r['o']*p['nt']**ks)*wb*f; b=r['b']+np.log2(np.dot(f,LUM/1.0))*.8 if False else r['b']; ev=np.exp2(E[pi]-p['lm']-(1-cb)*(b-p['lm']))[:,None]*.18; d=show(c,ev,(s,h,z,sat)); return np.median(cv2.cvtColor(d.astype(np.float32).reshape(1,-1,3),cv2.COLOR_RGB2LAB)[0],0)
def cost(f,mt='LAWN',pr=False):
    t=0
    for pi,p in enumerate(P):
        for r in p['R']:
            if r['n'].startswith(mt):
                l=lab(p,pi,r,np.array(f)); e=l-r['t']; t+=min(np.hypot(e[1],e[2]),25)+.5*min(abs(e[0]),15)
                if pr: print(p['i'],r['n'],np.round(r['t'],1),np.round(l,1))
    return t
for mt in ('LAWN','LIMESTONE','COPPER','BRICK_HALL'):
    r=minimize(cost,[1,1,1.],args=(mt,),method='Nelder-Mead'); print(mt,np.round(r.x,3),round(cost([1,1,1],mt),1),'->',round(r.fun,1)); cost(r.x,mt,mt=='LAWN')
