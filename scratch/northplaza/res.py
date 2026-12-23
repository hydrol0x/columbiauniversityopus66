import re
R='/home/user/columbiauniversityopus66/.claude/worktrees/agent-a5a7fd7eae456067e/'
def blocks(s): return list(re.finditer(r'<<<<<<< HEAD\n(.*?)=======\n(.*?)>>>>>>> origin/main\n',s,re.S))
def go(f,fn):
    s=open(R+f).read(); b=blocks(s); out='';p=0
    for i,m in enumerate(b): out+=s[p:m.start()]+fn(i,m.group(1),m.group(2)); p=m.end()
    open(R+f,'w').write(out+s[p:]); print(f,len(b))
def world(i,a,b): return b+a.split('\n',1)[1]      # their first line, my bond line
go('src/world.cpp',world)
def lay(i,a,b):
    if i==0: L=a.split('\n'); L[0]=b.split('\n')[0]; return '\n'.join(L)
    L=a.split('\n'); T=b.split('\n'); assert 'butler' in L[1] and 'butler' in T[1]; return L[0]+'\n'+T[1]+'\n'
go('tools/campus_layout.py',lay)
def up(i,a,b): T=b.split('\n'); assert 'paleHydrangea' in T[4]; print(T[5][:60]); return '\n'.join(T[:2])+' }\n'
go('src/area_uppercampus.cpp',up)
