from lock import *
for n in sys.argv[1].split():
    s=get(n); colour(s,log=lambda *a:0); b=head(s); s.M,s.eye=cam_e(s,0); o=shell(s); i=NA//2; q=int(NA*.75)
    print('th',(o.th*1000).round(0).astype(int).tolist()); print('raw',(np.nan_to_num(o.thick_raw)*1000).round(0).astype(int).tolist()); 
    for nm,k in (('left +90',int(NA*.75)),('right -90',int(NA*.25))): print(nm,(o.r[NT-6:NT+10,k]*1000).round(0).astype(int).tolist(),'in',(o.Rin[NT-6:NT+10,k]*1000).round(0).astype(int).tolist())
    keep=o.r.copy(); settle(s,o); print('settled',(o.r[NT-6:NT+10,int(NA*.75)]*1000).round(0).astype(int).tolist())
