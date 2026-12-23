from view import *
B='/home/user/columbiauniversityopus66/.claude/worktrees/agent-ab6941bf3fdf92151/assets/bake/'
def E(px):
    px=np.minimum(px,400); h,w=px.shape[:2]; f=max(1,w//512); px=px.reshape(h//f,f,w//f,f,3).mean((1,3)) if f>1 else px; h,w=px.shape[:2]
    v=(np.arange(h)+.5)/h; el=v*v*np.pi/2; a=((np.arange(w)+.5)/w-.5)*2*np.pi; dw=np.cos(el)*v*np.pi/h*2*np.pi/w; d=np.stack([np.cos(el)[:,None]*np.cos(a),np.cos(el)[:,None]*np.sin(a),np.repeat(np.sin(el)[:,None],w,1)],-1)
    return [(px*(np.maximum(d@np.array(n,float),0)*dw[:,None])[...,None]).sum((0,1))/np.pi for n in ((0,0,1),(1,0,0),(0,1,0),(-1,0,0),(0,-1,0))]
for p in ('overcast','golden','clear','dusk','summer'):
    o=E(oldsky(p)); px,l=sky2(B+f'sky_{p}.pak'); n=[x*l for x in E(px)]
    print(p,'light',l.round(2),*('%s old %s new %s'%(k,a.round(2),b.round(2)) for k,a,b in zip(('level','E','N','W','S'),o,n)),sep='\n   ')
