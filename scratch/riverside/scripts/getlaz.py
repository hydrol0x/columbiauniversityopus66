import json,os,sys
sys.path.insert(0,'scripts')
from rz import *
L={l[0].split('/')[-1]:l for l in json.load(open('raw/zip_laz.json'))}
for n in ['992232','990232','992235','992230','995235','990230']:
    p=f'laz/{n}.laz'
    if not os.path.exists(p): fetch(U['laz'],L[n+'.laz'],p+'.part');os.rename(p+'.part',p)
    print(n,os.path.getsize(p),flush=True)
