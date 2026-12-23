import sys; sys.argv=['x']; exec(open('south.py').read().split("if __name__=='__main__'")[0])
import cv2
img=cv2.imread('ph/3c18690u.tif',0).astype(np.float32)
# horizontal profiles (t) at given z ; dp depth behind south plane
def hp(z0,z1,t0,t1,dp,th=6):
    T=np.arange(t0,t1,-.02); Z=np.linspace(z0,z1,12); uv=P(c,np.array([[XM-t,S['ys']+dp,z] for t in T for z in Z])).astype(np.float32); I=cv2.remap(img,uv[:,0].reshape(len(T),-1),uv[:,1].reshape(len(T),-1),cv2.INTER_CUBIC).mean(1); g=np.gradient(cv2.GaussianBlur(I.reshape(-1,1),(1,9),0).ravel()); k=[i for i in range(4,len(T)-4) if abs(g[i])==np.abs(g[i-4:i+5]).max() and abs(g[i])>th/5]; print((z0,z1,dp),[(round(float(T[i]),2),'+' if g[i]>0 else '-',round(abs(float(g[i])),1)) for i in k])
print('attic windows');hp(64.8,65.3,31.4,0,0)
print('3rd');hp(61.0,63.0,14.5,0,.37)
print('piers 3rd');hp(60.6,60.9,14.5,0,.37)
print('attic mid');hp(64.8,65.6,14.5,0,.37)
print('2nd');hp(55.5,57.5,14.5,0,.37)
print('ground');hp(49,51,14.5,0,.37)
