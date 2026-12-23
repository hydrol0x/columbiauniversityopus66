import re
R='/home/user/columbiauniversityopus66/.claude/worktrees/agent-a5a7fd7eae456067e/'
def go(f,fn):
    s=open(R+f).read(); b=list(re.finditer(r'<<<<<<< HEAD\n(.*?)=======\n(.*?)>>>>>>> origin/main\n',s,re.S)); out='';p=0
    for i,m in enumerate(b): out+=s[p:m.start()]+fn(i,m.group(1),m.group(2)); p=m.end()
    open(R+f,'w').write(out+s[p:]); print(f,len(b))
def up(i,a,b):
    if i==0: assert '{27.7f, 175.66f}' in a; return a.replace('{27.7f, 175.66f}','{27.46f, 175.66f}')
    if i==2: return b.split('\n')[0]+'\n'+a.split('\n',1)[1]
    j=a.index('    // Le Marteleur'); return a[:j]
go('src/area_uppercampus.cpp',up)
go('tools/campus_layout.py',lambda i,a,b: b.split('\n')[0]+'\n'+a.split('\n',1)[1])
def wk(i,a,b): print('WALK',a,'---',b); return b+a
go('tests/walks.txt',wk)
