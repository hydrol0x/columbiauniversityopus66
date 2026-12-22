from view import *
def irr(px,nrm,sub=8):
    px=px[:,::sub]; h,w=px.shape[:2]; vv=(np.arange(h)+.5)/h; el=vv*vv*np.pi/2; dv=2*vv/h*np.pi/2; az=((np.arange(w)+.5)/w-.5)*2*np.pi; ce=np.cos(el)[:,None]; d=np.stack([ce*np.cos(az),ce*np.sin(az),np.sin(el)[:,None]*np.ones(w)],-1); W=(ce*dv[:,None]*2*np.pi/w)*np.maximum(d@np.array(nrm,float),0); return (np.minimum(px,400)*W[...,None]).sum((0,1))/np.pi
if __name__=='__main__':
    for p in ('overcast','golden','clear','dusk','summer'):
        px=oldsky(p); print(p,*[irr(px,n).round(3).tolist() for n in ((0,0,1),(1,0,0),(0,1,0),(-1,0,0),(0,-1,0))])
