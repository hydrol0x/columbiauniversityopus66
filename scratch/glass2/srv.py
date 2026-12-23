import subprocess,os,sys,time,glob
R=os.getcwd(); D='/tmp/gl2'; os.makedirs(D,exist_ok=True); [os.remove(f) for f in glob.glob(D+'/*')]
W=dict(os.environ); W.update([a.split('=') for a in sys.argv[2:]]); out='/tmp/gl2out'; os.makedirs(out,exist_ok=True); W['LOSSLESS']='1'; W['FILMCAM']=sys.argv[1] if len(sys.argv)>1 else '1'; tag=W['FILMCAM']
subprocess.run(['cp',R+'/build/morningside',D+'/eng'+tag]); os.makedirs(R+'/build',exist_ok=True)
subprocess.run(['cp',R+'/build/morningside',R+'/build/eng'+tag])
p=subprocess.Popen(['xvfb-run','-a','-s','-screen 0 1280x800x24',R+'/build/eng'+tag,'--tex','1024','--shots','-',out,'--size','1920','1080','--frames','14'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=open(D+'/err'+tag,'w'),text=True,env=W)
t0=time.time()
while time.time()-t0<float(os.environ.get('LIFE','2400')) and p.poll() is None:
    q=D+'/req'+tag
    if not os.path.exists(q): time.sleep(.2); continue
    L=open(q).read().splitlines(); os.remove(q); t0=time.time()
    if L and L[0]=='quit': break
    for l in L:
        p.stdin.write(l+'\n'); p.stdin.flush()
        if l=='reload': continue
        while True:
            r=p.stdout.readline()
            if not r or r.startswith('done'): break
        n=l.split()[0]; dst=[x for x in l.split('#')][-1].strip() if '#' in l else None
    open(D+'/ok'+tag,'w').write('1')
p.stdin.close(); time.sleep(1); p.kill()
