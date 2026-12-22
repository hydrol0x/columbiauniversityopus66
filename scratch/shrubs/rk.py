# rk.py A B: per frame rank of two runs, then the triangles of the stills
import re,sys
def rk(f): return {m[0]:(float(m[1]),float(m[2])) for m in re.findall(r'(\d+)s\s+colour\s+([\d.]+)\s+structure\s+([\d.]+)',open(f).read())}
A,B=sys.argv[1:]; a,b=rk(A+'.txt'),rk(B+'.txt')
print(' '.join(f'{k}:{a[k][0]}>{b[k][0]}' for k in sorted(a,key=int) if k in b)); n=[k for k in a if k in b]; print('mean',*[round(sum(d[k][i] for k in n)/len(n),3) for d in (a,b) for i in (0,1)])
