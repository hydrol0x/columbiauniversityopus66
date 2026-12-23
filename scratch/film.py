"""film.py: compare the model with the 4K films. Run from your work tree through $SLOT:  $SLOT python3 $S/film.py COMMAND ...
Films (one frame every 2 s; second S = file S/2+1): tour (27 Dec 2021, THE reference for season, light and dressing), oct23 (Oct 2023, leaves on), feb21 (20 Feb 2021, snow), kid (ActionKid walk), drone1 drone2 (17 Dec 2022, from the air), alumni (2020, close-ups of statues and lamps).
A view is FILM:SECOND, for instance tour:812. Pixels U V are always those of the 3840x2160 picture (alumni: of 1920x1080 doubled).
  best X Y Z [N]              the N sharpest views of a point of the model (metres; not hidden behind anything), with pixels per metre and where it is in the picture
  best BIN|xmin,ymin,xmax,ymax [N]   the best views of a whole building or of a rectangle on the plan
  pair OUTDIR VIEW ...        film above, our render below, 1920x1080 each, lens removed: OUTDIR/FILM_SEC.jpg
  crop OUT.jpg VIEW U V W [H] film | ours, the same cut-out W pixels wide around U V of the 4K picture, ours rendered in 4K
  flat OUT.jpg VIEW U V M [MM]   the surface under pixel U V seen square on and to true scale: M metres wide, MM millimetres per pixel (default 2): film | ours. For joints, brick sizes, ornament, lettering
  size VIEW U VFOOT VTOP [U2]    height (and width) of something standing on the model's ground at pixel U VFOOT
  raw OUT.jpg VIEW [U V W]    only the film, lens removed (no render, no queue)
Environment: PRESET (light, default: tour by the clock, others overcast), T=1 keeps textures small and quick"""
import sys,os,json,math,cv2,numpy as np
S='/tmp/claude-0/s/948675706019/scratchpad/'; REF=S+'refvid/'; R=os.getcwd()
while R!='/' and not os.path.exists(R+'/tools/video_match.py'): R=os.path.dirname(R)
if R=='/': R='/home/user/columbiauniversityopus66'
sys.path.insert(0,R+'/tools'); import video_match as v
v.R=R; FILMS=['tour','oct23','feb21','kid','drone1','drone2','alumni']; LENS=json.load(open(REF+'lens.json')) if os.path.exists(REF+'lens.json') else {}
def poses(f): p=REF+f+'.poses.json'; return json.load(open(p)) if os.path.exists(p) else {}
def lens(f): v.FOV,v.K1,v.K2=LENS.get(f,[55.5,-.08,.01])
def size(w,h): v.W,v.H=w,h
def view(q): f,s=q.split(':'); s=str(int(s)//2*2); lens(f); return f,s
def cam(f,s):
    P=poses(f)
    if s not in P: k=sorted(P,key=lambda k:abs(int(k)-int(s)))[:6]; sys.exit(f'{f}:{s} has no solved camera; nearest solved: '+' '.join(k))
    return P[s]
def film(f,s): i=cv2.imread(f'{REF}{f}/f_{int(s)//2+1:04d}.jpg'); size(3840,2160); i=i if i.shape[1]==3840 else cv2.resize(i,(3840,2160),interpolation=cv2.INTER_CUBIC); return v.undistort(i,v.FOV,v.K1)
def preset(f,s): return os.environ.get('PRESET') or (v.light(s) if f=='tour' else 'overcast')
def filmcam(f): os.environ['FILMCAM']=os.environ.get('PHONE','0') if f=='tour' else '0'      # the tour's phone turns red towards purple; only that film is compared with this shift in our camera
def shot(f,s,w,h,tex=2048,frames=14): size(w,h); filmcam(f); e=v.Engine(os.environ.get('TMPDIR','/tmp')+'/film%d'%os.getpid(),tex=512 if os.environ.get('T') else tex,frames=frames); r=e.shot('s',cam(f,s),preset(f,s)); e.close(); return r
def best(a):
    N=int(a[-1]) if len(a) in (2,4) else 12; z=np.load(REF+'index.npz'); rows=[]
    for f in FILMS:
        if f+'_s' not in z: continue
        ss,X=z[f+'_s'],z[f+'_x']; P=poses(f); lens(f); size(3840,2160)      # X: n,90,160,3 positions seen (float32 metres, nan sky)
        for i,s in enumerate(ss):
            c=P.get(str(s)); 
            if c is None: continue
            if len(a)>=3:
                p=np.array([[float(q) for q in a[:3]]]); uv,d=v.project(p,c); u,w=uv[0]; d=float(d[0])
                if d<.5 or not(0<u<3840 and 0<w<2160): continue
                q=X[i,min(89,int(w/24)),min(159,int(u/24))]; x0,x1,y0,y1=max(0,int(u/24)-1),int(u/24)+2,max(0,int(w/24)-1),int(w/24)+2; dd=np.linalg.norm(X[i,y0:y1,x0:x1].reshape(-1,3)-np.array(c[:3]),axis=1); r=np.linalg.norm(p[0]-np.array(c[:3]))
                if np.nanmax(np.where(np.isfinite(dd),dd,9e9))<r*.93-.4: continue
                rows.append((v.focal(c[5])/r,f'{f}:{s}',f'{v.focal(c[5])/r:5.0f} px per m, {r:5.1f} m away, at pixel {u:.0f} {w:.0f}'))
            else:
                B=box(a[0]) if i==0 and f==[g for g in FILMS if g+'_s' in z][0] else best.B; best.B=B; k=(X[i,...,0]>B[0])&(X[i,...,0]<B[2])&(X[i,...,1]>B[1])&(X[i,...,1]<B[3])&(X[i,...,2]>B[4])
                if k.sum()<150: continue
                r=np.median(np.linalg.norm(X[i][k]-np.array(c[:3]),axis=1)); fr=k.mean(); y,x=np.nonzero(k); rows.append((v.focal(c[5])/r*min(1,fr*3)**.5,f'{f}:{s}',f'{100*fr:3.0f} % of the picture, {v.focal(c[5])/r:4.0f} px per m, {r:5.1f} m away, pixels {x.min()*24}-{x.max()*24+24} {y.min()*24}-{y.max()*24+24}, from x {c[0]:.0f} y {c[1]:.0f}'))
    rows.sort(key=lambda t:-t[0]); out=[]; 
    for r in rows:
        g,t=r[1].split(':')
        if any(o[1].split(':')[0]==g and abs(int(o[1].split(':')[1])-int(t))<=(2 if len(rows)>N*4 else 0) for o in out): continue
        out.append(r)
        if len(out)>=N: break
    for r in out: print(f'{r[1]:12} {r[2]}')
    if not out: print('not seen in any solved frame')
def box(q):
    if ',' in q: return [*map(float,q.split(',')),46.2 if False else -99]
    import re
    for l in open(S+'buildings.txt'):
        if l.startswith(q): m=re.search(r'x (-?[\d.]+)\.\.(-?[\d.]+)\s+y (-?[\d.]+)\.\.(-?[\d.]+)\s+z (-?\d+\.?\d*)',l); x0,x1,y0,y1,z=map(float,m.groups()); return [x0-1.2,y0-1.2,x1+1.2,y1+1.2,z+.6]
    sys.exit('no building '+q)
def flat(o,q,U,V,M,mm=2.):
    f,s=view(q); c=cam(f,s); u=film(f,s); r=shot(f,s,3840,2160); n=r.id[int(V),int(U),1:].astype(float)/127.5-1; n/=np.linalg.norm(n); P=v.unproject(np.array([[U,V]]),np.array([r.z[int(V),int(U)]]),c)[0]; F=v.basis(c[3],c[4],c[6])
    if abs(n[2])>.8: y=np.cross(n,F[0]); y/=np.linalg.norm(y); y=y if np.dot(y,F[2])>0 else -y; x=np.cross(y,n)
    else: y=np.array([0,0,1.])-n*n[2]; y/=np.linalg.norm(y); x=np.cross(y,n)
    if np.dot(x,F[0])<0: x=-x
    w=int(M*1000/mm); h=int(w*.75); g=np.stack(np.meshgrid((np.arange(w)-w/2)*mm/1000,(h/2-np.arange(h))*mm/1000),-1).reshape(-1,2); X=P+g[:,:1]*x+g[:,1:]*y; uv,_=v.project(X,c); m=(uv.reshape(h,w,2)-.5).astype(np.float32); a,b=(cv2.remap(i,m[...,0],m[...,1],cv2.INTER_CUBIC,borderMode=cv2.BORDER_CONSTANT) for i in (u,r.rgb))
    p=np.hstack([a,np.zeros((h,8,3),np.uint8),b]); [cv2.line(p,(k,h-1),(k,h-(16 if j%5 else 30)),(0,255,255),2) for j,k in enumerate(range(0,w,int(100/mm)))]; cv2.imwrite(o,p,[1,95]); print(f'{o}: {M} m wide at {mm} mm per pixel, ticks every 10 cm; surface at x {P[0]:.2f} y {P[1]:.2f} z {P[2]:.2f}, facing {n.round(2)}; the film resolves {v.focal(c[5])/np.linalg.norm(P-np.array(c[:3])):.0f} px per m')
def main(a):
    if not a: print(__doc__); return
    k=a.pop(0)
    if k=='best': best(a)
    elif k=='pair':
        os.makedirs(a[0],exist_ok=True); e=None
        for q in a[1:]:
            f,s=view(q); u=cv2.resize(film(f,s),(1920,1080),interpolation=cv2.INTER_AREA); size(1920,1080); e=e if e and tour==(f=='tour') else (e and e.close(),filmcam(f),v.Engine(os.environ.get('TMPDIR','/tmp')+'/film%d'%os.getpid(),tex=512 if os.environ.get('T') else 2048,frames=14))[-1]; tour=f=='tour'; r=e.shot('s',cam(f,s),preset(f,s)).rgb; cv2.putText(u,q,(12,40),0,1.1,(0,0,0),5); cv2.putText(u,q,(12,40),0,1.1,(0,255,255),2); cv2.imwrite(f'{a[0]}/{f}_{int(s):04d}.jpg',np.vstack([u,r]),[1,92])
        e.close(); print(len(a)-1,'pairs in',a[0])
    elif k in('crop','raw'):
        f,s=view(a[1]); u=film(f,s); U,V,w=[int(float(t)) for t in a[2:5]] if len(a)>4 else (1920,1080,3840); h=int(float(a[5])) if len(a)>5 else w*3//4 if w<3840 else 2160; x=min(max(0,U-w//2),3840-w); y=min(max(0,V-h//2),max(0,2160-h)); q=[u[y:y+h,x:x+w]]
        if k=='crop': q.append(shot(f,s,3840,2160).rgb[y:y+h,x:x+w])
        t=max(1,round(1000/w)) if w<1000 else 1; q=[cv2.resize(i,None,fx=t,fy=t,interpolation=cv2.INTER_CUBIC) for i in q]; cv2.imwrite(a[0],np.hstack(q) if q[0].shape[1]<2000 else np.vstack(q) if len(q)>1 else q[0],[1,93])
    elif k=='flat': flat(a[0],a[1],float(a[2]),float(a[3]),float(a[4]),*(float(t) for t in a[5:6]))
    elif k=='size':
        f,s=view(a[0]); c=cam(f,s); U,vb,vt=map(float,a[1:4]); w=shot(f,s,3840,2160,256,1); ray=lambda x,y:np.array([(x-v.W/2)/v.focal(c[5]),(y-v.H/2)/v.focal(c[5]),1])@v.basis(c[3],c[4],c[6]); z=w.z[int(vb),int(U)]; foot=v.unproject(np.array([[U,vb]]),np.array([z]),c)[0]; d=np.linalg.norm(foot[:2]-np.array(c[:2])); r=ray(U,vt); top=c[2]+r[2]*d/np.linalg.norm(r[:2]); print(f'foot at x {foot[0]:.2f} y {foot[1]:.2f} z {foot[2]:.2f}, {d:.1f} m away; height {top-foot[2]:.2f} m'+(f'; width {abs(float(a[4])-U)/v.focal(c[5])*z:.2f} m' if len(a)>4 else ''))
    elif k=='index':
        D=dict(np.load(REF+'index.npz')) if os.path.exists(REF+'index.npz') else {}
        for f in a or FILMS:
            P=poses(f)
            if not P: continue
            size(640,360); e=v.Engine('/tmp/filmidx',tex=256,frames=1); X=np.zeros((len(P),90,160,3),np.float32); y,x=np.mgrid[2:360:4,2:640:4]; px=np.stack([x.ravel(),y.ravel()],1).astype(float)
            for i,(s,c) in enumerate(P.items()): w=e.shot('s',c); z=w.z[2::4,2::4].ravel(); q=v.unproject(px+.5,z.astype(float),c); q[z<=0]=np.nan; X[i]=q.reshape(90,160,3)
            e.close(); D[f+'_s']=np.array([int(s) for s in P]); D[f+'_x']=X; print(f,len(P),flush=True)
        np.savez_compressed(REF+'index.npz',**D)
if __name__=='__main__': main(sys.argv[1:])
