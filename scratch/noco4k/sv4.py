exec(open('sv3.py').read().split("if __name__")[0])
n0=len(Pn)-6; SD=np.array([-33.69,153.89,47.6])
for fov in (42,44,45.7,48):
  for ws in (0,.15):
    w=np.ones(len(Pn)); w[-4:]=.0
    def res(c):
        c=np.r_[c[:5],fov,c[5]]; q,zz=v.project(Pn,c); r=(q-U)*w[:,None]; r[zz<.3]=500; s,_=v.project(SD[None],c); return np.r_[r.ravel(),(c[2]-48.5)*5,(s[0][0]-1328)*ws]
    b=least_squares(res,[-29.6,151.6,48.6,169,6,1.5],x_scale=[1,1,.5,.5,.5,.5],max_nfev=300); c=np.r_[b.x[:5],fov,b.x[5]]; q,_=v.project(Pn,c); e=q-U; s2,_=v.project(SD[None],c)
    print(fov,ws,np.round(c,2),'wall %.2f'%np.sqrt((e[:n0]**2).sum(1).mean()),'col',np.round(e[-6:-4].ravel(),1),'bridge',np.round(e[-4:].ravel(),1),'sundial',np.round(s2[0]))
