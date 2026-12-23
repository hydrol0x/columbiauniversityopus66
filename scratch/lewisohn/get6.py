import re,sys,os
src=open('/home/user/columbiauniversityopus66/.claude/worktrees/agent-ab6b09d27a6f66bde/tools/fetch_refs.py').read().replace('\nmain()\n','\n')
exec(src)
out='/tmp/claude-0/s/948675706019/scratchpad/refs/lewisohn'
L=[('a/a5/Columbia_University_1910.jpg'),('b/b1/Columbia_University_Court_Yard_01.jpg'),('d/d9/ColumbiaCampusSunset.JPG'),('7/7c/ColumbiaUNYC1915.jpg'),('6/6e/Lewisohn_Hall%2C_Columbia_University.jpg'),('c/c3/PSM_V70_D097_Columbia_university_school_of_mines.jpg')]
order=[4,5,0,3,1,2]
for k in order:
    n=L[k].split('/')[-1]
    for u in (f'https://thumb.wikimedia.org/wikipedia/commons/thumb/{L[k]}/1280px-{n}',f'https://thumb.wikimedia.org/wikipedia/commons/thumb/{L[k]}/960px-{n}',f'https://upload.wikimedia.org/wikipedia/commons/{L[k]}'):
        b=get(u)
        if b and b[:2]==b'\xff\xd8':
            open(f'{out}/{k:02d}.jpg','wb').write(b); open(f'{out}/index.txt','a').write(f'{k:02d}.jpg  {n}  via {u}\n'); print(k,n,len(b),flush=True); break
