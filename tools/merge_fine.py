# After a merge with conflicts: joins the files named (or all that are in conflict) once more, statement by statement instead of line by line, for lines here are long and both sides change different parts of one. What is left is printed
# and stands in the file between @@@<n<OURS@@@ ... @@@=THEIRS@@@ ... @@@>n>@@@.   python3 tools/merge_fine.py [FILE ...]
import re,subprocess,sys,tempfile
S=tempfile.mkdtemp()+'/'
def show(n,f): return subprocess.run(['git','show',f':{n}:{f}'],capture_output=True).stdout.decode()
def sp(t): return ''.join(x.replace('\n','\x01')+'\n' for x in re.split(r'(?<=[;{}\n,])',t) if x)
def un(t): return t.replace('\n','').replace('\x01','\n')
for f in sys.argv[1:] or subprocess.run(['git','diff','--name-only','--diff-filter=U'],capture_output=True).stdout.decode().split():
    for n,k in ((1,'b'),(2,'o'),(3,'t')): open(S+k,'w').write(sp(show(n,f)))
    r=subprocess.run(['git','merge-file','-p','--diff3','-L','OURS','-L','BASE','-L','THEIRS',S+'o',S+'b',S+'t'],capture_output=True); t=r.stdout.decode(); n=t.count('<<<<<<< OURS\n'); print(f,'conflicts',n)
    if not n: open(f,'w').write(un(t)); continue
    out='';pos=0
    for i,m in enumerate(re.finditer(r'<<<<<<< OURS\n(.*?)\|\|\|\|\|\|\| BASE\n(.*?)=======\n(.*?)>>>>>>> THEIRS\n',t,re.S)):
        out+=un(t[pos:m.start()]); pos=m.end(); tail=out[-120:]
        print(f'  [{i}] after …{tail!r}\n     OURS   {un(m[1])[:900]!r}\n     BASE   {un(m[2])[:900]!r}\n     THEIRS {un(m[3])[:900]!r}')
        out+=f'@@@<{i}<OURS@@@{un(m[1])}@@@=THEIRS@@@{un(m[3])}@@@>{i}>@@@'
    out+=un(t[pos:]); open(f,'w').write(out)
