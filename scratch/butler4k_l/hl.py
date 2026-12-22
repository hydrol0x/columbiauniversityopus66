
import re,sys,subprocess
R=sys.argv[1] if len(sys.argv)>1 else '.06'
t=subprocess.run(['./holes','../butler4k/o/dump.bin','h',R],capture_output=True,text=True).stdout; open('holes.txt','w').write(t); n=open('../butler4k/o/dump.bin.txt').read().split('\n'); D={}; v=''
for l in t.split('\n'):
    if l.startswith('=='): v=l.split()[1]; print(l) if 'v' in sys.argv[2:] else None; continue
    m=re.match(r'\s+([\d.]+) m2 (\w+ id\d+ n\(.*?\)) (x\S+ y\S+ z\S+)  e.g. (.*)',l)
    if m and v!='25' and 'id2617' not in l:
        k=(m[2],m[4].split('.')[0] and m[3]); a=float(m[1])
        if a>D.get(k,(0,))[0]: D[k]=(a,v,m[4])
G={}
for (a,b),q in D.items(): G.setdefault(a,[]).append(q)
for a,q in sorted(G.items(),key=lambda x:-sum(y[0] for y in x[1])):
    i=int(re.search(r'id(\d+)',a)[1]); q.sort(reverse=True); print('%.2f'%sum(y[0] for y in q),a,n[i-2000] if i>=2000 else '',len(q),' | '.join('%.2f v%s (%s)'%y for y in q[:4]))
