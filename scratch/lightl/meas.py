# meas.py LIST OUT W H FRAMES TEX : morningside xvfb-run; renders twice (with the sun, without) and leaves OUT/NAME.jpg + OUT/NAME.npz (linear light with sun, without, albedo, material, depth)
import sys,os,subprocess,struct,numpy as np
L,O,W,H,F,T=sys.argv[1:7]; W=int(W);H=int(H); os.makedirs(O,exist_ok=True); names=[l.split()[0] for l in open(L) if l.strip()]; R={}
for so in (0,1):
    d=O+('/off' if so else '/on'); os.makedirs(d,exist_ok=True); e=dict(os.environ,MEASURE='2'); e.pop('SUNOFF',None)
    if so: e['SUNOFF']='1'
    r=subprocess.run(['xvfb-run','-a','-s','-screen 0 1280x800x24','./build/morningside','--tex',T,'--shots',L,d,'--size',str(W),str(H),'--frames',F],env=e,capture_output=True,text=True)
    for l in r.stderr.splitlines()+r.stdout.splitlines():
        if l.startswith('LIGHT') and not so: print(l)
        if 'rror' in l: print(l[:300])
    for n in names:
        p=d+'/'+n
        if not os.path.exists(p+'.lin'): print('no',p); continue
        a=np.fromfile(p+'.lin',np.float32); q=a[1:].reshape(-1,12); hh=len(q)//(W*H); 
        if hh!=1: print('size',len(q)); 
        q=q.reshape(H,W,12)[::-1]; os.remove(p+'.lin')
        if not so:
            m=open(p+'.msr','rb').read(); R[n]=dict(on=q[...,:3].astype(np.float16),alb=q[...,3:6].astype(np.float16),lum=a[0],msr=np.frombuffer(m,np.uint8)); os.remove(p+'.msr'); os.replace(p+'.jpg',O+'/'+n+'.jpg')
        else:
            R[n]['off']=q[...,:3].astype(np.float16); np.savez_compressed(O+'/'+n+'.npz',**R[n]); 
            for x in ('.msr','.jpg'):
                if os.path.exists(p+x): os.remove(p+x)
