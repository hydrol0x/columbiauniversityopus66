"""cg.py FILM OUTDIR SEC,SEC,...: renders solved frames with linear light, lines the film up, and keeps 4 x 4 blocks of one material: film colour, our light, our albedo, normal, place, building. Run from a work tree on the rented machine."""
import sys, os, json, struct
os.environ['MEASURE']='2'; S='/tmp/claude-0/s/948675706019/scratchpad/'; sys.path.insert(0,'tools')
import cv2, numpy as np, video_match as v, light_fit as F
v.R=os.getcwd()
def footprints():        # raster of building numbers, half a metre a cell
    fn=S+'colour/bins.npz'
    if os.path.exists(fn): q=np.load(fn); return q['g'],q['b']
    d=open('assets/world/buildings.bin','rb').read(); p=0; bl=[0]; X0,Y0,W,H=-700,-900,2800,4600; m=np.zeros((H,W),np.int32)
    def g(f):
        nonlocal p; r=struct.unpack_from('<'+f,d,p); p+=struct.calcsize('<'+f); return r
    def st():
        nonlocal p; n=g('B')[0]; p+=n
    n=g('i')[0]
    for i in range(n):
        b=g('iii')[0]; z=g('ffff'); [st() for _ in range(4)]; k=g('i')[0]; bl.append(b)
        for j in range(k):
            t,c=g('BB'); q=np.array(g('%dh'%(3*c))).reshape(-1,3)*.01; a=np.stack([(q[:,0]+z[2]-X0)*2,(q[:,1]+z[3]-Y0)*2],1).round().astype(np.int32)
            if len(a) and abs(a).max()<9000: cv2.fillPoly(m,[a],i+1)
    assert p==len(d)
    e=m.copy()
    for _ in range(5): o=cv2.dilate(e.astype(np.float32),np.ones((3,3))); e=np.where(e>0,e,o.astype(np.int32))
    np.savez_compressed(fn,g=e,b=np.array(bl)); return e,np.array(bl)
if __name__=='__main__':
    film,out,secs=sys.argv[1:4]; os.makedirs(out,exist_ok=True); REF=S+'refvid/'; P=json.load(open(REF+film+'.poses.json')); fov,k1,k2=json.load(open(REF+'lens.json'))[film]; v.FOV,v.K1,v.K2=fov,k1,k2
    os.environ['FILMCAM']='1' if film=='tour' else '0'; G,B=footprints(); v.W,v.H=640,360; e=v.Engine('/tmp/cg%d'%os.getpid(),tex=int(os.environ.get('TEX','512')),frames=int(os.environ.get('FRAMES','10')))
    for s in secs.split(','):
        try:
            pre=v.light(s) if film=='tour' else 'overcast'; c=P[s]; w=e.shot('s',c,pre); q=np.fromfile(e.out+'/s.lin','<f4'); p=q[1:].reshape(360,640,12)[::-1]
            i=cv2.imread(f'{REF}{film}/f_{int(s)//2+1:04d}.jpg'); i=cv2.imread(f'{S}all/f_{int(s)//2+1:04d}.jpg') if i is None and film=='tour' else i; v.W,v.H=1920,1080; f=v.undistort(cv2.resize(i,(1920,1080),interpolation=cv2.INTER_AREA),fov,k1) if k1 else cv2.resize(i,(1920,1080),interpolation=cv2.INTER_AREA); f=cv2.resize(f,(640,360),interpolation=cv2.INTER_AREA); v.W,v.H=640,360
            al,seen=F.align(f,w.rgb); hdr=p[...,:3].astype(np.float32); ok=cv2.erode((f.max(-1)>4).astype(np.uint8),np.ones((5,5)))>0; geo=w.z>0; idm=w.id[...,0].astype(int)-1; one=geo&ok&(seen>.45)&(p[...,7:10].max(-1)<.02)
            for t in ((0,1),(1,0),(0,-1),(-1,0)): one&=np.roll(idm,t,(0,1))==idm
            m=F.blocks(one.astype(float))[...,0]>.99
            y,x=np.mgrid[0:90,0:160]; r2=(((x+.5)/160-.5)*640/360*.8)**2+((y+.5)/90-.5)**2; g=F.glare(hdr)
            z=F.blocks(w.z)[...,0]; uv=np.stack([x*4+2.,y*4+2.],-1).reshape(-1,2); X=v.unproject(uv,z.ravel().astype(float),np.array(c,float)).reshape(90,160,3)
            n=F.blocks(w.id[...,1:].astype(np.float32)/127.5-1); j=np.clip(((X[...,1]+900-.3*n[...,1])*2).astype(int),0,G.shape[0]-1); k=np.clip(((X[...,0]+700-.3*n[...,0])*2).astype(int),0,G.shape[1]-1); b=G[j,k]
            sky=cv2.erode((F.blocks((~geo&ok).astype(float))[...,0]>.99).astype(np.uint8),np.ones((3,3)))>0
            np.savez_compressed(f'{out}/{film}_{int(s):04d}.npz',sec=int(s),lum=q[0],cam=np.array(c),h=F.blocks(hdr)[m].astype(np.float32),g=g[m].astype(np.float32),u=F.blocks(al)[m].astype(np.float32),r=F.blocks(w.rgb)[m].astype(np.float32),a=F.blocks(p[...,3:6])[m].astype(np.float32),n=n[m].astype(np.float32),x=X[m].astype(np.float32),z=z[m].astype(np.float32),m=F.blocks(idm.astype(float))[...,0][m].round().astype(np.int16),b=B[b[m]],r2=r2[m].astype(np.float32),yx=np.stack([y[m],x[m]],1).astype(np.int16),us=F.blocks(f)[sky].astype(np.float32),rs=F.blocks(w.rgb)[sky].astype(np.float32))
        except Exception as ex: print(s,repr(ex)[:200],flush=True)
    e.close()
