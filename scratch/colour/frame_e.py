# E of a tour frame from pale stone, then hand-picked boxes of a crop (film above, ours below, or side by side)
import sys; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/colour'); from an import *
import cv2
p=dict(F.CAM); pale=[N.index(m) for m in ('LIMESTONE','JURA','PALESTONE')]
def E(sec,d='d1'):
    X=load(S+'colour/g/'+d,'tour_%04d'%sec); c=unphone(invert(X['u'],p),X); o=(X['h']+X['g'])*shade_factor(X,p); L=np.log(np.maximum(c,2e-4)/np.maximum(o,2e-4)); ok=(X['u'].max(1)<238)&(X['u'].min(1)>3); r={}
    for n,k in (('pale walls',np.isin(X['m'],pale)&(np.abs(X['n'][:,2])<.3)),('all',ok)): 
        if (k&ok).sum()>20: r[n]=np.median(L[k&ok],0)
    return r,X
def boxes(path,sec,rows,split,e):
    i=cv2.imread(path); h,w=i.shape[:2]; a,b=(i[:h//2],i[h//2:]) if split=='v' else (i[:,:w//2],i[:,w//2:]); X=dict(film=np.array(['tour']),s=np.array([sec]))
    for n,(x0,y0,x1,y1),(X0,Y0,X1,Y1) in rows:
        f=a[y0:y1,x0:x1].reshape(-1,3).astype(float); o=b[Y0:Y1,X0:X1].reshape(-1,3).astype(float)
        cf=unphone(invert(f,p),dict(film=np.full(len(f),'tour'),s=np.full(len(f),sec))).mean(0); co=unphone(invert(o,p),dict(film=np.full(len(o),'tour'),s=np.full(len(o),sec))).mean(0); print('%-12s film %s ours %s  ours x %.2f %.2f %.2f'%(n,f.mean(0)[::-1].astype(int),o.mean(0)[::-1].astype(int),*(cf/co/np.exp(e))))
if __name__=='__main__':
    for s in (292,368,534,706,646,474): r,X=E(s); print(s,{k:np.exp(v).round(2) for k,v in r.items()})
