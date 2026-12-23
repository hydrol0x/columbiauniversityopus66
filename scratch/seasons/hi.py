# hi.py OUT.jpg n:preset:x0,y0,x1,y1 ... : photo over ours in 1920 x 1080 pixels, cut to the box (percent)
import sys,json,cv2,numpy as np,subprocess
sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/seasons'); import pcam
sys.argv[1:2]=[sys.argv[1].replace('/seasons/','/seasons_private/')]
PC=json.load(open(pcam.PF)); W,H=1920,1080; J=[]
for a in sys.argv[2:]:
    n,p,b=a.split(':'); d=pcam.L[int(n)][0]; day=d[5:7]+d[8:10]
    if '@' in p: p,day=p.split('@')
    if p in ('clear','veil','fair','broken','overcast','wet'): p='at:%s-%s:%s'%(day,d[11:13]+d[14:16],p); day=''
    J.append((n,p,day,[float(v) for v in b.split(',')]))
f=pcam.D+'/hi.txt'; open(f,'w').write('\n'.join(f'hi{k}_{n} {p}{"@"+d if d else ""} '+' '.join('%.3f'%v for v in PC[n]['cam']) for k,(n,p,d,b) in enumerate(J))+'\n')
r=subprocess.run([pcam.S+'/slot','xvfb-run','-a','-s','-screen 0 1920x1080x24','./build/morningside','--tex','1024','--shots',f,pcam.D,'--size',str(W),str(H),'--frames','8'],stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True); print('\n'.join(l for l in r.stdout.split('\n') if 'rror' in l))
R=[]
for k,(n,p,d,(x0,y0,x1,y1)) in enumerate(J):
    c=[m[int(H*y0/100):int(H*y1/100),int(W*x0/100):int(W*x1/100)] for m in (pcam.photo(int(n),W,H),cv2.imread(f'{pcam.D}/hi{k}_{n}.jpg'))]; v=np.hstack(c) if c[0].shape[1]<900 else np.vstack(c); R.append(v)
M=max(v.shape[1] for v in R); cv2.imwrite(sys.argv[1],np.vstack([cv2.copyMakeBorder(v,4,4,0,M-v.shape[1],cv2.BORDER_CONSTANT) for v in R]),[1,90])
