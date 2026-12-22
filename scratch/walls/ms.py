# MatSynth access with a fallback that decodes the whole column of the row group (memory only)
import sys,io,os,time,threading
os.chdir('/tmp/claude-0/s/948675706019/scratchpad');sys.path.insert(0,'.')
from msget import grab,IDX
from hfrange import RF
import pyarrow.parquet as pq
from PIL import Image
L=threading.Lock()
def get(n,c):
    assert IDX[n]['metadata']['license']=='CC0',n
    try: b=grab(n,c);im=Image.open(io.BytesIO(b));im.load();return im
    except Exception as e:
        with L:
            r=IDX[n];f=RF(r['file']);t=pq.ParquetFile(f,buffer_size=1<<20).read_row_group(0,columns=[c]);x=t.column(0)[r['i']].as_py();del t
            print('  full column for',n,c,f'{f.got/1e6:.0f}MB',repr(e)[:50],flush=True)
            im=Image.open(io.BytesIO(x['bytes']));im.load();return im
