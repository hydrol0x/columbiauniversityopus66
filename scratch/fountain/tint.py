# tint.py name=fr,fg,fb ... : multiply the linear colour of stone tints in area_fountain.cpp
import re,sys
p='/home/user/columbiauniversityopus66/.claude/worktrees/agent-af31096ce51e87281/src/area_fountain.cpp'; s=open(p).read(); lin=lambda c:c*c*(.3*c+.7)
def inv(l):
    a,b=0,1.3
    for _ in range(40):
        m=(a+b)/2
        if lin(m)<l:a=m
        else:b=m
    return a
i=s.index("const Tint wall{"); j=s.index(";",i); L=s[i:j]
for q in sys.argv[1:]:
    k,v=q.split('='); v=[float(x) for x in v.split(',')]; m=re.search(r'\b%s\{(\d+), (\d+), (\d+)\}'%k,L); c=[int(x) for x in m.groups()]; n=[min(255,round(255*inv(lin(c[a]/255)*v[a]))) for a in range(3)]; print(k,c,n); L=L.replace(m.group(0),'%s{%d, %d, %d}'%(k,*n))
open(p,'w').write(s[:i]+L+s[j:])
