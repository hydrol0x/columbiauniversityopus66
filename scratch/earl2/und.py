import sys,os,cv2; S='/tmp/claude-0/s/948675706019/scratchpad/'; W='/home/user/columbiauniversityopus66/.claude/worktrees/agent-a0317480ab8ea0e40'
q=sys.argv[1:]; sys.argv=['film.py']; os.chdir(W); src=open(S+'film.py').read(); i=src.find('\na=sys.argv'); g={}; exec(src if i<0 else src[:i],g)
for t in q: f,s=g['view'](t); cv2.imwrite(f'{S}earl2/u_{f}_{s}.jpg',g['film'](f,s),[1,93]); print(t,g['cam'](f,s))
