# row.py name key=r,g,b key=v ... : change colours or dates of one kind in src/seasons.cpp
import sys,re
p='src/seasons.cpp'; s=open(p).read(); C=['young','early','full','full2','petal']; D=['bloom0','bloom1','bloom2','bloom3','leaf0','leaf1','turn0','turn1','fall0','fall1']
f=lambda c:('%.2ff'%c).replace('0.','.') if 0<c<1 else '%gf'%c if c!=int(c) else '%d'%c
def do(name,kv):
    global s
    i=s.index('{"%s",'%name); j=s.index('\n',i); l=s[i:j]; h=l.index(','); rest=l[h+1:]; tok=re.findall(r"\{[^{}]*\}|[^,{}]+",rest); tok=[t.strip() for t in tok if t.strip()]
    for a in kv:
        k,v=a.split('='); v=[float(x) for x in v.split(',')]
        if k in C: tok[10+C.index(k)]='{%s}'%', '.join(f(c) for c in v)
        elif k=='share': tok[17]=f(v[0])
        elif k=='patchy': tok[18]=f(v[0])
        else: tok[D.index(k)]='%d'%v[0]
    s=s[:i]+l[:h+1]+' '+', '.join(tok)+'},'+s[j:]; k=s.index('\n',i); print(s[i:k])
cur=None; kv=[]
for a in sys.argv[1:]+['--']:
    if '=' in a: kv.append(a)
    else:
        if cur and kv: do(cur,kv)
        cur=a; kv=[]
open(p,'w').write(s)
