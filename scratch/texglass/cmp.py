"""cmp.py OUT.jpg NAME.. : film | before | now (offline). env CROP=x0,y0,x1,y1 (fractions)"""
import sys; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/texglass'); from shade import *
def post(f,hdr):
    if P0['x'] is None: pass
    t=tx(np.ascontiguousarray(hdr)); o=ctx.texture((f.w,f.h),4); fo=ctx.framebuffer([o]); draw(sh().P['post'],fo,dict(uTex=t,uBloom=f.bloom,uLum=f.lum),dict(uGrade=tuple(f.post[:4]),uToe=float(f.post[4]),uPost=tuple(f.post[5:9]))); r=np.frombuffer(o.read(),'u1').reshape(f.h,f.w,4)[::-1,:,2::-1].copy()
    for x in(t,o,fo): x.release()
    return r
P0={'x':1}
def sh():
    import shade; return shade
MATS={M['M_'+k]:k for k in('GLASS','CURTAINWALL','LITROOM')}
def lin(c): return (c/255.)**2.2
def stats(n,fm,a,b,f):
    m=np.isin(f.mat,list(MATS)); o=~np.isin(f.mat,list(MATS)); bad=(fm.max(-1)>250)|(a.max(-1)>250)
    if fm.shape!=a.shape: fm=cv2.resize(fm,(a.shape[1],a.shape[0]),interpolation=cv2.INTER_AREA)
    g=np.median((lin(fm)[o&~bad]+1e-3),0)/np.median(lin(a)[o&~bad]+1e-3,0)      # exposure and white balance from everything else
    for k,v in MATS.items():
        q=f.mat==k
        if q.sum()<150: continue
        x=[np.mean(lin(i)[q],0)[::-1] for i in(fm,a,b)]; md=[np.median(i[q],0)[::-1].astype(int) for i in(fm,a,b)]; g2=g[::-1]
        print(f'{n:8s} {v:12s} px {q.sum():6d}  film/before',np.round(x[0]/x[1]/g2,2),' film/now',np.round(x[0]/x[2]/g2,2),' median',*md,' sd',*(round(float(np.std(i[q].mean(-1))),1) for i in(fm,a,b)))
if __name__=='__main__':
    rows=[]; cr=[float(x) for x in os.environ.get('CROP','0,0,1,1').split(',')]
    for n in sys.argv[2:]:
        f=load(n); sk=os.environ.get('SKY') or [l.split()[1] for F in('A','B') for l in open(T+F+'.txt') if l.split() and l.split()[0]==n][0]; now=shade(f,sk); old=post(f,f.d['full']); ims=[old,now]
        if n[0].isdigit():
            fm=cv2.resize(film(n),(f.w,f.h)); stats(n,fm,old,now,f); ims=[fm]+ims
        h,w=old.shape[:2]; ims=[i[int(cr[1]*h):int(cr[3]*h),int(cr[0]*w):int(cr[2]*w)] for i in ims]; rows.append(np.hstack(ims))
    W=max(r.shape[1] for r in rows); cv2.imwrite(sys.argv[1],np.vstack([cv2.copyMakeBorder(r,0,3,0,W-r.shape[1],cv2.BORDER_CONSTANT) for r in rows]),[cv2.IMWRITE_JPEG_QUALITY,92])
