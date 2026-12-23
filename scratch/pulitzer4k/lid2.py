import numpy as np
Q=np.load('lp.npy'); x,y,z=Q[:,0],Q[:,1],Q[:,2]
def mode(v,b=.04):
    if len(v)<4: return None
    h,e=np.histogram(v,np.arange(v.min()-b,v.max()+2*b,b)); s=np.convolve(h,np.ones(3),'same'); k=s.argmax(); w=v[abs(v-(e[k]+b/2))<b*2]; return round(float(np.median(w)),3),len(w)
print('north upper wall z 48.5..58, base 41..45, attic 60..63.5 by x')
for a in range(-118,-54,6):
    s=(x>a)&(x<a+6); print(a,'upper',mode(y[s&(z>48.5)&(z<58)&(y>-122)&(y<-120.3)]),'attic',mode(y[s&(z>60.2)&(z<63.6)&(y>-122)&(y<-120.3)]),'base',mode(y[s&(z>42.9)&(z<45.4)&(y>-120.6)&(y<-119)]),'gutter max',np.round(np.percentile(y[s&(z>67)&(z<68.2)&(y<-119)],99),2) if (s&(z>67)&(z<68.2)).any() else None)
print('south')
for a in range(-118,-54,6):
    s=(x>a)&(x<a+6); print(a,'upper',mode(y[s&(z>48.5)&(z<58)&(y>-138.5)&(y<-135)]),'attic',mode(y[s&(z>60.2)&(z<63.6)&(y>-138)&(y<-135)]),'base',mode(y[s&(z>42)&(z<45.4)&(y>-139.5)&(y<-136)]),'gutter min',np.round(np.percentile(y[s&(z>67)&(z<68.2)],1),2) if (s&(z>67)&(z<68.2)).any() else None)
print('west / east')
for a in range(-137,-120,4):
    s=(y>a)&(y<a+4); print(a,'W upper',mode(x[s&(z>48.5)&(z<58)&(x<-116.5)]),'W base',mode(x[s&(z>42)&(z<45.4)&(x<-117)&(x>-119.5)]),'W gut',np.round(np.percentile(x[s&(z>67)&(z<68.2)],1),2),'E upper',mode(x[s&(z>48.5)&(z<58)&(x>-56.5)&(x<-53.5)]),'E attic',mode(x[s&(z>60.2)&(z<63.6)&(x>-56.5)&(x<-53.5)]),'E base',mode(x[s&(z>42)&(z<45.4)&(x>-56)&(x<-53.0)]),'E gut',np.round(np.percentile(x[s&(z>67)&(z<68.2)],99),2))
