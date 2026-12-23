import sys,numpy as np; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad'); from tri import *
def Y(s,u,v,y=75.9): p,d=ray(s,u,v); t=(y-p[1])/d[1]; return p+d*t
rel=dict(s2top=9.5,s2sill=6.08,s3top=14.6,s3sill=11.52,attop=18.45,s1top=3.69,belt=15.75,)
obs848=[('s1top',262,245),('s2top',266,192),('s2sill',264,222),('s3top',269,150),('s3sill',266,178),('attop',271,118.5),('s2top',343,192),('s2sill',343,221.5),('s3top',343,150),('s3sill',343,178),('attop',344,118.5)]
for n,u,v in obs848: p=Y(848,u,v); print(n,p.round(2),'zf',round(p[2]-rel[n],2))
print('xs 848', [(u,Y(848,u,200)[0].round(2)) for u in (240,252,352,365)], 'apex crest',Y(848,309,72,75.0),'crest link',Y(848,205,105,75.3))
obs812=[('s2top',216,220),('s2sill',206,296),('s3top',238,146),('s3sill',231,186),('attop',256,107),('s2top',433,227),('s2sill',447,302),('s3top',410,153),('s3sill',422,190)]
for n,u,v in obs812: p=Y(812,u,v); print(n,p.round(2),'zf',round(p[2]-rel[n],2))
