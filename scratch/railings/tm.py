# token-level three-way merge: split long lines after ; { } , so that edits in different statements do not collide
import subprocess,sys,re,os
T='/tmp/claude-0/s/948675706019/scratchpad/railings/mg/'
def show(st,p): return subprocess.run(['git','show',f':{st}:{p}'],capture_output=True).stdout.decode()
M='\x01'
def sp(s): return re.sub(r'([;{}])(?!\n)',lambda m:m.group(1)+M+'\n',s)
def js(s): return s.replace(M+'\n','')
for p in sys.argv[1:]:
    for st,n in ((1,'b'),(2,'o'),(3,'t')): open(T+n,'w').write(sp(show(st,p)))
    r=subprocess.run(['git','merge-file','-p','--diff3','-L','OURS','-L','BASE','-L','THEIRS',T+'o',T+'b',T+'t'],capture_output=True)
    out=r.stdout.decode(); n=len(re.findall(r'^<<<<<<< OURS',out,re.M)); print(p,'conflicts',n)
    q=T+p.replace('/','_')
    if n==0: open(p,'w').write(js(out)); subprocess.run(['git','add',p])
    else: open(q+'.c','w').write(out)
