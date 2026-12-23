# rend.py OUTDIR PRESET KEY[:u,v,w] ... : our render at the photographs' cameras, full or cut-out, 4096x1856 scaled
import sys,os,json,cv2,numpy as np,subprocess
S='/tmp/claude-0/s/948675706019/scratchpad/'; W=os.getcwd()
out,preset=sys.argv[1:3]; ks=sys.argv[3:]; j=json.load(open(S+'earl2/cam.json')); os.makedirs(out,exist_ok=True)
sz={'14':(2048,928),'08':(2048,928),'07':(2048,928)}; A=dict(a.split('=') for a in ks if '=' in a); ks=[a for a in ks if '=' not in a]; tex=A.get('TX','2048'); f=float(A.get('SC','1'))
for k in ks:
    c=j[k]; w,h=[int(q*f) for q in sz[k]]; open(out+'/l.txt','w').write(f'r{k} {preset} '+' '.join('%.4f'%q for q in c)+'\n')
    r=subprocess.run(['xvfb-run','-a','-s','-screen 0 1280x800x24',W+'/build/morningside','--tex',tex,'--shots',out+'/l.txt',out,'--size',str(w),str(h),'--frames',A.get('FR','12')],capture_output=True,text=True); t=r.stdout+r.stderr
    print(k,[l for l in t.splitlines() if 'error' in l.lower() or 'warn' in l.lower() or 'earl' in l][:8], r.returncode)
