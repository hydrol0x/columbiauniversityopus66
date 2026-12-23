import sys,numpy as np; S='/tmp/claude-0/s/948675706019/scratchpad/'; sys.path.insert(0,S); import filmcam as fc; v=fc.v; a=fc.flat('tour',68); b=fc.flat('tour',70)
fn=[n for n in dir(v) if 'match' in n]; print(fn)
import traceback
try: r=v._match(a,b) if hasattr(v,'_match') else None; print(None if r is None else len(r[0]))
except Exception: traceback.print_exc()
print(len(v.match(a,b)[0]))
