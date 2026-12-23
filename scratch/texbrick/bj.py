import cv2,numpy as np,sys,os
S='/tmp/claude-0/s/948675706019/scratchpad/texbrick/f4/'
W={'900_3000_1900':((70,370,0,400),(10,500,0,420)),'900_500_1850':((170,560,0,430),(10,370,0,430)),'900_2800_1500':((20,370,0,430),(20,700,0,430)),'898_620_1300':((5,165,0,430),(5,185,0,430)),'760_2830_1100':((345,590,10,430),(130,330,10,430)),'756_1908_1900':((0,710,0,300),(0,710,0,300)),'1248_300_1000':((300,870,10,560),(420,700,10,430)),'794_400_1404':((480,950,0,570),(440,950,0,570)),'850_3084_1452':((150,950,0,560),(520,950,0,500)),'814_1300_1900':((610,870,0,570),(610,900,0,570)),'884_3420_900':((20,220,0,560),(560,720,0,560))}
def prof(p):
    p=(p/255.)**2.2; L=p@np.array([.07,.72,.21]); h,w=L.shape; per0=None
    # straighten: align each column block to its neighbour
    K=max(1,w//40); cols=[L[:,k*w//K:(k+1)*w//K].mean(1) for k in range(K)]; hp=[c/cv2.GaussianBlur(c[:,None],(1,121),30)[:,0]-1 for c in cols]; sh=[0]
    for k in range(1,K): best=max(range(-14,15),key=lambda d:np.corrcoef(np.roll(hp[k],d)[16:-16],np.roll(hp[k-1],0)[16:-16])[0,1] if True else 0); sh.append(sh[-1]+best)
    q=np.concatenate([np.roll(p[:,k*w//K:(k+1)*w//K],sh[k],0) for k in range(K)],1); L=q@np.array([.07,.72,.21]); r=L.mean(1); r=r/cv2.GaussianBlur(r[:,None],(1,121),30)[:,0]-1
    per=np.arange(34,90,.25); y=np.arange(len(r)); am=[abs((r*np.exp(2j*np.pi*y/t)).sum()) for t in per]; t=per[int(np.argmax(am))]; ph=np.angle((r*np.exp(2j*np.pi*y/t)).sum())/(2*np.pi)*t   # joint centre y=ph mod t
    u=((y-ph)/t+.5)%1-.5; return q,L,u,t,r
def stat(p):
    q,L,u,t,r=prof(p); core=np.abs(np.abs(u)-.5)<.2; b=np.median(q[core].reshape(-1,3),0); 
    ok=np.ones(len(u),bool); M=q.mean((0,1)); I=M/b-1; bl=np.median(L[core],1); br=np.array([np.percentile(L[core],k) for k in (10,50,90)]); bins=np.linspace(-.5,.5,21); pr=np.array([L[(u>=a)&(u<z)].mean() for a,z in zip(bins[:-1],bins[1:])])/np.median(L[core]); return t*1.25,b[::-1],I[::-1],br/br[1],pr
if __name__=='__main__':
    for f,(a,b) in W.items():
        i=cv2.imread(f'{S}{sys.argv[1] if len(sys.argv)>1 else "fl"}/{f}.png').astype(float); w=i.shape[1]//2
        for nm,im,z in (('film',i[:,:w],a),('ours',i[:,w:],b)):
            t,bc,I,br,pr=stat(im[z[2]:z[3],z[0]:z[1]]); print(f'{f:15} {nm} course {t:5.1f} mm brick rg {bc[0]/bc[1]:.2f} bg {bc[2]/bc[1]:.2f} L {bc[1]:.3f} joint excess rgb',I.round(2),'spread',br.round(2),'up..down',(pr[4:16]).round(2))
