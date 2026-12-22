from geo import *
L={}
def P(*q): return [[x,y,None] for x,y in q]
def z(x,y): return 43.38+.0156*(y+84.2)
W=[[(-38.6,-69),(-32.8,-69),(-32.8,-61.6),(-38.6,-61.6),(-38.6,-69)],[(-31.2,-69),(-24,-69),(-24,-61.6),(-31.2,-61.6),(-31.2,-69)],[(-38.9,-80.2),(-32.8,-80.2),(-32.8,-73),(-38.9,-73),(-38.9,-80.2)],[(-31.2,-80.2),(-24,-80.2),(-24,-73),(-31.2,-73),(-31.2,-80.2)]]
E=[[(-1-x,y) for x,y in p] for p in W]
segs=[[(x,y,z(x,y)) for x,y in p] for p in W+E]
for q in ('tour:1254','tour:1266','tour:162','tour:270'):
    try: print(q,setup(q)[2]); over(f'l_{q[5:]}.jpg',q,segs,1920,1080,3840,2160,.5)
    except SystemExit as e: print(q,e)
    except Exception as e: print(q,repr(e))
