import sys; sys.path.insert(0,'.'); import post as p
s=open('/home/user/columbiauniversityopus66/.claude/worktrees/agent-ad4dcfa6aab18a94c/tools/campus_layout.py').read(); a=s.index('for x, y in ((-37.0, -100.5)'); e=s.index('# benches: long granite'); L=[]
def pt(k,x,y,h=0,t='a',**kw): L.append((k,x,y,t))
exec(s[a:e]); L+=[("lamp",x,-144.6,'a') for x in (51,60,69)]
mv={(-49.6,-200):(-50.3,-189.9),(-49.6,-216):(-41,-204.3)}
o=open('lamps.txt','w')
for k,x,y,t in L:
    x,y=mv.get((x,y),(x,y)); o.write('%s %.3f %.3f %.3f 0 1.0 0\n'%({'a':'campus_lamp','b':'campus_lamp_b','c':'campus_lamp_c'}[t],x,y,p.gz(x,y)))
print(len(L))
