import sys,re
src=open('/home/user/columbiauniversityopus66/.claude/worktrees/agent-ab65d546a586b0b83/tools/fetch_refs.py').read().rsplit('\nmain()',1)[0]; exec(src)
for o,u in zip(sys.argv[1::2],sys.argv[2::2]):
    b=get(u); im=cv2.imdecode(np.frombuffer(b,np.uint8),1) if b else None
    if im is None: print('none',u); continue
    print(o,im.shape); s=min(1,2400/max(im.shape[:2])); cv2.imwrite(o,cv2.resize(im,None,fx=s,fy=s,interpolation=cv2.INTER_AREA))
