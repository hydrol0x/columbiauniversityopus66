import sys; sys.path.insert(0,sys.path[0]); from gsr import *
def ground(sec,mat):
    n=np.load(S+f'full/{sec:04d}.npz'); ids=n['id'][...,0].astype(int)-1 if n['id'].ndim==3 else n['id'].astype(int)-1; z=n['z']/50.; m=np.isin(ids,[M.index(q) for q in mat])&(z>1)&(z<12); yy,xx=np.where(m)
    if len(yy)<200: return 1.6,0
    p=v.unproject(np.stack([xx+.5,yy+.5],1).astype(float),z[yy,xx].astype(float),P[str(sec)]); return P[str(sec)][2]-np.median(p[:,2]),len(yy)
if __name__=='__main__':
    mat=tuple(sys.argv[1].split(','))
    for s in map(int,sys.argv[2].split(',')):
        try:
            if not os.path.exists(O+f'st_{s:04d}.png'): im,c,n,ref=stack(s,mat); cv2.imwrite(O+f'st_{s:04d}.png',np.clip(im,0,255).astype(np.uint8)); cv2.imwrite(O+f'st_{s:04d}_ref.png',ref)
            else: c=n=0
            h,k=ground(s,mat); im=cv2.imread(O+f'st_{s:04d}.png'); K=P[str(s)]; ppm=130; t=sharpen(top(im,s,3,-2.5,2.5,1.8,7.8,ppm,z=h),3.5,2.); t=np.clip(t*(125/max(np.median(t[200:500]),20)),0,255).astype(np.uint8).copy()
            for q in range(-2,3): cv2.line(t,(int((q+2.5)*ppm),0),(int((q+2.5)*ppm),8),(0,255,255),2)
            for q in range(2,8): cv2.line(t,(0,int((7.8-q)*ppm)),(8,int((7.8-q)*ppm)),(0,255,255),2)
            cv2.putText(t,f's{s} n{c}/{n} h{h:.2f} at {K[0]:.0f},{K[1]:.0f} yaw {K[3]:.0f}',(12,24),0,.6,(0,255,255),2); cv2.imwrite(O+f'top_{s:04d}.jpg',t); print(s,c,n,round(h,2),k,flush=True)
        except Exception as e: print(s,'failed',repr(e)[:200],flush=True)
