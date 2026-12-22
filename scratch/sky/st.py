import re,numpy as np
for f in ('before','after'):
    r=[[float(x) for x in re.findall(r'-?\d+\.?\d*',l)] for l in open(f'stat_{f}.txt')]; a=np.array(r); d=np.abs(a[:,2:5]-a[:,6:9]).mean(1); g=np.abs(a[:,10:13]-a[:,13:16]).mean(1); day=a[:,0]<1000
    print(f,'sky mean abs error day %.1f evening %.1f | ground %.1f %.1f | sd film %.1f ours %.1f'%(d[day].mean(),d[~day].mean(),g[day].mean(),g[~day].mean(),np.median(a[:,5]),np.median(a[:,9])))
