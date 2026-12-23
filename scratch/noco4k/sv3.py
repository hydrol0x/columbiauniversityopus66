import sys; sys.argv=['x']
exec(open('sv2.py').read().split("for zc in")[0])
import g
u=np.array([1690,1015])*1920/1817*2
s=g.hit('drone1:184',u[0],u[1],2,46.9); print('sundial from drone1:184',s,[g.hit('drone1:184',u[0]+d,u[1],2,46.9) for d in (-20,20)])
SP=[s[0],s[1],47.2]
def run(Pn,U,w,fovs=(0,),z=(48.6,.3)):
    out=[]
    for y0 in (60,100,130,150):
        for f0 in (32,45,60):
            def res(c):
                q,zz=v.project(Pn,c); r=(q-U)*w[:,None]; r[zz<.3]=500; return np.append(r.ravel(),(c[2]-z[0])/z[1])
            b=least_squares(res,[-25,y0,48.6,150,8,f0,0],loss='soft_l1',f_scale=3,x_scale=[10,10,5,5,5,5,2],max_nfev=800); out.append((b.cost,b.x))
    c=min(out,key=lambda q:q[0])[1]; q,_=v.project(Pn,c); return c,np.hypot(*(q-U).T)
if __name__=='__main__':
    P2=np.vstack([Pn,[SP]]); U2=np.vstack([U,[(1328,1060)]]); w=np.ones(len(P2)); w[-1]=.3
    c,n=run(P2,U2,w); print(np.round(c,2),'rms',round(float(np.sqrt((n**2).mean())),2),np.round(n[-8:],1))
