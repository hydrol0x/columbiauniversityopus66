from pnp import *
a=load(1820); b=load(1842)
for xg in (-55.0,-55.6,-56.2,-56.8):
    print('xg',xg,'1820 mull y',[round(float(on((u,195),a,0,xg)[1]),2) for u in (586,632,674,716,752,777)],'rails z',[round(float(on((632,v),a,0,xg)[2]),2) for v in (104,147,195,240,270,283,318)])
    # 1842: straight section between curved bay and column: verticals crossing rail (e.g. v)
    print('   1842 pts',[tuple(np.round(on(p,b,0,xg)[1:],2)) for p in ((573,392),(538,412),(571,440),(534,460),(566,500),(528,520),(562,560),(520,580),(555,640),(510,660))])
