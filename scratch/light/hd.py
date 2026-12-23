import sys; sys.argv=['x','d3']; import io,contextlib
src=open('skyfit.py').read().split('x0=np.r_')[0]; exec(src)
rm=lambda v:np.sqrt((v[:len(grp)*21]**2).mean())
for hd in(0,.3,.45,.6,.8):
    for se in(1,.75):
        for ct in (0,.13): x=np.r_[np.zeros(12),0,ct,1 if se==1 else .95,se,hd]; print(hd,'sat eve',se,'contrast',ct,round(rm(res(x)),2),end=' | ')
    print()
