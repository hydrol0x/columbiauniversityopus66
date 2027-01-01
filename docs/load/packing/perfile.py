import sys,struct,zlib,re,random,json,os
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
S='PLACE/';sys.path.insert(0,S);sys.path.insert(0,S+'pyz')
import brotli,zstandard
from flt import pick,variants
def job(x):
    n,rows,now=x;out=[];e=0
    for raw,c,s,enc,idx in rows:
        e+=len(enc);out.append(enc if idx else pick(raw,c,s))
    b=b''.join(out);rest=os.path.getsize(S+'inter/build-web/cooked1/'+n)-e
    P=[b[i:i+(1<<21)] for i in range(0,len(b),1<<21)]     # parts as large as the loader takes them
    return n,now,e,rest,sum(len(zlib.compress(p,9)) for p in P),sum(len(brotli.compress(p,quality=11,lgwin=22)) for p in P),sum(len(zstandard.ZstdCompressor(level=19).compress(p)) for p in P)
if __name__=='__main__':
    E=[json.loads(l) for l in open(S+'kd_50/wait-1-50-1.jsonl')];T=[e for e in E if e['kind']=='mark' and e['name']=='in'][0]['start'];Z=defaultdict(int)
    for e in E:
        if e['kind']=='came' and e['start']<=T and e['name'].endswith('.blk'): Z[e['name'][7:]]+=e['bytes']
    f=open(S+'rows.bin','rb');G=defaultdict(list)
    while True:
        nm=f.read(40)
        if len(nm)<40: break
        kd,n,s,l=struct.unpack('<4I',f.read(16));nm=nm.rstrip(b'\0').decode()
        if nm in Z: G[nm].append((f.read(n*s),n,s,f.read(l),kd==105))
        else: f.seek(n*s+l,1)
    random.seed(8);K=defaultdict(list)
    for n in G: K[re.match('[a-z]+',n).group(0)].append(n)
    J=[]
    for k,l in K.items():
        random.shuffle(l);z=0
        for n in l:
            if z>4e6 and len(l)>6: break
            J.append((n,G[n],Z[n]));z+=Z[n]
    R=defaultdict(lambda:[0]*6)
    with ProcessPoolExecutor(4) as X:
        for n,now,e,rest,d,b,zs in X.map(job,J):
            k=re.match('[a-z]+',n).group(0);full=os.path.getsize(S+'inter/build-web/cooked1/'+n)
            if rest<0 or rest>.35*full: R[k][5]+=1; continue      # dumped twice or not wholly
            r=R[k];r[0]+=1;r[1]+=now;r[2]+=d+rest*.6;r[3]+=b+rest*.5;r[4]+=zs+rest*.55
    tot=defaultdict(int)
    for n,z in Z.items(): tot[re.match('[a-z]+',n).group(0)]+=z
    print('kind         files  now% deflate brotli zstd (rows sorted) | MB before the door now -> with brotli   left out')
    A=B=C=0
    for k in sorted(tot,key=lambda k:-tot[k]):
        r=R[k];ok=r[1]>0;x=[r[i]/r[1] for i in (2,3,4)] if ok else [1,.93,.96];A+=tot[k];B+=tot[k]*x[1];C+=tot[k]*x[0]
        print(f'{k:12s} {r[0]:4d}   100 {x[0]*100:6.1f} {x[1]*100:6.1f} {x[2]*100:6.1f} | {tot[k]/1e6:6.2f} -> {tot[k]*x[1]/1e6:6.2f}   {r[5]}'+('' if ok else '   (not measured, taken as 93 %)'))
    print('sum',round(A/1e6,1),'sorted + deflate',round(C/1e6,1),'sorted + brotli',round(B/1e6,1))
