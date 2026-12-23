# conf.py FILE [MAX]: for every conflict hunk, what each side changed against the base, line by line and word by word
import subprocess,sys,difflib,re
f=sys.argv[1]; M=int(sys.argv[2]) if len(sys.argv)>2 else 420
def show(n): return subprocess.run(['git','show',f':{n}:{f}'],capture_output=True,text=True).stdout
import tempfile,os
t=[]
for n in (2,1,3):
    p=tempfile.mktemp(); open(p,'w').write(show(n)); t.append(p)
o=subprocess.run(['git','merge-file','-p','--diff3',*t],capture_output=True,text=True).stdout.split('\n')
def words(a,b):
    A=re.findall(r'\w+|\s+|[^\w\s]',a); B=re.findall(r'\w+|\s+|[^\w\s]',b); r=[]
    for op,i,j,k,l in difflib.SequenceMatcher(None,A,B,autojunk=False).get_opcodes():
        if op!='equal': r.append(f"   @{len(''.join(A[:i]))} -[{''.join(A[i:j])[:M]}] +[{''.join(B[k:l])[:M]}]")
    return r
i=0;h=0
while i<len(o):
    if o[i].startswith('<<<<<<<'):
        h+=1; a=[];b=[];c=[];cur=a;s=i;i+=1
        while not o[i].startswith('>>>>>>>'):
            if o[i].startswith('|||||||'): cur=b
            elif o[i].startswith('=======') : cur=c
            else: cur.append(o[i])
            i+=1
        print(f'--- hunk {h} (ours {len(a)}, base {len(b)}, theirs {len(c)} lines)')
        for nm,x in (('OURS',a),('THEIRS',c)):
            print(' '+nm)
            for op,p,q,k,l in difflib.SequenceMatcher(None,b,x,autojunk=False).get_opcodes():
                if op=='equal': continue
                if op=='replace' and q-p==l-k:
                    for u,v in zip(b[p:q],x[k:l]): print('  ~ '+u[:70]); print('\n'.join(words(u,v)[:14]))
                else:
                    for u in b[p:q]: print('  - '+u[:M])
                    for v in x[k:l]: print('  + '+v[:M])
    i+=1
for p in t: os.remove(p)
