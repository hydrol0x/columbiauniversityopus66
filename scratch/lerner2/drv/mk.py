# mk.py LIST VIEW ... : writes the list for --shots
import sys; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad'); import film as F
L=[]
for q in sys.argv[2:]:
    if '=' in q: n,c=q.split('='); p='overcast'; 
    else: f,s=F.view(q); c=','.join('%.4f'%a for a in F.cam(f,s)); p=F.preset(f,s); n='%s_%04d'%(f,int(s))
    if '@' in n: n,p=n.split('@')
    L.append(n+' '+p+' '+c.replace(',',' '))
open(sys.argv[1],'w').write('\n'.join(L)+'\n')
