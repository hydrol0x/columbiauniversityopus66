from place import *; import multiprocessing as mp
SEED=eval(open('seed.txt').read())
def one(a):
    k,x,y,yaw,dy=a
    try: r=fit((x,y,yaw+dy),k,gates=(1.3,.8,.45),free=True)
    except Exception: return None
    return r and (k,x,y,r['x'],r['y'],((r['yaw']+90)%180)-90,r['n'],r['rms'],[(t[0][0]+str(t[1])) for t in sorted(r['A'],key=lambda t:-t[3])][:7])
with mp.Pool(8) as p: R=p.map(one,[(k,x,y,yw,dy) for k,x,y,yw in SEED for dy in(0,45,-45,90)],chunksize=1)
for i,(k,x,y,yw) in enumerate(SEED):
    for r in R[4*i:4*i+4]:
        if r: print(f'{k} {x:7.1f} {y:7.1f} {yw:4d} -> {r[3]:8.2f} {r[4]:8.2f} yaw {r[5]:6.1f} n{r[6]} rms {r[7]:.1f} {r[8]}')
