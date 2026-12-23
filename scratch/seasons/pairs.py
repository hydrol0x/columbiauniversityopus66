# photo | ours for the solved cameras; pairs.py OUT.jpg n[:preset] ...
import sys,json,cv2,numpy as np,subprocess,os
sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/seasons'); import pcam
sys.argv[1:2]=[sys.argv[1].replace('/seasons/','/seasons_private/')]
S=pcam.S; L=pcam.L; PC=json.load(open(pcam.PF)); W,H=960,540; jobs=[]
for a in [q for q in sys.argv[2:]]:
    n,p=(a.split(':',1)+['clear'])[:2]; d=L[int(n)][0]; day=d[5:7]+d[8:10]; jobs.append((n,('at:%s-%s:%s'%(day,d[11:13]+d[14:16],p) if p in ('clear','veil','fair','broken','overcast','wet') else p+'@'+day),day))
lst=pcam.D+'/p.txt'; open(lst,'w').write('\n'.join(f'p{n} {p} '+' '.join('%.3f'%v for v in PC[n]['cam']) for n,p,d in jobs)+'\n')
r=subprocess.run([S+'/slot','xvfb-run','-a','-s','-screen 0 1280x800x24','./build/morningside','--tex','1024','--shots',lst,pcam.D,'--size',str(W),str(H),'--frames','8'],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
print('\n'.join(l for l in r.stdout.split('\n') if 'rror' in l))
rows=[]
for n,p,d in jobs:
    a=pcam.photo(int(n),W,H); b=cv2.imread(f'{pcam.D}/p{n}.jpg'); cv2.putText(a,f'{n}  {d}',(10,530),0,.8,(0,255,255),2); rows.append(np.hstack([a,b]))
cv2.imwrite(sys.argv[1],np.vstack(rows),[1,87])
