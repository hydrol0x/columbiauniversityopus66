from place import *; import multiprocessing as mp
SEED=[('S2',80,23,0),('S2',91.5,22.8,0),('S2',-70,60,0),('S2',-62,-146.5,0),('S2',-67,-146.5,0),('S2',19.6,-41.8,0),('S2',25.4,-21,42),('S2',10.2,36.9,0),('S2',75.5,-144.5,0),('S2',95.9,-144.5,0),('S2',47.6,-98,90),('S2',48.2,-111,90),('S2',-48.6,-97.5,90),('S2',35.5,-127.3,0),('S2',28,-127,0),('S2',21,-127,0),('S2',12.9,-127,0),('S3',-32.5,-59.8,0),('S3',31.3,-58.7,0),('S3',27.4,-81.7,0),('S2',13.8,48.3,90),('S2',14.3,55.4,90),('S2',-43,-139,90),('S2',-17.4,35.8,90),('S2',-19.9,37.3,0),('S2',67,-137.8,0)]
def one(a):
    k,x,y,yaw,dy=a
    try: r=fit((x,y,yaw+dy),k,gates=(1.3,.8,.45),free=True)
    except Exception: return None
    return r and (k,x,y,r['x'],r['y'],((r['yaw']+90)%180)-90,r['n'],r['rms'],[(t[0][0]+str(t[1])) for t in sorted(r['A'],key=lambda t:-t[3])][:7])
with mp.Pool(8) as p: R=p.map(one,[(k,x,y,yw,dy) for k,x,y,yw in SEED for dy in(0,45,-45,90)],chunksize=1)
for i,(k,x,y,yw) in enumerate(SEED):
    for r in R[4*i:4*i+4]:
        if r: print(f'{k} {x:7.1f} {y:7.1f} {yw:4d} -> {r[3]:8.2f} {r[4]:8.2f} yaw {r[5]:6.1f} n{r[6]} rms {r[7]:.1f} {r[8]}')
