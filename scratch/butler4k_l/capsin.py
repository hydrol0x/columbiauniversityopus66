o=[]
for l in open('/home/user/columbiauniversityopus66/.claude/worktrees/agent-a56a5d1cf919fb7a4/assets/world/caps.txt'):
    f=l.split(); a=list(map(float,f[:4]))
    if -41.2<(a[0]+a[2])/2<40 and -261.5<(a[1]+a[3])/2<-208.8: o.append((round((a[2]-a[0])*(a[3]-a[1]),2),l.strip()))
o.sort(reverse=True); print(len(o)); print('\n'.join(map(str,o[:14])))
