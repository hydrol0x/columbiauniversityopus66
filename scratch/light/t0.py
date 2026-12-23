from post import *
for s in (194,792,1138,1852):
    d=load(S+'d0/%04d.npz'%s); r=post0(d['hdr'].astype(float),float(d['lum']),EXPO(str(d['light']))[0]); a=(r*255); b=d['rgb'][...,::-1].astype(float); print(s,d['light'],float(d['lum']),np.abs(a-b).mean(),np.median(a-b),np.percentile(np.abs(a-b),90), (d['hdr'].max()), np.percentile(d['hdr']@Lw,[5,50,95]))
