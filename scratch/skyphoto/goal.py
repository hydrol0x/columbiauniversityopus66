import sys,re,subprocess,numpy as np
S='/tmp/claude-0/s/948675706019/scratchpad/skyphoto/'; D=sys.argv[1]; ids=sys.argv[2:]
t=subprocess.run(['python3',S+'skychk.py',D]+ids,capture_output=True,text=True).stdout; q=[]
for l in t.split('\n'):
    if l.strip().startswith('sky'):
        n=re.findall(r'L\s+([\d.]+)\s+C\s+([\d.]+)',l)[-2:]; q.append([float(n[0][0])-float(n[1][0]),float(n[0][1])-float(n[1][1])])
print('sky      n %d  median error L %.1f C %.1f'%(len(q),*np.median(abs(np.array(q)),0)))
t=subprocess.run(['python3',S+'cm.py',D]+ids,capture_output=True,text=True).stdout
for m,k in (('LIMESTONE','sun'),('LIMESTONE','shade'),('BRICK_HALL','sun'),('BRICK_HALL','shade'),('LAWN','sun'),('LAWN','shade')):
    q=[]
    for l in t.split('\n'):
        if re.match(r'\s+%s\s+%s '%(m,k),l):
            n=[float(x) for x in re.findall(r'Lab\s+([-\d.]+)\s+([-\d.]+)\s+([-\d.]+)',l)[0]]+[float(x) for x in re.findall(r'ours\s+([-\d.]+)\s+([-\d.]+)\s+([-\d.]+)',l)[0]]; q.append([n[0]-n[3],np.hypot(n[1],n[2])-np.hypot(n[4],n[5]),n[5]-n[2]])
    if q: q=np.array(q); print('%-16s n %d  median error L %.1f C %.1f | bias b %.1f'%(m+' '+k,len(q),np.median(abs(q[:,0])),np.median(abs(q[:,1])),np.median(q[:,2])))
