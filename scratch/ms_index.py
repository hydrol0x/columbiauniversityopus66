import json,sys,os,concurrent.futures as cf,collections,pyarrow.parquet as pq
from hfrange import RF
P='raw/matsynth.json';rows=json.load(open(P)) if os.path.exists(P) else [];have={r['file'] for r in rows}
files=[f'data/train-{i:05d}-of-00431.parquet' for i in range(431)]
def one(p):
    try:
        f=RF(p);q=pq.ParquetFile(f);o=[]
        for g in range(q.num_row_groups):
            for i,r in enumerate(q.read_row_group(g,columns=['name','category','metadata']).to_pylist()): o.append(dict(file=p,rg=g,i=i,**r))
        return o,f.got
    except Exception as e: return [],repr(e)
import time;t=time.time();b=0
with cf.ThreadPoolExecutor(8) as ex:
    todo=[f for f in files if f not in have]
    for k in range(0,len(todo),32):
        if time.time()-t>80: break
        for o,g in ex.map(one,todo[k:k+32]):
            rows+=o
            if isinstance(g,str): print(g[:200])
            else: b+=g
json.dump(rows,open(P,'w'),default=str)
print(len(rows),len({r['file'] for r in rows}),b/1e6,'MB');print(collections.Counter(r['category'] for r in rows));print(str(rows[0])[:500])
