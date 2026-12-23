from sim import *; import bstat
T={0:(1.770,(6,128),(1.36,1.93,2.23)),27:(1.8,(6,126),MUL[0]),1:(1.6256,(8,224),(.8,1.6,2.3))}
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def wear(amt):
    def f(al,X,Y,i,r,n):
        tone=0; z=vn(i*.05+3,r*.13+3)*.6+vn(i*.17+11,r*.41+11)*.4; t=hash22(i+7.3,r+7.3)[0]-.5; face=1-ss(.82,.92,n[...,2]); k=ss(.56,.80,z+t*.45)*amt*face
        g=(al@np.array([.35,.5,.15]))[...,None]*np.array([1.0,.81,.86]); al=al+(g-al)*(k*.55)[...,None]; al=al*(1+t*.24-(z-.48)*.30*amt)[...,None]
        rx,ry=np.floor(i/34),np.floor(r/19); h=hash22(rx+57,ry+57); q=hash22(rx+91,ry+91); d=np.maximum(np.abs(i+.5-(rx+.3+.4*q[0])*34)-(3+6*q[1]),np.abs(r+.5-(ry+.3+.4*q[1])*19)-(1.5+3*h[1])); m=(h[0]<.07)&(d<0); al=np.where(m[...,None],al*np.where((h[1]<.6)[...,None],1+(np.array([.2,.1,.02])*face[...,None]),np.array([.86,.87,.89])),al)
        w=ss(.60,.86,vn(X*8.5,Y*.32+5))*ss(.62,.82,vn(X*.33+17,Y*.55+17)); return al+(np.array([.4,.375,.36])-al)*(w*.16)[...,None]
    return f
blur=lambda p,s:cv2.GaussianBlur(p.astype(np.float32),(0,0),s); C=(1.14,.92,1.12)
if __name__=='__main__':
    S0={l:Sheet('tx',l) for l in T}
    for l in T: a=wall(S0[l],*T[l],.0007,.9,.62,hook=wear(1),tone=0); cv2.imwrite(f'n{l}.jpg',show(a,.10,cast=C))
    h=T[0]; a=wall(S0[0],*h,.0632/9.05,.74,1.52,hook=wear(1),tone=0); print('760',bstat.stats(show(blur(a,.7),.095),9.05)); a=wall(S0[0],*h,.0632/4.15,1.53,2.3,hook=wear(1),tone=0); print('756',bstat.stats(show(blur(a,.7),.095),4.15))
    cv2.imwrite('far.jpg',np.hstack([show(wall(S0[l],*T[l],.008,5,6,hook=wear(1),tone=0),.10,cast=C) for l in T]))
