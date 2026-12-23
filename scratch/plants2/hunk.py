import subprocess,sys
f=sys.argv[1]; ks=[int(x) for x in sys.argv[2].split(',')]
import tempfile
t=[]
for n in (2,1,3):
    p=tempfile.mktemp(dir='/tmp/claude-0/s/948675706019/scratchpad/plants2'); open(p,'w').write(subprocess.run(['git','show',f':{n}:{f}'],capture_output=True,text=True).stdout); t.append(p)
o=subprocess.run(['git','merge-file','-p','--diff3',*t],capture_output=True,text=True).stdout.split('\n'); h=0; on=False
for l in o:
    if l.startswith('<<<<<<<'): h+=1; on=h in ks; print('OURS') if on else 0; continue
    if l.startswith('|||||||'): print('BASE') if on else 0; continue
    if l.startswith('======='): print('THEIRS') if on else 0; continue
    if l.startswith('>>>>>>>'): on=False; continue
    if on: print(l)
import os
for p in t: os.remove(p)
