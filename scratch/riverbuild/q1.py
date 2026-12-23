import sys; RB='/tmp/claude-0/s/948675706019/scratchpad/riverbuild/'; sys.argv=['x','assets/world']; exec(open(RB+'lay.py').read())
import pickle; pickle.dump(dict(LAY=LAY,wallg=wallg,stairg=stairg,struct_=struct_,D=D,road=road,isl=isl,islp=islp,kerb=kerb),open(RB+'lay.pkl','wb'))
b=box(-352,214,-322,230)
for n,g in LAY+[['wall',wallg],['stair',stairg],['struct',struct_]]:
    q=g.intersection(b)
    for p in polys(q): print(n, round(p.area,2), [round(v,2) for v in p.bounds], len(p.exterior.coords))
print('road parts near', [(round(p.area,1),[round(v,1) for v in p.bounds]) for p in polys(road)][:20])
